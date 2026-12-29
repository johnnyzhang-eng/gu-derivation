"""Split unresolved graph citations by edition coordinates without changing their status."""
import argparse
from collections import Counter, defaultdict
import csv
from itertools import groupby
from pathlib import Path

from check import check, sha
from gaps import PUBLISHED
from locate import HERE, MATCH, MOVED, coordinates, locate, normalize

HEADER = ["原引起", "原引止", "关系/证据", "原引状态", "对照起", "对照止", "卷", "文件",
          "题号", "定位", "底本起", "底本止", "左界对照/底本", "右界对照/底本"]


def ranges():
    """Identical source intervals share a lookup. Keep all relation/evidence pairs."""
    table = HERE / "graph-lines.csv"
    check(sha(table.read_bytes()) == PUBLISHED, table)
    pending = defaultdict(list)
    linked = set()
    with table.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            pair = (r["关系序号"], r["证据序号"])
            check(pair not in linked, pair)
            linked.add(pair)
            if not r["起行"]:
                a, b = int(r["对照起行"]), int(r["对照止行"])
                pending[a, b, r["检查结果"]].append("/".join(pair))
    return pending


def candidate(index, key, i, j):
    """Find the nearest flanking lines unique in both chapters, excluding titles."""
    locations, chapters, external = index
    base = chapters[key]
    first = i - locations[i][1] + 1
    last = j
    while last + 1 in locations and locations[last + 1][0] == key:
        last += 1
    source = {n: normalize(external[n - 1]) for n in range(first + 1, last + 1)}
    src_counts = Counter(source.values())
    dst_counts = Counter(base[1:])
    anchors = {n: base.index(line, 1) + 1 for n, line in source.items()
               if line and src_counts[line] == dst_counts[line] == 1}
    left = max((n for n in anchors if n < i), default=first)
    right = min((n for n in anchors if n > j), default=last + 1)
    lo = anchors.get(left, 1) + 1
    hi = anchors.get(right, len(base) + 1) - 1
    before = f"{left}/{lo - 1}" if left in anchors else "章首"
    after = f"{right}/{hi + 1}" if right in anchors else "章尾"
    if lo > hi:
        return ["边界冲突", "", "", before, after]
    if left == first and right == last + 1:
        label = "全章候选"
    elif left + 1 < i or j + 1 < right:
        label = "扩大候选"
    else:
        label = "相邻候选"
    return [label, lo, hi, before, after]


def split(index, a, b):
    locations, chapters, _ = index
    check(1 <= a <= b and all(n in locations for n in range(a, b + 1)), (a, b))
    for key, numbers in groupby(range(a, b + 1), lambda n: locations[n][0]):
        lines = list(numbers)
        i, j = lines[0], lines[-1]
        if locations[i][1] == 1:
            yield [i, i, *key, "章题", 1, 1, "", ""]
            i += 1
        if i > j:
            continue
        found = locate(index, i, j)
        if found[0] in (MATCH, MOVED):
            position = [found[0], *found[-2:], "", ""]
        else:
            position = candidate(index, key, i, j)
        if position[1] != "":
            check(2 <= position[1] <= position[2] <= len(chapters[key]), (key, i, j))
        yield [i, j, *key, *position]


def build(edition):
    index = coordinates(edition)
    groups = ranges()
    rows = []
    for (a, b, status), ids in sorted(groups.items()):
        check(locate(index, a, b)[0] == status, (a, b))
        cursor = a
        for part in split(index, a, b):
            check(part[0] == cursor and part[0] <= part[1], part)
            rows.append([a, b, " ".join(ids), status, *part])
            cursor = part[1] + 1
        check(cursor == b + 1, (a, b))
    pairs = [pair for ids in groups.values() for pair in ids]
    print("关系", len({p.split("/")[0] for p in pairs}), "引用", len(pairs),
          "原引区间", len(groups), "分段", len(rows))
    print("按原引分段计，同一位置可能被多次使用", dict(Counter(r[9] for r in rows)))
    return [HEADER, *rows]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", type=Path)
    parser.add_argument("--out", type=Path, help="write a new CSV without source text")
    args = parser.parse_args()
    result = build(args.edition)
    if args.out:
        with args.out.open("x", encoding="utf-8-sig", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(result)
    else:
        with (HERE / "segments.csv").open(encoding="utf-8-sig", newline="") as f:
            for n, (stored, row) in enumerate(zip(csv.reader(f), result, strict=True), 1):
                check(stored == list(map(str, row)), f"segments.csv line {n}")
