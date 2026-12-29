"""Optional public data checks. Inputs: graph data directory, wiki src/data/wiki.json, wiki corpus/index.json."""
import json
import sys
from hashlib import sha1
from pathlib import Path
from collections import Counter
from check import LIB, readcsv, check, sha

def read_blob(path, oid):
    b = path.read_bytes()
    check(sha1(f"blob {len(b)}\0".encode()+b).hexdigest() == oid, path.name)
    return json.loads(b)

def crosscheck(graph, wiki, index):
    pins = json.loads(Path(__file__).with_name("pins.json").read_text(encoding="utf-8"))
    idx = read_blob(index, pins["corpus/index.json"])["chapters"]
    entities = read_blob(wiki, pins["src/data/wiki.json"])["entities"]
    xw = readcsv("notes/六卷目录逐行对照.csv")
    check(len(xw) == len(idx), "index length")
    by_id = {}
    for r, ext in zip(xw, idx):
        check((int(r["卷"]),int(r["外部目录全局编号"]),r["外部目录题名"]) ==
              (ext["volumeId"],ext["id"],ext["title"]),ext["id"])
        if r["旧仓文件号"]:
            by_id[ext["id"]] = (int(r["卷"]),int(r["旧仓文件号"]))
    names = {}
    for k, oid in pins.items():
        if k.startswith("data/") and k != "data/关系汇总.json":
            for item in read_blob(graph / Path(k).name, oid):
                check(item["名称"] not in names, item["名称"])
                names[item["名称"]] = (Path(k).stem, item.get("首次出现章节"))
    edges = read_blob(graph/"关系汇总.json", pins["data/关系汇总.json"])
    def resolved(e, normalize=True):
        aliases = {"势力": "势力组织", "蛊阵": "阵法"} if normalize else {}
        kind = "-".join(aliases.get(k,k) for k in e["类别"].split("-"))
        return e["主体"] in names and e["客体"] in names and (
            names[e["主体"]][0] + "-" + names[e["客体"]][0] == kind)
    first, title_to_ch, locations = {}, {}, {}
    rows = readcsv("docs/chapter_index.csv")
    titles = Counter(r["title"] for r in rows)
    # Group exact names by leading character. Substring hits only locate passages.
    buckets = {}
    for name in names:
        buckets.setdefault(name[0],set()).add(name)
    for r in rows:
        text = (LIB/r["path"]).read_bytes()
        check(sha(text)==r["sha256"], r["path"])
        vol, num = int(r["volume"][1]), int(r["file_chapter_number"])
        title_to_ch[r["title"]] = (vol,num)
        body = text.decode("utf-8-sig").splitlines()[1:]
        for line_no,line in enumerate(body,2):
            for c in set(line).intersection(buckets):
                for key in [key for key in buckets[c] if key in line]:
                    first[key] = (vol,num)
                    locations[key] = line_no
                    buckets[c].remove(key)
                if not buckets[c]:
                    del buckets[c]
    def state(name):
        title = names[name][1]
        if name not in first or titles[title] != 1:
            return "无法直接比"
        if first[name] == title_to_ch[title]:
            return "同章"
        return "正文更早" if first[name] < title_to_ch[title] else "正文更晚"
    references = [f for item in entities for field in ("facts","relations") for f in item[field]]
    match = sum(bool(f["sources"]) and all(i in by_id for i in f["sources"]) for f in references)
    return dict(graph_items=len(names),edges=len(edges),strict_endpoints=sum(resolved(e,False) for e in edges),
                both_endpoints=sum(map(resolved,edges)),
                first_literal=Counter(map(state,names)),by_category={k:dict(Counter(state(s) for s in names if names[s][0]==k))
                for k in sorted({z[0] for z in names.values()})},
                wiki=len(entities),wiki_rows=len(references),mapped_rows=match,
                examples={k:[names[k][1],first.get(k),locations.get(k),state(k)] for k in ("方源","酒虫","白豕蛊","春秋蝉")})

def ink(events, timeline):
    pins = json.loads(Path(__file__).with_name("pins.json").read_text(encoding="utf-8"))
    def records(path, key):
        rows = read_blob(path, pins[key])["events"]
        return Counter(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows)
    full = records(events, "ink/events.json")
    subset = records(timeline, "ink/timeline.json")
    return dict(events=sum(full.values()), timeline=sum(subset.values()),
                timeline_rows_missing_in_events=sum((subset - full).values()))

if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("crosscheck.py graph-data wiki.json index.json | --ink events.json timeline.json")
    result = ink(*map(Path, sys.argv[2:])) if sys.argv[1] == "--ink" else crosscheck(*map(Path, sys.argv[1:]))
    print(json.dumps(result, ensure_ascii=False, indent=2))
