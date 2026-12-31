"""将上游已处理撤项、按依赖排序的考据材料装入试读页副本。"""

from hashlib import sha256
import json
import re


# 三版 gu-reader.html 的格式名相同，按已复核的页面字节区分。
TEMPLATE_SHA256 = "127d66b94d2f9dfa394e7e96033e525c510c95cbddd59a1d9100e6fc1942284c"
V2_SHA256 = "56b96be49b6f51d28aa68705d9293d5ba4d1d276a2b648c99a52e814af8bc27d"
V3_SHA256 = "005b8f865cc2a4f15210fb396c5d2205ea3a11d69f11960ec49ead3340d1b5f5"
TARGETS = {"boar", "notice", "price"}
EXTENDED = TARGETS | {"soul", "luck"}
DATA_OPEN = '<script type="application/json" id="source-data">'
ALL_NOTES = EXTENDED | {"bid", "marks"}
WITH_TREASURE = ALL_NOTES | {"treasure"}
WITH_CULTIVATION = WITH_TREASURE | {"cultivation"}
WITH_REBIRTH = WITH_CULTIVATION | {"rebirth"}
WITH_FEEDING = WITH_REBIRTH | {"feeding"}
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
    if entry["id"] == "treasure":
        entry["name"] = "花酒行者的力量传承"
        entry["question"] = "花酒行者的力量传承中，有哪些已知的关卡和物品？"
        entry["keywords"] = ["花酒行者", "传承"]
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
             "soul.capacity": "容量", "soul.repair": "修复", "soul.rest": "例外", "soul.disposable": "一次性"},
}
V2_LEAD = {
    "notice": ("notice.heard", "notice.doubt", "notice.posted"),
    "boar": ("boar.body", "boar.lasting"),
    "price": ("price.trade", "price.meal", "price.five"),
    "luck": ("luck.see", "luck.estimate", "luck.later"),
    "soul": ("soul.nourish", "soul.first", "soul.heal", "soul.risk"),
    "marks": ("marks.wound", "marks.clean", "marks.recovery"),
    "bid": ("bid.slip", "bid.policy", "bid.record"),
    "treasure": ("treasure.kind", "treasure.leave"),
    "cultivation": ("cultivation.quality",),
    "rebirth": ("rebirth.memory",),
    "feeding": ("feeding.usual", "feeding.rare"),
}


# 属性版仅把已逐项区分过的设定放入正文。新增经历默认只提供定位。
# 每组首项是概览。章内若尚无该项，原页会从可见属性中选第一项。
ATTRIBUTES = {
    "notice": ("report", "night", "heard", "posted"),
    "boar": ("body", "series", "rare", "market", "lasting", "look", "flight", "rank",
             "peer", "route", "next", "ration", "cap", "defense", "stack"),
    "price": ("meal", "trade", "keep", "mix", "wilt", "five", "days", "fivedays", "ten", "threshold"),
    "luck": ("scout", "see", "resist"),
    "soul": ("nourish", "look", "local", "risk", "change", "container", "wrap", "capacity",
             "spent", "repair", "rest", "disposable", "mortal"),
    "marks": ("wound", "second", "beast", "environment"),
    "bid": ("slip", "highest", "signed", "window", "policy", "secret", "exception", "settlement", "record"),
    "treasure": ("kind", "leave", "block", "got", "slope", "platform", "chamber", "jade"),
    "cultivation": ("quality", "steps", "wall"),
    "feeding": ("usual", "rare", "condition", "delay", "sleep", "moon", "shell", "silk", "woken",
                "probe", "gentle", "weak", "flower", "earth", "mimic", "ability"),
    "rebirth": ("memory", "formation", "grade", "tree", "anchor", "need", "power"),
}

