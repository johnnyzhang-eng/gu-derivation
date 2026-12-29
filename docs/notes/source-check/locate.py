"""Locate a graph's cited lines in the fixed edition. A literal match never accepts a claim."""
import argparse
from collections import Counter
import csv
from pathlib import Path

from check import LIB, check, load, readcsv, sha
from compare import DIGEST
from crosscheck import read_blob

HERE = Path(__file__).resolve().parent
EDITION_TABLE = "b912466839aa5070c889acbe9ea82ea8540815bf1825ff769bbc99edca8a99d9"
HEADER = ["关系序号", "证据序号", "对照起行", "对照止行", "检查结果", "卷", "文件", "题号", "起行", "止行"]
MATCH = "同位"
MOVED = "移位"


def normalize(line):
    return "".join(line.split())


def coordinates(edition):
    data = edition.read_bytes()
    check(sha(data) == DIGEST, "comparison edition")
    external = data.decode("utf-8").splitlines()
    table = HERE / "editions.csv"
    check(sha(table.read_bytes()) == EDITION_TABLE, "editions.csv")
    pins = load(LIB / "docs/source_files.json")
    index = "docs/chapter_index.csv"
    check(sha((LIB / index).read_bytes()) == pins["metadata"][index], index)
    locations, chapters = {}, {}
    with table.open(encoding="utf-8-sig", newline="") as f:
        for row, ch in zip(csv.DictReader(f), readcsv(index), strict=True):
            key = (row["卷"], row["文件"], row["原题号"])
            check(key == (ch["volume"][1], ch["file_chapter_number"], ch["heading_chapter_number"]), key)
            path = ch["path"]
            raw = (LIB / path).read_bytes()
            check(sha(raw) == ch["sha256"] == pins["files"][path], path)
            lines = raw.decode("utf-8-sig").splitlines()
            start, end = int(row["对照起行"]), int(row["对照止行"])
            check(external[start - 1].strip() == (row["对照异题"] or ch["title"]), key)
            chapters[key] = [normalize(line) for line in lines]
            for n in range(start, end + 1):
                local = n - start + 1
                source = normalize(external[n - 1])
                same = local <= len(lines) and bool(source) and normalize(lines[local - 1]) == source
                locations[n] = (key, local, same)
    return locations, chapters, external


def locate(index, a, b):
    locations, chapters, external = index
    check(isinstance(a, int) and isinstance(b, int) and 1 <= a <= b, (a, b))
    if a not in locations or b not in locations:
        return ["非正文范围"] + [""] * 5
    first, low, _ = locations[a]
    last, high, _ = locations[b]
    if first != last:
        return ["跨章"] + [""] * 5
    if low == 1:
        return ["含章题"] + [""] * 5
    if not all(locations[i][2] for i in range(a, b + 1)):
        # Never promote a partial match, a title or a repeated passage.
        block = [normalize(line) for line in external[a - 1:b]]
        lines = chapters[first]
        found = [i for i in range(1, len(lines) - len(block) + 1)
                 if lines[i:i+len(block)] == block] if all(block) else []
        if len(found) == 1:
            return [MOVED, *first, found[0] + 1, found[0] + len(block)]
        return ["多处同文" if found else "未对齐", *first, "", ""]
    return [MATCH, *first, low, high]


def build(graph, edition):
    oid = load(HERE / "pins.json")["data/关系汇总.json"]
    edges = read_blob(graph / "关系汇总.json", oid)
    index = coordinates(edition)
    rows, coverage = [], Counter()
    for i, edge in enumerate(edges, 1):
        records = edge["证据"]
        check(0 < len(records) == edge["证据数"], i)
        hits = 0
        for j, record in enumerate(records, 1):
            a, b = record["行号"]
            result = locate(index, a, b)
            hits += result[0] in (MATCH, MOVED)
            rows.append([i, j, a, b, *result])
        coverage["全部" if hits == len(records) else "部分" if hits else "无"] += 1
    print("引用", len(rows), dict(Counter(row[4] for row in rows)))
    print("关系", len(edges), dict(coverage))
    return [HEADER, *rows]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("edition", type=Path)
    parser.add_argument("--out", type=Path, help="new local CSV, no source text")
    args = parser.parse_args()
    rows = build(args.graph, args.edition)
    if args.out:
        with args.out.open("x", encoding="utf-8-sig", newline="") as dest:
            csv.writer(dest, lineterminator="\n").writerows(rows)
    else:
        with (HERE / "graph-lines.csv").open(encoding="utf-8-sig", newline="") as f:
            for n, (expected, actual) in enumerate(zip(csv.reader(f), rows, strict=True), 1):
                check(expected == list(map(str, actual)), f"graph-lines.csv line {n}")
