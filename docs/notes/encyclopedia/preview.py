"""将上游已处理撤项、按依赖排序的考据材料装入试读页副本。"""

from hashlib import sha256
import json
import re


# 两版 gu-reader.html 的格式名相同，按已复核的页面字节区分。
TEMPLATE_SHA256 = "127d66b94d2f9dfa394e7e96033e525c510c95cbddd59a1d9100e6fc1942284c"
V2_SHA256 = "56b96be49b6f51d28aa68705d9293d5ba4d1d276a2b648c99a52e814af8bc27d"
TARGETS = {"boar", "notice", "price"}
EXTENDED = TARGETS | {"soul", "luck"}
DATA_OPEN = '<script type="application/json" id="source-data">'
ALL_NOTES = EXTENDED | {"bid", "marks"}
TEXT_FIELDS = ("id", "relation", "statement", "kind", "source", "condition",
               "limit", "life", "review_reason")


def _ids(values, label):
    if (not isinstance(values, list) or not all(isinstance(v, str) and v for v in values)
            or len(set(values)) != len(values)):
        raise ValueError(f"{label} 应为不重复的编号列表")
    return set(values)


def _merge_sources(original, incoming):
    """核查坐标格式和同版冲突。原文件与字节范围的核验由材料生成方完成。"""
    if not isinstance(incoming, dict):
        raise ValueError("缺少出处字典")
    files = {}
    for key, row in incoming.items():
        if key in original and original[key] != row:
            raise ValueError(f"出处编号冲突 {key}")
        original[key] = row
    for key, row in original.items():
        fields = ("volume", "file", "heading", "first", "last", "startByte", "endByte")
        if not isinstance(row, dict) or not all(type(row.get(k)) is int for k in fields):
            raise ValueError(f"缺少出处坐标 {key}")
        v, f, h, a, b, start, end = (row[k] for k in fields)
        expected = f"{v}.{f}.{a}" + (f"-{b}" if b != a else "")
        if not (key == expected and 1 <= v <= 6 and 1 <= f <= (199, 206, 244, 372, 945, 368)[v-1]
                and h > 0 and 1 <= a <= b and 0 <= start < end):
            raise ValueError(f"出处坐标不符 {key}")
        for field, size in (("sha256", 64), ("fileSha256", 64), ("blob", 40)):
            value = row.get(field)
            if not isinstance(value, str) or len(value) != size or not re.fullmatch("[0-9a-f]+", value):
                raise ValueError(f"出处缺少有效的 {field} {key}")
        identity = (h, row["fileSha256"], row["blob"])
        if files.setdefault((v, f), identity) != identity:
            raise ValueError(f"同一文件的题号或版本冲突 {key}")


def _narrow_search(entry, supported):
    # 原页在剩余判断全可见时会直接采用原题的词头和别名。撤项不能让旧词头
    # 泄露贴榜，也不能让没有价量依据的词条继续以原来的价格别名命中。
    active = [c for c in entry["claims"] if c["id"] in supported]
    text = "".join(c["statement"] for c in active)
    if entry["id"] == "notice" and "notice.posted" not in supported:
        entry["name"] = "头名奖励"
        entry["question"] = "读到这里，可以确认哪些事？"
    if entry["id"] == "price" and not supported.intersection({"price.trade", "price.mental", "price.quote"}):
        entry["question"] = "月兰花瓣怎样喂养和保存？"
    if entry["id"] == "marks" and "marks.environment" not in supported:
        entry["name"] = "道痕与伤势"
        entry["question"] = "伤口愈合时，能确认哪些变化？"
    if entry["id"] == "bid" and "bid.record" not in supported:
        entry["name"] = "树屋竞价"
        entry["question"] = "交易各方能看到哪些信息？"
    keywords = entry["keywords"]
    entry["keywords"] = [k for k in keywords if k in text or k in entry["name"]
                         or (k == "肉体改造" and "boar.body" in supported)]