# 有些行同时记载了人物动作和属性。只摘出该次观察、说法或记录能支持的部分。
# 原句一旦改动，必须重新核对短写。未经缩写的完整判断始终可从考据表或 JSON 读取。
SHORT_TEXT = {
    "notice.night": ("方源夜里去了学堂，准备领取头名奖励。", "夜间的记载只写到准备领取头名奖励。"),
    "notice.heard": ("天还没亮透，一名侍卫告诉方正，方源前一夜已经领了头名奖励。方正起初不信，另一名侍卫说家老已确认此事。",
                     "据天亮前两名侍卫分别转述，头名奖励在前一夜已领取，此事已由学堂家老确认。"),
    "notice.posted": ("太阳升高后，学堂的公告墙上才贴出榜单。榜上只有两人，依次是方源和方正。",
                      "太阳升高后，学堂的公告墙上才贴出榜单，榜上只有两人。"),
    "boar.look": ("方源认出的白豕蛊像一只乳白色的瓢虫，约有拇指甲盖大。俯看近圆，头小腹大，甲壳发亮，六只乳白色的细脚藏在腹下。",
                  "这只白豕蛊像一只乳白色的瓢虫，约有拇指甲盖大。俯看近圆，头小腹大，甲壳发亮，六只乳白色的细脚藏在腹下。"),
    "boar.cap": ("白豕蛊最多能给方源添一猪之力。", "这次记载的增力上限为一猪之力。"),
    "price.trade": ("方源在江牙这里用一块元石买了十片月兰花瓣，当面验过。", "这笔成交的价格是一块元石买十片月兰花瓣。"),
    "luck.see": ("方源在塔顶催动察运蛊，见到许多气运，其中两道格外浑厚。黑楼兰的气运像青色巨柱，太白云生的气运像一片火烧云。",
                 "这次观察到许多气运，其中两道格外浑厚，分别像青色巨柱和一片火烧云。"),
    "luck.resist": ("战后方源运势低迷，意味着变化趋势不利。凭当时的实力，他仍有能力抵抗不利的变化。",
                    "这次战后运势低迷，意味着变化趋势不利。凭当时的实力，仍可抵抗不利变化。"),
    "soul.repair": ("胆识蛊修复了被搜魂者东方长凡的魂魄，方源随后继续搜魂。",
                    "有一次搜魂后，胆识蛊修复了被搜魂者的魂魄。"),
    "soul.look": ("方源敲开胆石，飞出的胆识蛊化作一道灰光，钻入他体内。", "这只胆识蛊飞出胆石时化作一道灰光。"),
    "soul.local": ("当时胆石搬不走，取出的胆识蛊只能存在一瞬。方源只能亲自在荡魂山上就地取用。",
                   "当时胆石搬不走，只能在荡魂山就地采集，取出的胆识蛊只能存在一瞬。"),
    "marks.wound": ("飞剑鼠抓伤黑楼兰的左臂。伤口处的金道道痕排斥她仙体的力道道痕，妨碍了她原本很强的恢复能力。",
                    "飞剑鼠抓出的伤口中，金道道痕排斥仙体的力道道痕，妨碍了伤口恢复。"),
    "marks.second": ("石磊化作铁冠鹰，腹部受伤后流血不止。伤口里的星道道痕妨碍鹰身自愈。",
                     "铁冠鹰腹部伤口里的星道道痕妨碍鹰身自愈。"),
    "bid.slip": ("古月药姬教孙女在纸上写下愿出的价钱，投进柜台侧面的孔里。",
                 "按药姬的说明，竞买酒虫要在纸上写下出价，投进柜台侧面的孔里。"),
    "bid.signed": ("药姬写价、署上自己的姓名，把折好的纸交给孙女投入柜台。",
                   "这次投标时，写有报价和姓名的纸被折好后投入柜台。"),
    "bid.exception": ("药姬要求按上笔酒虫成交价计价。她追问后，管事答应并报出了一个价格。",
                      "在被要求按上笔酒虫成交价计价后，管事同意并报出了一个价格。"),
    "bid.policy": ("药乐追问谁买走了酒虫。女店员答称按行规不公布顾客资料。", "据女店员答复，按行规不公布顾客资料。"),
    "bid.secret": ("药姬改问成交价，女店员说价格也要保密。", "据女店员答复，成交价也要保密。"),
    "bid.record": ("在书房里，贾富把一叠竹纸推给方源。方源认出是自己这几天的报价，每笔下面都有自己的签名。",
                   "贾富手里有多日的报价单，每笔报价下都留有报价人的签名。"),
    "treasure.got": ("地藏花蛊的花心里藏着一只白豕蛊，方源取出时它还在沉睡。",
                     "地藏花蛊的花心里藏着一只白豕蛊，取出时还在沉睡。"),
    "treasure.chamber": ("巨石之后的密室里另有一扇灰色石门。方源暂称此处为第二密室。",
                         "巨石之后的密室里另有一扇灰色石门。此处暂称第二密室。"),
}


