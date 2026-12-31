"""从仓库根目录运行 python3 docs/notes/encyclopedia/test_preview_attributes.py。"""

from copy import deepcopy
import json
import shutil
import subprocess
import unittest

import build
import preview


def data(page):
    return json.loads(page.split(preview.DATA_OPEN)[1].split("</script>")[0])


def entry(packet, name):
    return next(e for e in packet["entries"] if e["id"] == name)


class AttributeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = build.materials(build.NOTES.read_text(encoding="utf-8"), all_notes=True)
        cls.packet = build.select(cls.catalog)
        cls.templates = {
            commit: build.git_file(commit, "docs/notes/encyclopedia-preview/gu-reader.html").decode()
            for commit in (build.READER, build.READER_V2, build.READER_V3)
        }
        cls.template = cls.templates[build.READER_V3]

    def test_search_target_recovery_and_caster_exhaustion(self):
        def index(*lines):
            packet = build.select(self.catalog, withdrawn_lines=lines)
            book = data(preview.render(self.template, packet))
            return {c["id"]: c for c in entry(book, "soul")["claims"]}

        full = index()
        self.assertEqual(full["soul.searched"]["role"], "locator")
        self.assertEqual(full["soul.repair"]["role"], "fact")
        self.assertNotIn("东方长凡", full["soul.repair"]["statement"])
        self.assertIn("有一次", full["soul.repair"]["statement"])
        self.assertEqual(full["soul.repair"]["parents"], ["soul.searched"])
        self.assertEqual(set(full["soul.repair"]["refs"]), {"4.159.13", "4.159.16", "4.159.35"})
        for i in (13, 16, 35):
            without = index(f"4.159.{i}")
            self.assertNotIn("soul.repair", without)
            self.assertIn("soul.rest", without)
            self.assertIn("soul.break", without)
        self.assertIn("soul.repair", index("4.159.25"))
        rested = index("4.159.58")
        self.assertIn("soul.repair", rested)
        self.assertNotIn("soul.rest", rested)

    def test_counterexample_and_source_scopes(self):
        def items(*lines):
            packet = build.select(self.catalog, withdrawn_lines=lines)
            adapted = data(preview.render(self.template, packet))
            return {c["id"]: c for e in adapted["entries"] for c in e["claims"]}

        rows = items()
        for cid, term in [("bid.exception", "报出"), ("bid.signed", "折好"), ("notice.report", "昼夜"),
                          ("notice.heard", "前一夜"), ("notice.posted", "两人"), ("luck.scout", "侦察"),
                          ("luck.resist", "趋势"), ("price.five", "成交价")]:
            with self.subTest(claim=cid):
                self.assertEqual(rows[cid]["role"], "fact")
                self.assertIn(term, rows[cid]["statement"])
        missing = items("1.111.46", "1.20.42", "3.199.80", "1.23.30")
        for cid in ("bid.exception", "notice.report", "luck.scout"):
            self.assertNotIn(cid, missing)
        for cid in ("bid.secret", "notice.heard", "luck.resist"):
            self.assertIn(cid, missing)
        self.assertIn("心算", missing["price.five"]["statement"])
        self.assertIn("比价", items("1.23.30", "1.23.47")["price.five"]["statement"])

    def test_templates(self):
        for commit, template in self.templates.items():
            original = data(template)
            with self.assertRaisesRegex(ValueError, "模板"):
                preview.render(template + " ", self.packet)
            for names in (preview.TARGETS, preview.EXTENDED, preview.ALL_NOTES, preview.WITH_TREASURE):
                with self.subTest(commit=commit, count=len(names)):
                    packet = dict(self.packet, entries=[e for e in self.packet["entries"] if e["id"] in names])
                    saved = deepcopy(packet)
                    page = preview.render(template, packet)
                    self.assertEqual(saved, packet)
                    if commit == build.READER_V3:
                        self.assertEqual(page.split("</script>", 1)[1], template.split("</script>", 1)[1])
                    result = data(page)
                    self.assertEqual(len(result["entries"]), len(original["entries"]))
                    for old in original["entries"]:
                        if old["id"] not in names:
                            self.assertEqual(entry(result, old["id"]), old)
                    self.assertEqual(set(result["sources"]), {k for e in result["entries"]
                                     for c in e["claims"] for k in c["refs"]})

    def test_projection(self):
        result = data(preview.render(self.template, self.packet))
        for incoming in self.packet["entries"]:
            e = entry(result, incoming["id"])
            rows = e["claims"]
            self.assertEqual([r["noteId"] for r in rows], [r["id"] for r in incoming["claims"]])
            self.assertCountEqual(e["lead"] + e["details"], [r["id"] for r in rows if r["role"] == "fact"])
            self.assertNotIn("spotlight", e)
            self.assertNotIn("chapterLinks", e)
            for row, source in zip(rows, incoming["claims"]):
                self.assertNotIn("note", row)
                self.assertEqual(row["notePath"], source["note"])
                for key in ("refs", "review", "review_route", "verdict"):
                    self.assertEqual(row[key], source[key])
                if row["role"] == "locator":
                    self.assertIsNone(row["statement"])
                    self.assertNotIn("limit", row)
                elif row["role"] == "issue":
                    self.assertNotEqual(row["verdict"], "支持")
                    self.assertEqual(row["statement"], source["statement"])
                else:
                    self.assertEqual(row["role"], "fact")
                    self.assertEqual(row["verdict"], "支持")
                    self.assertNotIn("方源", row["statement"])
        treasure = entry(result, "treasure")
        self.assertEqual(treasure["lead"], ["treasure.kind"])
        self.assertEqual(treasure["details"], ["treasure." + k for k in
                         ("leave", "block", "got", "slope", "platform", "chamber", "jade")])
        self.assertEqual(entry(result, "soul")["category"], "08")
        changed = deepcopy(self.packet)
        next(r for r in entry(changed, "treasure")["claims"] if r["id"] == "treasure.got")["statement"] += "？"
        with self.assertRaisesRegex(ValueError, "treasure.got"):
            preview.render(self.template, changed)

    def test_legacy_withdrawal(self):
        packet = build.select(self.catalog, withdrawn=["treasure.powder"], withdrawn_lines=["1.79.1-47"])
        for commit in (build.READER, build.READER_V2):
            treasure = entry(data(preview.render(self.templates[commit], packet)), "treasure")
            self.assertNotIn("石粉", json.dumps(treasure, ensure_ascii=False))
            self.assertEqual(treasure["name"], "花酒行者的力量传承")
            if commit == build.READER_V2:
                self.assertNotIn("1-79", [at for at, _ in treasure["chapterLinks"]])

    @unittest.skipUnless(shutil.which("node"), "需要 Node.js 运行试读页原有引擎")
    def test_reader(self):
        def sample(**kwargs):
            return data(preview.render(self.template, build.select(self.catalog, **kwargs)))

        cases = [sample(), sample(withdrawn=["treasure.powder", "treasure.infer", "price.trade",
                                             "boar.ration", "soul.mortal", "notice.posted"]),
                 sample(withdrawn_lines=["1.63.92", "1.79.23", "1.79.31", "1.23.36", "1.23.47"]),
                 sample(withdrawn=["treasure." + k for k in preview.ATTRIBUTES["treasure"]])]
        # 只运行固定模板的 Reader，考据作为 JSON 从标准输入读取。
        engine = self.template.split("const Reader = ", 1)[1].split("</script>", 1)[0]
        subprocess.run(["node", "-e", "const Reader = " + engine + """
const assert = require('node:assert/strict');
const [all, dropped, lines, locators] = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const ids = rows => rows.map(c => c.id);
const get = (d, at, id='treasure') => Reader.list(d,at).find(e => e.id===id);
const has = (d, at, q, id='treasure') => ids(Reader.find(Reader.list(d,at),q)).includes(id);
assert(!get(all,'1-59'));
for(const at of ['3-5','4-51']){
  for(const term of ['储存','储藏','气囊蛊'])assert(!has(all,at,term,'soul'),term);
}
assert(!has(all,'4-158','被搜魂者','soul'));
assert(has(all,'4-159','被搜魂者','soul'));
assert(has(all,'4-159','浮躁','soul'));
for(const [at,word,id] of [['1-20','昼夜','notice'],['1-21','确认','notice'],['1-64','猪肉','boar'],
 ['1-23','储存','price'],['3-5','采集','soul'],['4-52','储存','soul'],['1-111','披露','bid'],
 ['3-199','侦察','luck'],['6-12','趋势','luck']])assert(has(all,at,word,id),word);
for(const term of ['四十五步','四十九步','第五十步']){
  assert(!has(all,'1-78',term));assert(has(all,'1-79',term));
}
assert(!has(lines,'1-79','第五十步'));
for(const [at,word] of [[60,'花酒遗藏'],[60,'石粉'],[61,'巨石'],[63,'白豕蛊'],
                       [64,'首关'],[71,'估重'],[79,'平台'],[79,'玉皮蛊'],[79,'45步']]){
  assert(!has(all,'1-'+(at-1),word),word);
  assert(has(all,'1-'+at,word),word);
}
const treasure=get(all,'1-79');
assert(!has(all,'all','纹丝不动'));
assert(!has(dropped,'all','石粉'));
assert(!has(dropped,'all','首关'));
assert(!has(dropped,'all','口粮','boar'));
assert(!has(dropped,'all','放榜','notice'));
assert(!has(all,'1-20','贴榜','notice'));
assert(has(all,'1-21','贴榜','notice'));
assert(!has(dropped,'1-21','贴榜','notice'));
assert(!get(locators,'all'));
assert(!has(lines,'1-79','平台'));
assert(!has(lines,'1-79','白豕蛊'));
assert(!has(lines,'1-79','玉皮蛊'));
assert(!get(lines,'1-79','price').simulation);
assert(get(all,'4-348','soul').pending.some(c => c.classification==='凡蛊'));
assert(!get(all,'4-347','soul').pending.some(c => c.classification));
assert(!get(dropped,'all','soul').pending.some(c => c.classification));
const plain=Reader.machine(all,treasure,'1-79');
assert.equal(plain.answer,null);
assert.deepEqual(plain.verified_claims,[]);
assert(!plain.editor_preview);
const draft=Reader.machine(all,treasure,'1-79',{draft:true}).editor_preview;
assert(!draft.issues && !draft.source_locators);
assert(draft.pending.every(c => c.role==='fact'));
const expanded=Reader.machine(all,treasure,'1-79',{draft:true,issues:true,evidence:true}).editor_preview;
assert(ids(expanded.issues).includes('treasure.threshold'));
assert(ids(expanded.source_locators).includes('treasure.infer'));
assert(expanded.source_locators.every(c => !c.statement));
const price=get(dropped,'1-23','price');
assert(!price.simulation);
const calc=Reader.machine(dropped,price,'1-23',{draft:true}).editor_preview;
assert(ids(calc.pending).includes('price.five'));
assert(ids(calc.source_locators).includes('price.mental'));
for(const e of Reader.list(all,'1-71')){
  const m=Reader.machine(all,e,'1-71',{draft:true,evidence:true,issues:true});
  assert(Object.values(m.editor_preview.sources).every(s=>s.volume===1&&s.file<=71));
}
"""], input=json.dumps(cases, ensure_ascii=False), text=True, check=True)


if __name__ == "__main__":
    unittest.main()
