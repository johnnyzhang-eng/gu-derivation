"""Rebuild the two review queues from pinned graph files and the local edition."""
import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

from check import LIB, check, load, readcsv, sha
from crosscheck import read_blob

HERE = Path(__file__).resolve().parent
EDGES = "关系汇总.json"
ALIASES = {"势力": "势力组织", "蛊阵": "阵法"}


def graph_data(directory):
    tables = {Path(k).name: read_blob(directory / Path(k).name, oid)
              for k, oid in load(HERE / "pins.json").items() if k.startswith("data/")}
    edges = tables.pop(EDGES)
    entities = {}
    for filename, records in sorted(tables.items()):
        for i, record in enumerate(records, 1):
            name = record["名称"]
            check(name and name not in entities, (filename, i))
            entities[name] = (filename, i, record.get("首次出现章节"))
    check((len(tables), len(entities), len(edges)) == (15, 3681, 12168), "graph totals")
    return entities, edges


def scan(entities, edges):
    pins = load(LIB / "docs/source_files.json")
    index = "docs/chapter_index.csv"
    check(sha((LIB / index).read_bytes()) == pins["metadata"][index], index)
    chapters = readcsv(index)
    titles = defaultdict(list)
    targets = set(entities) | {e[k] for e in edges for k in ("主体", "客体")}
    buckets = defaultdict(list)
    for name in targets:
        check(0 < len(name) <= 12, "unexpected name length")
        buckets[name[0]].append(name)
    hits = {name: {} for name in targets}
    longer = {}
    for ch, r in enumerate(chapters):
        titles[r["title"]].append(ch)
        data = (LIB / r["path"]).read_bytes()
        check(sha(data) == r["sha256"] == pins["files"][r["path"]], r["path"])
        for line_no, line in enumerate(data.decode("utf-8-sig").splitlines()[1:], 2):
            found = [n for c in set(line).intersection(buckets) for n in buckets[c] if n in line]
            for n in found:
                if n in entities and not hits[n]:
                    longer[n] = "、".join(sorted(x for x in found if x in entities and n != x and n in x))
                hits[n].setdefault(ch, []).append(line_no)
    return chapters, titles, hits, longer


def position(chapters, ch=None, line=""):
    if ch is None:
        return [""] * 4
    r = chapters[ch]
    return [r["volume"][1], r["file_chapter_number"], r["heading_chapter_number"], line]


def first_rows(entities, chapters, titles, hits, longer):
    rows = [["外部文件", "序号", "比对", "待核原因", "正文命中名", "首卷", "首文件", "首原题号", "首行",
             "报章卷", "报章文件", "报章原题号", "报章命中行", "首行含此名的较长实体名"]]
    counts = Counter()
    for name, (filename, i, title) in entities.items():
        locs = hits[name]
        first = next(iter(locs), None)
        matches = titles.get(title, [])
        reported = matches[0] if len(matches) == 1 else None
        reasons = []
        if first is None:
            reasons.append("正文未命中")
        if not title:
            reasons.append("未报章题")
        elif reported is None:
            reasons.append("章题不唯一" if matches else "章题不匹配")
        if reasons:
            state = "无法直接比"
        elif first == reported:
            counts["同章"] += 1
            continue
        else:
            state = "正文更早" if first < reported else "正文更晚"
            reasons.append("报章也命中" if reported in locs else "报章未命中")
        counts[state] += 1
        rows.append([filename, i, state, "、".join(reasons), name if locs else "",
                     *position(chapters, first, locs.get(first, [""])[0]),
                     *position(chapters, reported, locs.get(reported, [""])[0]), longer.get(name, "")])
    check(counts == {"同章": 2560, "正文更早": 966, "正文更晚": 82, "无法直接比": 73}, counts)
    return rows, dict(counts)


def closest_pair(left, right):
    # Rank by line gap within one chapter, then by book order. Never join distant chapters.
    pair = min(((abs(a - b), ch, a, b) for ch in left.keys() & right.keys()
                for a in left[ch] for b in right[ch]), default=None)
    if pair:
        gap, ch, a, b = pair
        return "同章异行" if gap else "同一行", (ch, a), (ch, b)
    def first(locs):
        return next(((ch, lines[0]) for ch, lines in locs.items()), (None, ""))
    if left and right:
        label = "未同章"
    elif left or right:
        label = "仅主体命中" if left else "仅客体命中"
    else:
        label = "均未命中"
    return label, first(left), first(right)


def edge_rows(entities, edges, chapters, hits):
    fields = ["预期类", "实体文件", "实体序号", "命中名", "卷", "文件", "原题号", "行"]
    rows = [["外部文件", "序号", "待核原因", "异类端", "正文定位", "两名重叠"] +
            [side + field for side in ("主", "客") for field in fields]]
    counts, locations = Counter(), Counter()
    strict = 0
    for i, edge in enumerate(edges, 1):
        s, o = edge["主体"], edge["客体"]
        names = (s, o)
        records = [entities.get(n, ("", "", None)) for n in names]
        actual = [Path(r[0]).stem for r in records]
        raw = edge["类别"].split("-")
        check(len(raw) == 2, (EDGES, i))
        strict += actual == raw
        expected = [ALIASES.get(k, k) for k in raw]
        if actual == expected:
            counts["已匹配"] += 1
            continue
        wrong = [side for side, a, b in zip(("主体", "客体"), actual, expected) if a and a != b]
        reason = {(False, False): "双缺", (False, True): "缺主体", (True, False): "缺客体",
                  (True, True): "类别不符"}[bool(actual[0]), bool(actual[1])]
        label, left, right = closest_pair(hits[s], hits[o])
        counts[reason] += 1
        locations[label] += 1
        overlap = ""
        if hits[s] and hits[o]:
            overlap = "同名" if s == o else "主含客" if o in s else "客含主" if s in o else ""
        row = [EDGES, i, reason, "、".join(wrong), label, overlap]
        for name, kind, record, loc in zip(names, expected, records, (left, right)):
            row.extend([kind, *record[:2], name if hits[name] else "", *position(chapters, *loc)])
        rows.append(row)
    check(strict == 5942 and counts["已匹配"] == 7227, "endpoint totals")
    return rows, {"严格匹配": strict, **counts, "待核行定位": dict(locations)}


def encode(rows):
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    for row in rows:
        check(len(row) == len(rows[0]), "column count")
        for cell in map(str, row):
            check(not cell.lstrip().startswith(("=", "+", "-", "@")) and
                  not any(c in cell for c in "\r\n\t"), "unsafe CSV cell")
        writer.writerow(row)
    return out.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path, help="directory with pinned data/*.json files")
    parser.add_argument("--out", type=Path, help="write new files here instead of verifying existing tables")
    args = parser.parse_args()
    entities, edges = graph_data(args.graph)
    chapters, titles, hits, longer = scan(entities, edges)
    first, fc = first_rows(entities, chapters, titles, hits, longer)
    unresolved, ec = edge_rows(entities, edges, chapters, hits)
    tables = {"first-review.csv": encode(first), "edge-review.csv": encode(unresolved)}
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        check(all(not (args.out / name).exists() for name in tables), "output already exists")
        for name, data in tables.items():
            with (args.out / name).open("xb") as f:
                f.write(data)
    else:
        for name, data in tables.items():
            check(data == (HERE / name).read_bytes(), name)
    print(json.dumps({"首见": fc, "关系": ec}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