def _attribute(row):
    cid = row["noteId"]
    topic, key = cid.split(".")
    row["relation"] = row["relation"].split(" · ")[-1]
    if row["verdict"] != "支持":
        row["role"] = "issue"
    elif key not in ATTRIBUTES[topic]:
        row.update(role="locator", statement=None)
        for field in ("condition", "limit", "life", "aliases", "amounts"):
            row.pop(field, None)
    else:
        row["role"] = "fact"
        if cid in SHORT_TEXT:
            sentence, short = SHORT_TEXT[cid]
            if row["statement"] != sentence:
                raise ValueError(f"{cid} 的考据已变，请核对属性版摘写")
            row["statement"] = short
        if cid == "price.five":
            basis = {"price.trade": "按这笔成交价", "price.mental": "按原文心算的单价", "price.quote": "按后文的比价"}
            price = [basis[k] for k in row["parents"] if k in basis]
            if len(price) != 1:
                raise ValueError("五顿的折算须有唯一适用的价格依据")
            row["statement"] = price[0] + "，" + row["statement"].removeprefix("按")
        if cid == "soul.mortal":
            if "胆识蛊是凡蛊" not in row["statement"]:
                raise ValueError("请核对胆识蛊的类别")
            row["classification"] = "凡蛊"


def _columns(entry, sources, attributes):
    """只投影考据表的判断。其余词条和检索引擎不改。"""
    def mapped(cid):
        return V2_IDS.get(cid, cid)

    # 只继承含义相同的别名。治疗与兼修各有独立依据，按表内判断入场。
    terms = {a["claim"]: a["terms"] for a in entry["aliases"]}
    rename = {"boar.ration": "boar.feed", "price.mental": "price.calc", "price.quote": "price.compare"}
    if attributes:
        rename.update({"boar.route": "boar.recipe", "soul.nourish": "soul.power", "soul.mortal": "soul.treat"})
    elif entry["id"] == "treasure":
        terms["treasure.leave"] = ["入口", "甬道"]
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
        if attributes:
            _attribute(row)
        claims.append(row)
        if row["verdict"] == "支持":
            inherited = terms.get(rename.get(cid, row["id"]), [])
            if cid in {"marks.wound", "marks.environment"}:
                inherited = [t for t in inherited if t not in {"治疗", "兼修"}]
            # 经过可用指定别名定位，但不把经过的正文或标题放进搜索。
            words = list(dict.fromkeys(item.get("aliases", []) + inherited))
            if words:
                aliases.append(dict(claim=row["id"], terms=words))
    _ids([c["id"] for c in claims], "栏目版判断")
    ids = [c["id"] for c in claims if c["verdict"] == "支持"]
    name = entry["id"]
    if "nameNeeds" in entry and entry["nameNeeds"] not in ids:
        entry["name"] = entry.pop("early")
        del entry["nameNeeds"]
    if "questionNeeds" in entry and entry["questionNeeds"] not in ids:
        entry["question"] = "读到这里，书中交代了什么？"
        del entry["questionNeeds"]
    if attributes:
        facts = [f"{name}.{key}" for key in ATTRIBUTES[name] if f"{name}.{key}" in ids]
        entry.update(claims=claims, aliases=aliases, lead=facts[:1], details=facts[1:])
        return
    lead = [k for k in V2_LEAD[name] if k in ids] or ids[:1]
    if name in V2_NAV:
        links = []
        for row in claims:
            if row["id"] in ids and row["id"] in V2_NAV[name]:
                v, f = max((sources[k]["volume"], sources[k]["file"]) for k in row["refs"])
                links.append([f"{v}-{f}", V2_NAV[name][row["id"]]])
        entry["chapterLinks"] = links
    if name in {"treasure", "cultivation", "rebirth", "feeding"}:
        links = {}
        # 同章有多项时，重生题先用概览对应的判断，避免文件 353 只标出开头的“仍需时间”。
        rows = claims
        if name in {"rebirth", "feeding"}:
            rows = sorted(claims, key=lambda c: (c["id"] not in lead, c["id"] not in entry["lead"]))
        for row in rows:
            if row["id"] in ids:
                date = max((sources[k]["volume"], sources[k]["file"]) for k in row["refs"])
                links.setdefault(date, row["relation"].split(" · ")[-1])
        entry["chapterLinks"] = [[f"{v}-{f}", label] for (v, f), label in sorted(links.items())]
    # 按章突出的判断仍在详情中。原页会在进入概览时自动从详情中去重。
    entry.update(claims=claims, aliases=aliases, lead=lead,
                 spotlight=[mapped(k) for k in entry["lead"]],
                 details=[k for k in ids if k not in lead], more=[])
    if name == "soul":
        entry.update(name="魂魄与修炼", category="07", related=["08", "10"],
                     question="怎样区分疗伤、壮魂和凝练？")
    if name == "marks" and "marks.environment" in ids:
        entry["questionNeeds"] = "marks.environment"