# 栏目版的这两个编号已用于胆识蛊壮魂、故意落价，不能改作别义。
V2_IDS = {"soul.power": "soul.commandBasis", "bid.motive": "bid.recruitment"}
# 只保留考据中有对应材料的章内导航。章号从当前所用出处取。
V2_NAV = {
    "boar": {"boar.body": "作用", "boar.look": "外形", "boar.ration": "喂养", "boar.test": "扛猪",
             "boar.confirmed": "练足", "boar.fusion": "合炼"},
    "price": {"price.meal": "花瓣", "price.mix": "配餐"},
    "soul": {"soul.local": "就地使用", "soul.purchase": "购入", "soul.stock": "持有",
             "soul.used": "使用", "soul.container": "内外蛊", "soul.wrap": "无损离山",
             "soul.capacity": "容量", "soul.rest": "例外", "soul.disposable": "一次性"},
}
V2_LEAD = {
    "notice": ("notice.heard", "notice.doubt", "notice.posted"),
    "boar": ("boar.body", "boar.lasting"),
    "price": ("price.trade", "price.meal", "price.five"),
    "luck": ("luck.see", "luck.estimate", "luck.later"),
    "soul": ("soul.nourish", "soul.first", "soul.heal", "soul.risk"),
    "marks": ("marks.wound", "marks.clean", "marks.recovery"),
    "bid": ("bid.slip", "bid.policy", "bid.record"),
}


def _columns(entry, sources):
    """只投影考据表的判断。其余词条和检索引擎不改。"""
    def mapped(cid):
        return V2_IDS.get(cid, cid)

    # 只继承含义相同的别名。治疗与兼修各有独立依据，按表内判断入场。
    terms = {a["claim"]: a["terms"] for a in entry["aliases"]}
    rename = {"boar.ration": "boar.feed", "price.mental": "price.calc", "price.quote": "price.compare"}
    claims = []
    aliases = []
    for item in entry["claims"]:
        cid = item["id"]
        row = dict(item, id=mapped(cid), noteId=cid)
        # 栏目版 note 专指底本校记对象，考据表路径另存。
        row["notePath"] = row.pop("note")
        row["parents"] = [mapped(k) for k in item["parents"]]
        if row["parents"]:
            row["condition"] = "、".join(row["parents"])
        claims.append(row)
        if row["verdict"] == "支持":
            inherited = terms.get(rename.get(cid, row["id"]), [])
            if cid in {"marks.wound", "marks.environment"}:
                inherited = [t for t in inherited if t not in {"治疗", "兼修"}]
            words = list(dict.fromkeys(row.get("aliases", []) + inherited))
            if words:
                aliases.append(dict(claim=row["id"], terms=words))
    _ids([c["id"] for c in claims], "栏目版判断")
    ids = [c["id"] for c in claims if c["verdict"] == "支持"]
    name = entry["id"]
    lead = [k for k in V2_LEAD[name] if k in ids] or ids[:1]
    if name in V2_NAV:
        links = []
        for row in claims:
            if row["id"] in ids and row["id"] in V2_NAV[name]:
                v, f = max((sources[k]["volume"], sources[k]["file"]) for k in row["refs"])
                links.append([f"{v}-{f}", V2_NAV[name][row["id"]]])
        entry["chapterLinks"] = links
    # 按章突出的判断仍在详情中。原页会在进入概览时自动从详情中去重。
    entry.update(claims=claims, aliases=aliases, lead=lead,
                 spotlight=[mapped(k) for k in entry["lead"]],
                 details=[k for k in ids if k not in lead], more=[])
    if name == "soul":
        entry.update(name="魂魄与修炼", category="07", related=["08", "10"],
                     question="怎样区分疗伤、壮魂和凝练？")
    if name == "marks":
        entry["questionNeeds"] = "marks.environment"


def _replace_entry(entry, incoming, sources, reserved, columns):
    name = entry["id"]
    claims = incoming.get("claims")
    if not isinstance(claims, list):
        raise ValueError(f"{name} 缺少判断列表")
    supported = set()
    for c in claims:
        if not isinstance(c, dict) or not all(isinstance(c.get(k), str) for k in TEXT_FIELDS):
            raise ValueError(f"{name} 判断字段不完整")
        cid = c["id"]
        if not cid.startswith(name + ".") or cid in reserved:
            raise ValueError(f"判断编号冲突或已撤回 {cid}")
        if (c.get("review") != "pending" or c.get("review_route") not in ("independent_agent", "human")
                or c.get("verdict") not in ("支持", "未证", "排除", "冲突")
                or "grade" not in c or c["grade"] not in ("A", "B", None)
                or type(c.get("revision")) is not int or c["revision"] < 1):
            raise ValueError(f"判断状态不符合待核试读格式 {cid}")
        refs = _ids(c.get("refs"), cid)
        if not refs or not refs.issubset(sources):
            raise ValueError(f"材料缺少判断出处 {cid}")
        if not _ids(c.get("parents"), cid) <= supported:
            raise ValueError(f"父判断须在本词条前文且仍有支持 {cid}")
        reserved.add(cid)
        if c["verdict"] == "支持":
            supported.add(cid)
    if not _ids(incoming.get("lead"), name) <= supported:
        raise ValueError(f"概览引用了无支持的判断 {name}")
    entry.update(claims=claims, lead=incoming["lead"])
    if columns:
        _columns(entry, sources)
    else:
        _narrow_search(entry, supported)
    if "simulation" in entry:
        # 原示例按五天二十片估价，须同时保留单独拆出的用量判断。
        parents = entry["simulation"]["parents"]
        if name == "price" and "price.fivedays" not in parents:
            parents.append("price.fivedays")
        if not set(parents) <= supported:
            del entry["simulation"]


