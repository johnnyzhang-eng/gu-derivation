"""从考据表生成限章候选。只读固定底本，不请求模型或网络。"""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
NOTES = Path(__file__).resolve().parents[1] / "three-questions.md"
EDITION = "30d1bdc087c14e40a91e89be39f7a37f7f65daa9"
READER = "5a277c527be25e0fe9696d9c1ceed5601673d43a"
READER_V2 = "7052cd609565f2a8e8de169206323b85ba4b71b3"
READER_V3 = "d1e973c950e215025e1f6cfe6233a52ae6e66c7e"
BASE = f"https://github.com/johnnyzhang-eng/gu-derivation/blob/{EDITION}/library/"
TOPICS = {"notice": "榜", "boar": "豕", "price": "花"}
EXTRA = {"luck": ("运", "12-luck.md"), "soul": ("魂", "07-soul.md")}
SUPPLEMENT = {"marks": ("痕", "09-marks.md"), "bid": ("价", "10-bid.md"),
              "treasure": ("传", "11-inheritance.md"),
              "cultivation": ("修", "07-essence.md"),
              "rebirth": ("忆", "12-memory.md"),
              "feeding": ("眠", "08-sleep.md")}
DETAILS = {"notice.report", "notice.identity", "notice.night", "notice.belief", "notice.receipt",
           "boar.series", "boar.rare", "boar.flight", "boar.fed", "boar.market", "boar.peer", "boar.next",
           "boar.short", "boar.food", "boar.ration", "boar.hunt", "boar.route", "boar.diet",
           "boar.practice", "boar.strength", "price.leave", "price.cart", "price.quote",
           "price.pack", "price.ask", "price.shop", "price.wilt", "price.storage", "price.threshold",
           "price.advance", "price.wine", "price.period", "price.rate", "price.ledger", "price.recount",
           "price.cash", "price.restock",
           "luck.scout", "luck.reward", "luck.injury", "luck.recipient", "luck.duel", "luck.aid", "luck.twice", "luck.resist",
           "soul.local", "soul.choice", "soul.partial", "soul.estimate", "soul.field", "soul.direct",
           "soul.power", "soul.growth", "soul.thousand", "soul.first", "soul.stones", "soul.ease",
           "soul.margin", "soul.supply", "soul.vessel", "soul.handover", "soul.shell", "soul.cargo",
           "soul.prior", "soul.name", "soul.offer", "soul.pact", "soul.recipe", "soul.sale",
           "soul.spent", "soul.searched", "soul.break", "soul.pack", "soul.newformula"}