def _replace_entry(entry, incoming, sources, reserved, digest):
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
    if digest != TEMPLATE_SHA256:
        _columns(entry, sources, digest == V3_SHA256)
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
    if digest not in (TEMPLATE_SHA256, V2_SHA256, V3_SHA256):
        raise ValueError("试读页模板与已核版本不符")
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
    if targets not in (TARGETS, EXTENDED, ALL_NOTES, WITH_TREASURE, WITH_CULTIVATION, WITH_REBIRTH, WITH_FEEDING):
        raise ValueError("只支持三题、五题、七题、八题、九题、十题或十一题完整考据")
    replacements = {e["id"]: e for e in entries}
    withdrawn = _ids(packet.get("withdrawn"), "临时撤项")
    reserved = {c["id"] for e in data["entries"] if e["id"] not in targets for c in e["claims"]}
    if reserved & withdrawn or any(cid.partition(".")[0] not in targets for cid in withdrawn):
        raise ValueError("不可撤回本次考据以外的判断")
    reserved.update(withdrawn)
    _merge_sources(data["sources"], packet.get("sources"))
    # 三版样张都没有以下词条。检索词随各条判断生效，酒虫仍沿用原稿。
    for entry in (
        dict(id="cultivation", name="真元与修为", category="07", related=["08"],
             question="真元和蛊师的修为有什么关系？"),
        dict(id="rebirth", name="重生与记忆", category="12", related=["08", "10"],
             question="重生后，记得一件东西在哪里，就能拿到它吗？"),
        dict(id="feeding", name="断粮与唤醒", category="08", related=["07", "11"],
             question="蛊虫沉睡，是因为断了粮吗？"),
    ):
        if entry["id"] in targets:
            entry["keywords" if digest == TEMPLATE_SHA256 else "aliases"] = []
            data["entries"].append(entry)
    # 选入总数固定。目录由各版引擎按当前可见的支持项生成。
    count = len(data["entries"])
    scope = "限章或撤回证据后，目录只列仍有依据的词条。"
    if digest == TEMPLATE_SHA256:
        before = before.replace("检索 16 个样张", "检索试读词条")
        before = before.replace("16 个试读词条，", f"本批选入 {count} 个试读词条。{scope}")
    else:
        if digest == V3_SHA256:
            scope += "仅余人物经历的出处时不单列。"
        before = before.replace("试读本从六卷中选取 16 个词条。", f"本批选入 {count} 个词条。{scope}")
    for entry in data["entries"]:
        if entry["id"] in replacements:
            _replace_entry(entry, replacements[entry["id"]], packet["sources"], reserved, digest)
    used = {k for e in data["entries"] for c in e["claims"] for k in c["refs"]}
    data["sources"] = {k: s for k, s in data["sources"].items() if k in used}

    # 顶部只显示状态，撤回的编号与内容可能涉及读者尚未看到的章节。
    # 仅从已过章节和父项过滤的可用判断中补检索词，旧页面文件保持不变。
    if digest == V2_SHA256:
        # 栏目页原有跳转为静态表。副本只为已替换的词条使用当前导航。
        for anchor, replacement in (
            ("const next={boar:", "const next=data.entries.find(row=>row.id===e.id).chapterLinks"
                                  "?.filter(([at])=>Reader.cutoff(at)<=Reader.cutoff(chapter))??{boar:"),
            ("if(next){", "if(next?.length){"),
        ):
            if after.count(anchor) != 1:
                raise ValueError("无法定位试读页的章节导航")
            after = after.replace(anchor, replacement)
    elif digest == V3_SHA256 and "rebirth" in targets:
        # 早期章节可能只剩人物经历。保留原文索引，但不跳到词条尚未出现的目录。
        anchor = "})))].sort((a,b)=>a-b);"
        if after.count(anchor) != 1:
            raise ValueError("无法定位属性版的章节导航")
        after = after.replace(anchor, """})))].filter(date=>{
    if(e.id!=='rebirth'&&e.id!=='feeding')return true;
    const at=Math.floor(date/10000)+'-'+date%10000;
    return Reader.list(data,at).some(row=>row.id===e.id);
  }).sort((a,b)=>a-b);""")
        if "feeding" in targets:
            # 08 中的喂养专题没有自身的转数。保留其他蛊虫的原标签。
            rank = "else if(e.category==='蛊虫')$('entryTitle').append"
            if after.count(rank) != 1:
                raise ValueError("无法定位属性版的转数标签")
            after = after.replace(rank, "else if(e.category==='蛊虫'&&e.id!=='feeding')$('entryTitle').append")
    elif digest == TEMPLATE_SHA256:
        anchor = ".map(c=>c.statement)].some(term=>"
        if after.count(anchor) != 1:
            raise ValueError("无法定位试读页的候选检索")
        after = after.replace(anchor, ".flatMap(c=>[c.statement,...(c.aliases||[])])].some(term=>")
        if "cultivation" in targets:
            anchor = "c.refs.forEach(k=>body.append(reference(k)));"
            if after.count(anchor) != 1:
                raise ValueError("无法定位试读页的纠误说明")
            after = after.replace(anchor, anchor + "if(c.correction)body.append(make('p','纠正　'+c.correction));")
    status = "临时撤项仅在本副本生效" if withdrawn or packet.get("withdrawn_lines") else "原题保留，未撤项"
    label = "三题考据与察运、魂魄" if targets == EXTENDED else "三题考据"
    if targets == ALL_NOTES:
        label = "七题考据"
    if targets == WITH_TREASURE:
        label = "八题考据"
    if targets == WITH_CULTIVATION:
        label = "九题考据"
    if targets == WITH_REBIRTH:
        label = "十题考据"
    if targets == WITH_FEEDING:
        label = "十一题考据"
    note = f'<p class="shelf note">{label}试读 · 本地资料预览 · {status}</p>'
    if digest != TEMPLATE_SHA256:
        state = "本次已撤项" if withdrawn or packet.get("withdrawn_lines") else "其余词条沿用试读样张"
        note = f'<p style="text-align:center;font-size:14px">{label} · 本地副本 · {state}</p>'
    before = before.replace("</header>", "</header>\n" + note)
    # HTML 解析器先于 JSON 解析器运行，须防止材料中的 </script> 提前结束数据块。
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return before + DATA_OPEN + payload.replace("<", "\\u003c") + "</script>" + after