def render(template: str, packet: dict) -> str:
    """返回独立的 HTML 字符串，不修改模板、调用方的数据或文件。"""
    digest = sha256(template.encode()).hexdigest() if isinstance(template, str) else None
    if digest not in (TEMPLATE_SHA256, V2_SHA256):
        raise ValueError("试读页模板与已核版本不符")
    columns = digest == V2_SHA256
    before, _, rest = template.partition(DATA_OPEN)
    raw, _, after = rest.partition("</script>")
    data = json.loads(raw)
    if (not isinstance(packet, dict) or data["format"] != "gu-reference-draft-1"
            or packet.get("edition") != data["edition"]):
        raise ValueError("试读页格式或固定底本不符")
    if packet.get("through") is not None:
        raise ValueError("试读页只能接收未截章的数据，请在页内选择章节")
    entries = packet.get("entries")
    if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
        raise ValueError("缺少词条列表")
    targets = _ids([e.get("id") for e in entries], "词条")
    if targets not in (TARGETS, EXTENDED, ALL_NOTES):
        raise ValueError("只支持三题、五题或七题完整考据")
    replacements = {e["id"]: e for e in entries}
    withdrawn = _ids(packet.get("withdrawn"), "临时撤项")
    reserved = {c["id"] for e in data["entries"] if e["id"] not in targets for c in e["claims"]}
    if reserved & withdrawn or any(cid.partition(".")[0] not in targets for cid in withdrawn):
        raise ValueError("不可撤回本次考据以外的判断")
    reserved.update(withdrawn)
    _merge_sources(data["sources"], packet.get("sources"))
    for entry in data["entries"]:
        if entry["id"] in replacements:
            _replace_entry(entry, replacements[entry["id"]], packet["sources"], reserved, columns)
    used = {k for e in data["entries"] for c in e["claims"] for k in c["refs"]}
    data["sources"] = {k: s for k, s in data["sources"].items() if k in used}

    # 顶部只显示状态，撤回的编号与内容可能涉及读者尚未看到的章节。
    # 仅从已过章节和父项过滤的可用判断中补检索词，旧页面文件保持不变。
    if columns:
        # 栏目页原有跳转为静态表。副本只为已替换的词条使用当前导航。
        for anchor, replacement in (
            ("const next={boar:", "const next=data.entries.find(row=>row.id===e.id).chapterLinks??{boar:"),
            ("if(next){", "if(next?.length){"),
        ):
            if after.count(anchor) != 1:
                raise ValueError("无法定位试读页的章节导航")
            after = after.replace(anchor, replacement)
    else:
        anchor = ".map(c=>c.statement)].some(term=>"
        if after.count(anchor) != 1:
            raise ValueError("无法定位试读页的候选检索")
        after = after.replace(anchor, ".flatMap(c=>[c.statement,...(c.aliases||[])])].some(term=>")
    status = "临时撤项仅在本副本生效" if withdrawn or packet.get("withdrawn_lines") else "原题保留，未撤项"
    label = "三题考据与察运、魂魄" if targets == EXTENDED else "三题考据"
    if targets == ALL_NOTES:
        label = "七题考据"
    note = f'<p class="shelf note">{label}试读 · 本地资料预览 · {status}</p>'
    if columns:
        state = "本次已撤项" if withdrawn or packet.get("withdrawn_lines") else "其余词条沿用试读样张"
        note = f'<p style="text-align:center;font-size:14px">{label} · 本地副本 · {state}</p>'
    before = before.replace("</header>", "</header>\n" + note)
    # HTML 解析器先于 JSON 解析器运行，须防止材料中的 </script> 提前结束数据块。
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return before + DATA_OPEN + payload.replace("<", "\\u003c") + "</script>" + after