# 以下各篇仅将读者问题的直接回答放进概览，其余保留在逐条证据里。
SUMMARY = {
    "feeding": {"feeding.usual", "feeding.rare", "feeding.sleep", "feeding.woken",
                "feeding.falsealarm", "feeding.which", "feeding.awake", "feeding.empty",
                "feeding.excuse", "feeding.witness", "feeding.mimic", "feeding.revert"},
    "rebirth": {"rebirth.site", "rebirth.miss", "rebirth.memory", "rebirth.compare", "rebirth.haul",
                "rebirth.found", "rebirth.lack", "rebirth.picked", "rebirth.all", "rebirth.start",
                "rebirth.control", "rebirth.arc", "rebirth.gone"},
    "cultivation": {"cultivation.quality", "cultivation.early", "cultivation.actual", "cultivation.full",
                    "cultivation.change", "cultivation.declare", "cultivation.confirm", "cultivation.higher"},
    "treasure": {"treasure.kind", "treasure.block", "treasure.got", "treasure.infer",
                 "treasure.fail", "treasure.prior", "treasure.fifty", "treasure.pass", "treasure.jade"},
    "marks": {"marks.wound", "marks.second", "marks.clean", "marks.recovery",
              "marks.ice", "marks.environment", "marks.blood"},
    "bid": {"bid.slip", "bid.policy", "bid.secret", "bid.exception", "bid.record", "bid.buyer"},
}
# 别名随判断进入检索，撤回或限章时跟着判断一起移除。
ALIASES = {
    "feeding.usual": ["断粮", "饿死"], "feeding.rare": ["自封", "自我封印"],
    "feeding.silk": ["酒虫结茧", "白色蚕茧"], "feeding.moon": ["灰石"],
    "feeding.woken": ["唤醒先例"], "feeding.warning": ["误杀"],
    "feeding.stone": ["石中石"], "feeding.which": ["第五块出蛊"],
    "feeding.awake": ["唤醒蟾蛊", "轻鸣"], "feeding.named": ["癞土蛤蟆"],
    "feeding.empty": ["空石", "末石落空"], "feeding.excuse": ["托辞"],
    "feeding.said": ["开出来的"], "feeding.story": ["第六块开出酒虫"],
    "feeding.witness": ["店员证词"], "feeding.retell": ["江鹤"],
    "feeding.mimic": ["模拟封印", "黄金花液"],
    "feeding.route": ["白虫茧", "蒙汗蝶"], "feeding.revert": ["退化还原"],
    "rebirth.site": ["义天山"], "rebirth.want": ["惊鸿乱斗台", "仙蛊屋"],
    "rebirth.miss": ["地下未见", "义天山", "惊鸿乱斗台"], "rebirth.trigger": ["白凝冰", "砚石老人"],
    "rebirth.unknown": ["方源不知情"], "rebirth.failed": ["提前取台未成"],
    "rebirth.travel": ["北原地沟", "定仙游"], "rebirth.formation": ["紫沙荒地", "宇道蛊阵"],
    "rebirth.pick": ["拾取仙材"], "rebirth.haul": ["十八块", "18块"],
    "rebirth.memory": ["记得地点"], "rebirth.offer": ["宝黄天"],
    "rebirth.found": ["春梦果树"], "rebirth.early": ["提前半年"],
    "rebirth.lack": ["不能采果"], "rebirth.guard": ["护树"], "rebirth.need": ["采果条件", "梦道凡蛊"],
    "rebirth.picked": ["大量采摘"], "rebirth.more": ["渡劫后采果"], "rebirth.fruit": ["实际采到"],
    "rebirth.all": ["摘尽"], "rebirth.period": ["一个多月"], "rebirth.news": ["出世消息"], "rebirth.out": ["已出世"],
    "rebirth.start": ["开始接管"], "rebirth.finish": ["彻底接管"], "rebirth.enter": ["正式执掌"],
    "rebirth.control": ["曾经接管"], "rebirth.pilot": ["太白云生代操"], "rebirth.gone": ["台已瓦解"],
    "cultivation.steps": ["小境界"], "cultivation.quality": ["真元品质", "修为判断"],
    "cultivation.early": ["半成", "中阶真元"], "cultivation.guess": ["高碗", "断骨"],
    "cultivation.actual": ["初阶修为", "中阶真元"], "cultivation.full": ["全海精炼", "中阶真元"],
    "cultivation.sea": ["中阶真元"], "cultivation.start": ["中阶真元"], "cultivation.colour": ["中阶真元"],
    "cultivation.wall": ["水膜厚度"], "cultivation.change": ["窍壁变化"],
    "cultivation.declare": ["晋阶自述"], "cultivation.confirm": ["家老确认", "家老确认修为"], "cultivation.check": ["家老验窍"],
    "cultivation.blade": ["月刃威力"], "cultivation.use": ["高阶真元"],
    "cultivation.higher": ["高阶真元"], "cultivation.dark": ["高阶真元"],
    "cultivation.door": ["破门"], "cultivation.defence": ["答辩"],
    "treasure.kind": ["花酒传承", "花酒遗藏", "遗藏", "藏宝"],
    "treasure.leave": ["入口", "甬道"], "treasure.got": ["取蛊", "地藏花"],
    "treasure.powder": ["石粉"], "treasure.collapse": ["塌方"], "treasure.tools": ["铁镐", "铁锹"],
    "treasure.purpose": ["设关"], "treasure.soil": ["湿土"], "treasure.light": ["小光蛊"],
    "treasure.held": ["空窍"], "treasure.use": ["催动"], "treasure.risk": ["回滚"],
    "treasure.flowers": ["取蛊", "地藏花"],
    "treasure.refined": ["当场炼化"], "treasure.door": ["推门"], "treasure.strength": ["开门"],
    "treasure.infer": ["首关", "推石"], "treasure.fail": ["推石", "推不动"],
    "treasure.weight": ["石重", "估重"], "treasure.prior": ["上周", "推石", "45步", "四十五步"],
    "treasure.roll": ["推石"], "treasure.slope": ["上坡", "坡道"],
    "treasure.rest": ["49步", "四十九步"], "treasure.fifty": ["50步", "第五十步", "推石", "平台"],
    "treasure.platform": ["平台"], "treasure.pass": ["绕石", "推石"],
    "notice.posted": ["放榜", "贴榜", "榜单"], "notice.heard": ["第一名"],
    "boar.look": ["外形", "长相", "形貌", "模样", "长啥样"],
    "boar.rank": ["几转", "转数"], "boar.rare": ["稀有"],
    "boar.body": ["肉体改造"], "boar.cap": ["猪力"], "boar.confirmed": ["猪力"],
    "boar.market": ["黒豕蛊"], "boar.peer": ["黒豕蛊"],
    "boar.stack": ["黒豕蛊", "猪力"], "boar.pair": ["黒豕蛊", "猪力"],
    "boar.strength": ["猪力"], "boar.ration": ["喂养", "猪肉"], "boar.diet": ["喂养"],
    "price.mix": ["喂养", "配食"], "price.meal": ["喂养"],
    "price.trade": ["价钱"], "price.mental": ["价钱"], "price.quote": ["价钱"],
    "price.threshold": ["临界点", "成本"], "price.fivedays": ["五日用量", "五天用量"],
    "price.gap": ["三块差额", "余额"], "price.prorated": ["日耗", "折算差额"],
    "price.keep": ["储存"], "price.wilt": ["保存"], "price.storage": ["保存"],
    "luck.see": ["运道", "察运蛊"], "luck.remaining": ["余量"], "luck.restriction": ["适用范围"],
    "marks.wound": ["互斥", "疗伤"], "marks.closure": ["治疗"], "marks.beast": ["治疗"],
    "marks.clean": ["清痕", "疗伤"],
    "marks.environment": ["相容", "陨石火雨"], "marks.ice": ["冰雪道痕", "残痕"],
    "marks.dual": ["兼修"], "marks.blood": ["同修"], "marks.recovery": ["痊愈"],
    "bid.slip": ["竞价", "报价"], "bid.record": ["署名报价", "价纸"],
    "bid.signed": ["署名"], "bid.difference": ["价差"], "bid.estimate": ["价差"],
    "bid.secret": ["价格保密"], "bid.exception": ["报数", "披露"], "bid.bought": ["黑豕蛊"],
    "bid.expense": ["合炼成本"], "bid.display": ["标价", "市价"],
    "soul.nourish": ["胆识蛊与魂魄", "壮魂", "荡魂山"],
    "soul.look": ["出石", "长啥样", "模样", "外形"], "soul.shell": ["外形"],
    "soul.capacity": ["容量", "一囊一蛊"], "soul.container": ["蛊中蛊"],
    "soul.repair": ["被搜魂者", "搜魂受损"], "soul.heal": ["壮魂"], "soul.risk": ["凝练"], "soul.command": ["驭狼"],
    "soul.refine": ["炼魂"], "soul.pending": ["千人级狼人魂"], "soul.change": ["离山", "储存"], "soul.local": ["就地采集"],
}
SPEAKER = {"原文": "所引章题或正文", "现场": "现场经过", "对话": "当事人对话", "转述": "侍卫", "心声": "当事人", "冲突": "证据边界",
           "叙述": "叙述者", "自述": "方源", "排除": "编辑核对", "未证": "证据边界", "推断": "整理者", "换算": "整理者"}


