"""Read-only checks of the fixed edition and the inherited evidence records. Run with Python 3.10+."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import csv
import json
import re

LIB = Path(__file__).resolve().parents[3] / "library"
PACK = LIB / "src/knowledge/candidate-packs/kx2"

def sha(data):
    return sha256(data).hexdigest()

def readcsv(name):
    with (LIB / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def check(condition, label):
    if not condition:
        raise ValueError(label)

def load(name):
    return json.loads(name.read_bytes())

def audit():
    pins = load(LIB / "docs/source_files.json")
    rows = readcsv("docs/chapter_index.csv")
    check(sha((LIB / "docs/chapter_index.csv").read_bytes()) == pins["metadata"]["docs/chapter_index.csv"], "index")
    chapters, bodies, consecutive, raw = {}, set(), Counter(), {}
    for i, r in enumerate(rows, 1):
        v = re.match(r"第(\d+)卷", r["volume"])[1]
        f = r["file_chapter_number"]
        consecutive[v] += 1
        check((str(i), str(consecutive[v])) == (r["id"], f), r["path"])
        check(r["path"] == f'data/raw/gu-zhen-ren-main/{r["volume"]}/第{f}章.txt', r["path"])
        b = (LIB / r["path"]).read_bytes()
        check(sha(b) == r["sha256"] == pins["files"][r["path"]], r["path"])
        lines = b.decode("utf-8-sig").splitlines()
        check(lines[0].strip() == r["title"] and b.count(b"\n") + 1 == int(r["end_line"]), r["path"])
        body = "".join("".join(lines[1:]).split())
        check(body and "\ufffd" not in body, r["path"])
        bodies.add(sha(body.encode()))
        chapters[v, f] = r
        raw[r["path"]] = b
    check(len(chapters) == 2334 and len(consecutive) == 6, "chapter count")
    diff = readcsv("notes/六卷目录逐行对照.csv")
    local = [x for x in diff if x["旧仓文件号"]]
    check(list(chapters) == [(x["卷"], x["旧仓文件号"]) for x in local], "crosswalk order")
    for x in local:
        r = chapters[x["卷"], x["旧仓文件号"]]
        check((x["旧仓题号"], x["旧仓题名"]) == (r["heading_chapter_number"], r["title"]), r["path"])
        check((x["旧仓题名"] == x["外部目录题名"]) == (x["目录比对结果（未核正文）"] == "完整题名相同"), r["path"])
    check([int(x["外部目录全局编号"]) for x in diff] == list(range(1,2344)), "external sequence")
    check([x for x in diff if x["目录比对结果（未核正文）"] != "完整题名相同"] == readcsv("notes/目录差异14处.csv"), "diff")
    first = readcsv("notes/首批原文定位.csv")
    anchors = [x for x in first if x["资料"] == "旧仓底本"]
    for a in anchors:
        r = chapters[a["卷"], a["文件号或外部条序"]]
        check((a["文件 SHA-256"], a["原题号"]) == (r["sha256"], r["heading_chapter_number"]), a["链接"])
        check(1 <= int(a["起行"]) <= int(a["止行"]) <= int(r["end_line"]), a["链接"])
    ev, ca = load(PACK / "evidence.json"), load(PACK / "candidates.json")
    check(ev["corpusHash"] == ca["corpusHash"] == pins["corpusHash"], "pack")
    spans, used = {}, set()
    for s in ev["spans"]:
        p = s["path"]
        r = chapters[str(s["volume"]), str(s["fileNumber"])]
        check(p == r["path"] and r["sha256"] == s["fileHash"], s["id"])
        check(s["title"] == r["title"] and str(s["headingNumber"]) == r["heading_chapter_number"], s["id"])
        b = raw[p]
        start, end = s["startByte"], s["endByte"]
        check(0 <= start < end <= len(b) and sha(b[start:end]) == s["hash"], s["id"])
        check((b.count(b'\n',0,start)+1,b.count(b'\n',0,end-1)+1) == (s["lineStart"],s["lineEnd"]),s["id"])
        check(s["id"] not in spans, s["id"])
        spans[s["id"]] = {(x["chunkId"], x["hash"]) for x in s["chunks"]}
    claims = ca["assertions"]
    for a in claims:
        check(a["sources"], a["id"])
        for link in a["sources"]:
            key = link["evidenceId"]
            check((link["chunkId"],link["hash"]) in spans[key], a["id"])
            used.add(key)
    return dict(chapters=len(chapters),volumes=consecutive,unique_whitespace_stripped_bodies=len(bodies),
                index_comparison=Counter(x["目录比对结果（未核正文）"] for x in diff),
                initial_local_anchors=len(anchors),initial_groups=len({x["条目"] for x in anchors}),
                entities=len(ca["entities"]),claims=len(claims),categories=Counter(a["category"] for a in claims),
                human=Counter(a["review"]["human"] for a in claims),references=sum(len(a["sources"]) for a in claims),
                spans=len(spans),referenced_spans=len(used),chapters_with_spans=len({s["path"] for s in ev["spans"]}),
                spans_by_volume=Counter(s["volume"] for s in ev["spans"]))

if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
