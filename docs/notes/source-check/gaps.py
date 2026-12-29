"""Group wholly unlocated relations by cited passage. Bounds are reading aids only."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path

from check import check, sha
from locate import HERE, coordinates, normalize

PUBLISHED = "ccc72140d3d635962b8250b5e25e6c3a38cde3c98934d024c72f07a4728e0d34"
HEADER = ["对照起行", "对照止行", "涉及关系数", "关系序号/证据序号", "起卷", "起文件", "起题号",
          "止卷", "止文件", "止题号", "初查", "阅读提示", "候选起行", "候选止行"]


def window(index, a, b):
    locations, chapters, external = index
    key, low, _ = locations[a]
    endkey, _, _ = locations[b]
    if key != endkey:
        return ["分章阅读", "", ""]
    if low == 1:
        return ["含章题", "", ""]
    lines = chapters[key]

    def unique(n):
        if n not in locations or locations[n][0] != key or locations[n][1] == 1:
            return None
        text = normalize(external[n - 1])
        hits = [i for i, line in enumerate(lines[1:], 2) if text and line == text]
        return hits[0] if len(hits) == 1 else None

    left, right = unique(a - 1), unique(b + 1)
    if left and right and left + 1 < right:
        return ["前后正文", left + 1, right - 1]
    # For the first/last paragraph, mark chapter edges separately.
    if low == 2 and right and right > 2:
        return ["章首与后文", 2, right - 1]
    if (b + 1 not in locations or locations[b + 1][0] != key) and left and left < len(lines):
        return ["前文与章尾", left + 1, len(lines)]
    return ["查全章", "", ""]


def group(edition):
    table = HERE / "graph-lines.csv"
    check(sha(table.read_bytes()) == PUBLISHED, table)
    with table.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    located = {r["关系序号"] for r in rows if r["起行"]}
    groups = defaultdict(list)
    for r in rows:
        if r["关系序号"] not in located:
            groups[int(r["对照起行"]), int(r["对照止行"])].append(r)
    index = coordinates(edition)
    output = []
    for (a, b), refs in groups.items():
        relations = {r["关系序号"] for r in refs}
        ids = " ".join(r["关系序号"] + "/" + r["证据序号"] for r in refs)
        check(len({r["检查结果"] for r in refs}) == 1, (a, b))
        output.append([a, b, len(relations), ids, *index[0][a][0], *index[0][b][0],
                       refs[0]["检查结果"], *window(index, a, b)])
    output.sort(key=lambda row: (-row[2], row[0], row[1]))
    print("关系", len({r["关系序号"] for r in rows} - located),
          "引用", sum(map(len, groups.values())), "区间", len(output))
    print("每段涉及关系数", dict(Counter(r[2] for r in output)))
    print("阅读提示", dict(Counter(r[11] for r in output)))
    return [HEADER, *output]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", type=Path)
    parser.add_argument("--out", type=Path, help="new local CSV, no source text")
    args = parser.parse_args()
    result = group(args.edition)
    if args.out:
        with args.out.open("x", encoding="utf-8-sig", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(result)
    else:
        with (HERE / "gaps.csv").open(encoding="utf-8-sig", newline="") as f:
            for i, (stored, row) in enumerate(zip(csv.reader(f), result, strict=True), 1):
                check(stored == list(map(str, row)), f"gaps.csv line {i}")