# 只转换下列已逐句核对的量词。考据改写后，先核对新句，避免交付旧数字。
QUANTITIES = {
    "rebirth.haul": ("十八块仙材又全部到了方源手里", dict(quantity=18, unit="块", transaction="取得")),
    "price.trade": ("一块元石买了十片月兰花瓣", dict(quantity=10, unit="片", paid=1, currency="元石", transaction="成交")),
    "price.meal": ("每顿两片，每天两顿", dict(mealsPerDay=2, quantityPerMeal=2, unit="片")),
    "price.five": ("一块元石十片、单喂每顿两片计算，够五顿", dict(meals=5)),
    "price.fivedays": ("每天四片花瓣计算，喂满五天需要二十片", dict(quantityForFiveDays=20, unit="片")),
}


def git_file(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def git_blob(commit, path):
    return subprocess.check_output(["git", "rev-parse", f"{commit}:{path}"],
                                   cwd=ROOT, text=True).strip()


def index():
    data = git_file(EDITION, "library/docs/chapter_index.csv").decode("utf-8-sig")
    return {(int(row["volume"][1]), int(row["file_chapter_number"])): row
            for row in csv.DictReader(io.StringIO(data))}


def locate(link, chapters, cache, sources):
    match = re.fullmatch(r"\[卷(\d+) 文件(\d+)(?: 题(\d+))? 行(\d+)(?:–(\d+))?\]\((.+)\)", link)
    if not match:
        raise ValueError(f"无法识别原文链接 {link}")
    v, f, heading, a, b, url = match.groups()
    v, f, a, b = map(int, (v, f, a, b or a))
    row = chapters[v, f]
    path = row["path"]
    target = BASE + path + f"#L{a}" + (f"-L{b}" if b != a else "")
    # 省略题号只表示同号。题号不能替代文件号来选章。
    h = int(heading) if heading else f
    if url != target or h < 1 or h != int(row["heading_chapter_number"]):
        raise ValueError(f"链接、题号或底本不符 {url}")
    if path not in cache:
        raw = (ROOT / "library" / path).read_bytes()
        if sha256(raw).hexdigest() != row["sha256"] or raw != git_file(EDITION, "library/" + path):
            raise ValueError(f"底本有变化 {path}")
        blob = git_blob(EDITION, "library/" + path)
        cache[path] = raw, blob
    raw, blob = cache[path]
    lines = raw.splitlines(keepends=True)
    if not 1 <= a <= b <= len(lines):
        raise ValueError(f"行号越界 {url}")
    start = len(b"".join(lines[:a-1]))
    excerpt = b"".join(lines[a-1:b]).rstrip(b"\r\n")
    key = f"{v}.{f}.{a}" + (f"-{b}" if a != b else "")
    sources[key] = dict(volume=v, file=f, heading=h, first=a, last=b, startByte=start,
                        endByte=start+len(excerpt), sha256=sha256(excerpt).hexdigest(),
                        fileSha256=row["sha256"], blob=blob)
    return key


def parse(notes, chapters, topics=TOPICS, filename="three-questions.md"):
    """每行是一个判断。父项必须已出现。依次尝试可选依据，不能只取半条路径。"""
    sources, cache, rows = {}, {}, {}
    for number, line in enumerate(notes.splitlines(), 1):
        line = line.strip()
        if not line.startswith("|"):
            if "<br>`" in line:
                raise ValueError(f"第 {number} 行缺少表格起始符")
            continue
        if line in {"| 判断 | 依据 | 可读到的内容 | 限制 |", "| --- | --- | --- | --- |"}:
            continue
        try:
            if not line.endswith("|"):
                raise ValueError("表格没有结束")
            label, evidence, statement, limit = [x.strip() for x in line[1:-1].split("|")]
            title, token = label.split("<br>")
            cid = token.strip("`")
            topic, name = cid.split(".")
            kind, items = evidence.split(" · ", 1)
            if (topic not in topics or not title.startswith(topics[topic] + " ")
                    or not re.fullmatch("[a-z]+", name) or token != f"`{cid}`" or cid in rows
                    or kind not in SPEAKER or not statement or not limit):
                raise ValueError("判断编号、类型或内容有误")
            paths = []
            for group in items.split(" 或 "):
                refs, parents = [], []
                for item in re.split("、| \\+ ", group):
                    if item.startswith("`") and item.endswith("`"):
                        parent = item[1:-1]
                        if parent not in rows or not parent.startswith(topic + ".") or parent in parents:
                            raise ValueError(f"缺少前置判断或重复引用 {parent}")
                        parents.append(parent)
                    else:
                        refs.append(locate(item, chapters, cache, sources))
                paths.append((refs, parents))
            rows[cid] = (f"docs/notes/{filename}#L{number}", title, kind, paths, statement, limit)
        except (ValueError, KeyError) as exc:
            raise ValueError(f"{filename} 第 {number} 行有误，{exc}") from exc
    if set(k.split(".")[0] for k in rows) != set(topics):
        raise ValueError(f"{filename} 缺少整组考据")
    return rows, sources


def excluded_refs(ranges, chapters, sources):
    """对固定底本的闭区间求交。不能将剩余半段当作原来的完整依据。"""
    excluded = set()
    for spec in ranges:
        match = re.fullmatch(r"([1-6])\.([1-9]\d*)\.([1-9]\d*)(?:-([1-9]\d*))?", spec)
        if not match:
            raise ValueError(f"撤回范围应为 卷.文件.首行[-末行]，收到 {spec}")
        v, f, a, b = match.groups()
        v, f, a, b = map(int, (v, f, a, b or a))
        chapter = chapters.get((v, f))
        if not chapter or a > b:
            raise ValueError(f"撤回范围不在底本内 {spec}")
        hits = {key for key, row in sources.items()
                if (row["volume"], row["file"]) == (v, f)
                and row["first"] <= b and a <= row["last"]}
        if not hits:
            raise ValueError(f"本次考据没有引用这段原文 {spec}")
        # 目录的末行可能包含末尾换行后的空位。与 locate 同按原文件实际行计数。
        if b > len(git_file(EDITION, "library/" + chapter["path"]).splitlines()):
            raise ValueError(f"撤回范围不在底本内 {spec}")
        excluded.update(hits)
    return excluded


def materials(notes, extended=False, all_notes=False):
    """保留全部备选依据。一次读取可复算多个截止章和撤回组合。"""
    chapters = index()
    rows, sources = parse(notes, chapters)
    hashes = {NOTES.name: sha256(notes.encode()).hexdigest()}
    additions = dict(EXTRA) if extended or all_notes else {}
    if all_notes:
        additions.update(SUPPLEMENT)
    for topic, (prefix, filename) in additions.items():
        text = (NOTES.parent / filename).read_text(encoding="utf-8")
        extra_rows, extra_sources = parse(text, chapters, {topic: prefix}, filename)
        rows.update(extra_rows)
        sources.update(extra_sources)
        hashes[filename] = sha256(text.encode()).hexdigest()
    return chapters, rows, sources, hashes, [*TOPICS, *additions]


def build(notes, through=None, withdrawn=(), withdrawn_lines=(), extended=False, all_notes=False):
    return select(materials(notes, extended, all_notes), through, withdrawn, withdrawn_lines)


def feeding_rule(cid):
    return cid in {"feeding.usual", "feeding.delay", "feeding.rare", "feeding.condition", "feeding.sleep",
                   "feeding.moon", "feeding.shell", "feeding.silk", "feeding.woken", "feeding.certain",
                   "feeding.probe", "feeding.gentle", "feeding.weak", "feeding.flower", "feeding.earth",
                   "feeding.mimic", "feeding.different", "feeding.ability", "feeding.same"}


def select(catalog, through=None, withdrawn=(), withdrawn_lines=()):
    chapters, rows, sources, hashes, topics = catalog
    if through is not None and through not in chapters:
        raise ValueError("截止章不在底本目录内")
    excluded = excluded_refs(withdrawn_lines, chapters, sources)
    unknown = set(withdrawn) - rows.keys()
    if unknown:
        raise ValueError(f"撤回的判断不存在 {sorted(unknown)}")
    entries = {name: dict(id=name, claims=[], lead=[]) for name in topics}
    active = {}
    visible = {}
    for cid, (note, title, kind, paths, statement, limit) in rows.items():
        if cid in withdrawn:
            continue
        choices = []
        for direct, parents in paths:
            if not excluded.isdisjoint(direct) or not all(p in active for p in parents):
                continue
            refs = list(dict.fromkeys(direct + [k for p in parents for k in active[p]]))
            earliest = max((sources[r]["volume"], sources[r]["file"]) for r in refs)
            if through is None or earliest <= through:
                choices.append((earliest, refs, parents))
        if not choices:
            continue
        # 全书导出也采用最早足以证明此项的一组依据，供试读页向前切章。
        _, refs, parents = min(choices, key=lambda x: x[0])
        human = kind in {"推断", "未证", "冲突", "排除"} or cid in {
            "feeding.usual", "feeding.delay", "feeding.rare", "feeding.condition", "feeding.sleep", "feeding.woken",
            "feeding.suspect", "feeding.odds", "feeding.probe", "feeding.gentle", "feeding.rumour",
            "feeding.which", "feeding.weak", "feeding.named", "feeding.species", "feeding.cost",
            "feeding.prior", "feeding.excuse", "feeding.possible", "feeding.origin", "feeding.cave",
            "feeding.shop", "feeding.said", "feeding.story", "feeding.witness", "feeding.retell",
            "feeding.loss", "feeding.route", "feeding.ability", "feeding.butterfly", "feeding.revert",
            "rebirth.return", "rebirth.pause", "rebirth.site", "rebirth.want", "rebirth.guess",
            "rebirth.trigger", "rebirth.unknown", "rebirth.wait", "rebirth.centre", "rebirth.wing",
            "rebirth.sand", "rebirth.route", "rebirth.before", "rebirth.early", "rebirth.period",
            "rebirth.visit", "rebirth.power", "rebirth.control", "rebirth.pilot", "rebirth.dream",
            "rebirth.gone", "rebirth.later", "rebirth.compare",
            "cultivation.goal", "cultivation.guess", "cultivation.plan", "cultivation.defence",
            "cultivation.secret", "cultivation.budget", "cultivation.whole", "cultivation.limit",
            "notice.heard", "treasure.collapse", "treasure.tools", "treasure.purpose", "treasure.infer",
            "treasure.weight", "treasure.prior", "treasure.risk", "treasure.strength", "treasure.flowers",
            "boar.remove", "notice.identity", "price.cart", "luck.remaining", "luck.restriction",
            "soul.prior", "soul.supply", "soul.newformula", "soul.repair", "soul.purchase",
            "boar.test", "boar.recall", "price.mental", "luck.estimate", "luck.resist",
            "price.ledger", "price.wine",
            "bid.policy", "bid.secret", "bid.exception", "bid.offer", "bid.motive",
            "bid.suspect", "bid.attention", "bid.estimate", "bid.missed", "bid.appeal",
            "bid.winner", "bid.buyer", "bid.unaware", "bid.rebuff", "bid.future",
            "marks.environment", "marks.organs", "marks.counter", "marks.stars",
            "marks.usual", "marks.mortal", "marks.cost", "marks.beast", "marks.exposure"}
        verdict = kind if kind in {"未证", "冲突", "排除"} else "支持"
        entry = entries[cid.split(".")[0]]
        claim = dict(id=cid, relation=title, statement=statement, kind=kind, source=SPEAKER[kind],
                     condition="、".join(parents) if parents else "限所列原文和当时情境",
                     refs=refs, limit=limit, grade=None if verdict != "支持" else "B" if kind in {"推断", "换算"} else "A",
                     verdict=verdict, parents=parents, review="pending",
                     life=("方源前世的经历，由本世叙述追记" if cid in {"feeding.loss", "feeding.rumour"}
                           else "花酒行者生前至身后的回顾" if cid in {"feeding.butterfly", "feeding.revert"}
                           else "卷一叙述的条件与举例，未指明特定一世"
                           if feeding_rule(cid)
                           else "义天山一役后回到炼蛊时这一轮，前事按文中回顾区分"
                           if entry["id"] == "rebirth" else "方源重生回青茅山后这一世"),
                     revision=2 if cid in {"soul.purchase", "soul.whereabouts"} else 1,
                     review_route="human" if human else "independent_agent",
                     review_reason="请未参与者核对判断边界" if human else "核对同版原文和适用条件",
                     note=note)
        if verdict == "排除":
            # 把被否定的说法和纠正分开，二者共用同一组可撤回的依据。
            wrong, sep, correction = statement.partition("<br>纠正　")
            if not sep or not wrong.strip() or not correction.strip() or "<br>" in correction:
                raise ValueError(f"{note} 排除项须分别写出原说法和纠正")
            claim.update(statement=wrong, correction=correction)
        if verdict == "支持" and cid == "boar.rank":
            rank = re.fullmatch(r"白豕蛊是([一二三四五六七八九十]转)蛊虫。", statement)
            if not rank:
                raise ValueError(f"{note} 的转数须从判断原句中读取")
            claim["rank"] = rank.group(1)
        if verdict == "支持" and cid in QUANTITIES:
            phrase, amounts = QUANTITIES[cid]
            if phrase not in statement:
                raise ValueError(f"{note} 的量词已变，请复核结构化数值")
            claim["amounts"] = amounts.copy()
        if verdict == "支持" and cid in ALIASES:
            claim["aliases"] = ALIASES[cid]
        entry["claims"].append(claim)
        visible.update({k: sources[k] for k in refs})
        if verdict == "支持":
            active[cid] = refs
            if cid not in DETAILS and (entry["id"] not in SUMMARY or cid in SUMMARY[entry["id"]]):
                entry["lead"].append(cid)
    return dict(edition=EDITION, through=through, withdrawn=sorted(set(withdrawn)),
                withdrawn_lines=sorted(set(withdrawn_lines)),
                notes_sha256=hashes[NOTES.name], note_hashes=hashes, entries=list(entries.values()),
                sources=visible, verified_claims=[], answer=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extended", action="store_true", help="三题之外，一并载入察运和魂魄考据")
    parser.add_argument("--all-notes", action="store_true", help="加载十一题，含道痕、树屋竞价、力量传承、真元修为、重生记忆与断粮唤醒")
    parser.add_argument("--through", help="截止卷和文件号，例如 1-71")
    parser.add_argument("--withdraw", action="append", default=[], help="临时撤回判断，可重复")
    parser.add_argument("--withdraw-lines", action="append", default=[], metavar="卷.文件.首行[-末行]",
                        help="试撤考据引用的原文，如 1.21.15 或 1.23.29-31，可重复")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--html-v3", action="store_true", help="用属性版模板生成独立试读副本")
    output.add_argument("--html-v2", action="store_true", help="用栏目版模板生成独立试读副本")
    output.add_argument("--html", action="store_true", help="输出全书试读页副本，在页内切章")
    args = parser.parse_args()
    reader = None
    if args.html or args.html_v2 or args.html_v3:
        reader = READER_V3 if args.html_v3 else READER_V2 if args.html_v2 else READER
    if args.through and reader:
        parser.error("HTML 请用页面内的截止章选择器")
    try:
        through = tuple(map(int, args.through.split("-"))) if args.through is not None else None
        packet = build(NOTES.read_text(encoding="utf-8"), through, args.withdraw, args.withdraw_lines,
                       args.extended, args.all_notes)
        if reader:
            from preview import render
            template = git_file(reader, "docs/notes/encyclopedia-preview/gu-reader.html").decode()
            print(render(template, packet))
        else:
            print(json.dumps(packet, ensure_ascii=False, indent=2))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
