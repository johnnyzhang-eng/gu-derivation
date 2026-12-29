"""Compare local chapter texts to a user-supplied, pinned second edition. No network or source text output."""
from collections import Counter
import csv
from difflib import SequenceMatcher
import re
import sys
from pathlib import Path
from check import LIB, check, readcsv, sha

DIGEST = "98eaf6f1bfc32d8ecb5228e44a11765343d2a8daee17fe8a9c2079dc6639b497"

def compare(source, output):
    data = source.read_bytes()
    check(sha(data) == DIGEST, "wrong comparison edition")
    lines = data.decode("utf-8").splitlines()
    titles, stops, skip = [], [], []
    volume = 0
    for n, line in enumerate(lines, 1):
        t = line.strip()
        if re.fullmatch(r"第[一二三四五六]卷", t):
            volume += 1
            stops.append(n)
        elif re.match(r"^第[一二三四五六七八九十百千万零〇两0-9]+节[：:]", t):
            stops.append(n)
            if t.endswith(("：卡文无更", "：无更")):
                skip.append(n)
            else:
                titles.append((volume, n, t))
    check(volume == 6 and len(skip) == 7, "unexpected sections")
    check([v.strip() for v in lines[216285:216288]] == ["未完！", "待续……", "第末卷"], "postscript")
    stops.append(216286)
    end = dict(zip(stops, stops[1:]))
    original = readcsv("docs/chapter_index.csv")
    check(len(titles) == len(original) == 2334, "chapter count")
    result = []
    for r, (vol, start, title) in zip(original, titles):
        check(r["volume"].startswith(f"第{vol}卷"), r["path"])
        local = (LIB / r["path"]).read_bytes()
        check(sha(local) == r["sha256"], r["path"])
        left = local.decode("utf-8-sig").splitlines()[1:]
        right = lines[start:end[start]-1]
        a, b = ["".join("".join(x).split()) for x in (left, right)]
        check(a and b, r["path"])
        if a == b:
            status, chunks, first = "去空白相同", 0, ""
        else:
            def records(text):
                return [(i, "".join(s.split())) for i, s in enumerate(text) if s.strip()]
            x, y = records(left), records(right)
            ops = SequenceMatcher(None, [t for _,t in x], [t for _,t in y], autojunk=False).get_opcodes()
            diffs = [(i,j,k,l) for tag,i,j,k,l in ops if tag != "equal"]
            chunks = len(diffs)
            def span(rows, offset, i, j):
                if i == j:
                    return "在" + str(rows[i-1][0]+offset if i else offset-1) + "后"
                lo, hi = offset + rows[i][0], offset + rows[j-1][0]
                return str(lo) if lo == hi else f"{lo}–{hi}"
            first = " · ".join(f"{span(x, 2, i, j)} / {span(y, start+1, k, l)}"
                               for i, j, k, l in diffs)
            def plain(s):
                return "".join(c for c in s if c.isalnum())
            status = "仅标点等符号差异" if plain(a) == plain(b) else "文字或数字差异"
        result.append([vol, r["file_chapter_number"], r["heading_chapter_number"], r["title"], start,
                       end[start]-1, title if title != r["title"] else "", status, len(a), len(b),
                       len(b)-len(a), chunks, first])
    with output.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["卷","文件","原题号","原题名","对照起行","对照止行","对照异题","正文比对",
                    "底本去空白字数","对照去空白字数","对照减底本","差异段组","各组差异行号（本 / 对）"])
        w.writerows(result)
    print("正文", Counter(r[7] for r in result), "标题不同", sum(bool(r[6]) for r in result))
    print("仅对照本无更标题行", skip)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("compare.py <second-edition.txt> <new-output.csv>")
    dest = Path(sys.argv[2])
    check(not dest.exists(), "output already exists")
    compare(Path(sys.argv[1]), dest)
