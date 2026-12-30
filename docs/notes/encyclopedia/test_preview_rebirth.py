"""从仓库根目录运行 python3 docs/notes/encyclopedia/test_preview_rebirth.py。"""

from copy import deepcopy
import json
import shutil
import subprocess
import unittest

import build
import preview
from test_preview_cultivation import data, entries


FACTS = ["rebirth." + key for key in ("memory", "formation", "grade", "tree", "anchor", "need", "power")]


class RebirthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = build.materials(build.NOTES.read_text(encoding="utf-8"), all_notes=True)
        cls.packet = build.select(cls.catalog)
        cls.packet["entries"] = [e for e in cls.packet["entries"] if e["id"] in preview.WITH_REBIRTH]
        cls.templates = {
            commit: build.git_file(commit, "docs/notes/encyclopedia-preview/gu-reader.html").decode()
            for commit in (build.READER, build.READER_V2, build.READER_V3)
        }

    def test_append_only_to_ten(self):
        saved = deepcopy(self.packet)
        nine = dict(self.packet, entries=[e for e in self.packet["entries"] if e["id"] != "rebirth"])
        incomplete = dict(self.packet, entries=[e for e in self.packet["entries"] if e["id"] != "cultivation"])
        for commit, template in self.templates.items():
            with self.subTest(commit=commit):
                with self.assertRaisesRegex(ValueError, "完整考据"):
                    preview.render(template, incomplete)
                previous = data(preview.render(template, nine))
                page = preview.render(template, self.packet)
                header = page.split(preview.DATA_OPEN)[0]
                self.assertIn("十题考据", header)
                self.assertNotIn("16 个", header)
                self.assertIn("本批选入 18 个", header)
                self.assertIn("限章或撤回证据后，目录只列仍有依据的词条。", header)
                result = data(page)
                self.assertEqual(result["entries"][:-1], previous["entries"])
                self.assertEqual(entries(result)["wine"], entries(data(template))["wine"])
                self.assertEqual(set(result["sources"]), {k for e in result["entries"]
                                 for c in e["claims"] for k in c["refs"]})
                item = result["entries"][-1]
                self.assertEqual((item["id"], item["name"], item["category"], item["related"]),
                                 ("rebirth", "重生与记忆", "12", ["08", "10"]))
                if commit == build.READER:
                    self.assertEqual(item["claims"], entries(self.packet)["rebirth"]["claims"])
                    self.assertIn("make('p','纠正　'+c.correction)", page)
                    self.assertIn("verified_claims:[],answer:null", page)
                elif commit == build.READER_V2:
                    self.assertEqual(item["lead"], ["rebirth.memory"])
                    # 栏目版把词条的 .look 当作绘制形貌的信号。方源到场查看不属于形貌。
                    ids = [c["id"] for c in item["claims"]]
                    self.assertIn("rebirth.visit", ids)
                    self.assertNotIn("rebirth.look", ids)
                    dates = (321, 322, 323, 324, 327, 330, 331, 348, 349, 352, 353, 354, 357, 359, 360)
                    self.assertEqual([at for at, label in item["chapterLinks"]], [f"4-{n}" for n in dates])
                    labels = dict(item["chapterLinks"])
                    self.assertEqual([labels[k] for k in ("4-323", "4-352", "4-353")],
                                     ["记得与拿到", "开始接管", "曾经接管"])
                else:
                    self.assertEqual(item["lead"], FACTS[:1])
                    self.assertEqual(item["details"], FACTS[1:])
                    self.assertIn("仅余人物经历的出处时不单列", header)
        self.assertEqual(self.packet, saved)

    @unittest.skipUnless(shutil.which("node"), "需要 Node.js 运行试读页原有引擎")
    def test_attribute_navigation(self):
        template = self.templates[build.READER_V3]
        pages = [preview.render(template, build.select(self.catalog, withdrawn=FACTS[:n])) for n in (0, 3, 6)]
        # 直接执行副本中按章读按钮的日期计算，避免跳到只有定位的章节后选中其他词条。
        engine = pages[0].split("const Reader = ", 1)[1].split("</script>", 1)[0]
        dates = pages[0].split("const all=[...e.pending,", 1)[1].split("if(dates.length>1){", 1)[0]
        script = "const Reader = " + engine + "\nfunction links(data,e){const all=[...e.pending," + dates
        subprocess.run(["node", "-e", script + """
return dates}
const assert = require('node:assert/strict');
const pages = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
for(const [i, data] of pages.entries()){
  const e=Reader.list(data,'all').find(row=>row.id==='rebirth');
  assert(e.locators.some(c=>c.id==='rebirth.return'));
  const dates=links(data,e);
  assert.equal(dates[0],[40323,40324,40353][i]);
  assert.equal(dates.at(-1),40360);
  for(const date of dates)assert(Reader.list(data,'4-'+date%10000).some(row=>row.id===e.id));
}
"""], input=json.dumps([data(page) for page in pages], ensure_ascii=False), text=True, check=True)

    @unittest.skipUnless(shutil.which("node"), "需要 Node.js 运行试读页原有引擎")
    def test_reader(self):
        # 与每次单独截章导出的判断比对，包含前翻、撤去关键行、只剩经过和整题撤回。
        ends = (320, 321, 322, 323, 324, 326, 327, 330, 331, 348, 349, 352, 353, 354, 357, 359, 360, 323)
        all_ids = [c["id"] for c in entries(self.packet)["rebirth"]["claims"]]
        cases = []
        for options in ({}, dict(withdrawn_lines=["4.323.24"]), dict(withdrawn=["rebirth.memory"]),
                        dict(withdrawn=FACTS), dict(withdrawn=all_ids), dict(withdrawn_lines=["4.359.99"])):
            packet = build.select(self.catalog, **options)
            expected = []
            for n in ends:
                limited = build.select(self.catalog, through=(4, n), **options)
                rows = entries(limited)["rebirth"]["claims"]
                expected.append([n, [c["id"] for c in rows if c["verdict"] == "支持"],
                                 [c["id"] for c in rows if c["verdict"] != "支持"]])
            cases.append((packet, expected))
        for commit in (build.READER_V2, build.READER_V3):
            with self.subTest(commit=commit):
                template = self.templates[commit]
                pages = [(data(preview.render(template, p)), expected) for p, expected in cases]
                engine = template.split("const Reader = ", 1)[1].split("</script>", 1)[0]
                subprocess.run(["node", "-e", "const Reader = " + engine + """
const assert = require('node:assert/strict');
const [attributes, facts, cases] = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const match = e => e.id==='rebirth';
const ids = rows => rows.map(c=>c.id);
const [[all],[noHaul],[noMemory],[events],[gone],[later]]=cases;
const has = (data,n,term)=>Reader.find(Reader.list(data,'4-'+n),term).some(match);
for(const [n,term] of [[323,'记得地点'],[323,'18块'],[324,'采果条件'],[327,'大量采摘'],
                      [330,'渡劫后采果'],[331,'摘尽'],[352,'开始接管'],[353,'彻底接管'],
                      [354,'正式执掌'],[357,'太白云生代操'],[359,'台已瓦解']]){
  assert(!has(all,n-1,term),term);
  assert(has(all,n,term),term);
}
assert(!has(noHaul,323,'18块'));
assert(has(noHaul,323,'记得地点'));
assert(!has(noMemory,323,'记得地点'));
assert(has(noMemory,323,'18块'));
assert.equal(has(events,360,'摘尽'),!attributes);
assert(!has(gone,360,'重生与记忆'));
assert(!has(later,359,'台已瓦解'));
assert(has(later,360,'台已瓦解'));
for(const [data,expected] of cases){
  for(const [n,yes,issues] of expected){
    const chapter='4-'+n, items=Reader.list(data,chapter), e=items.find(match);
    const pending=attributes?yes.filter(k=>facts.includes(k)):yes;
    assert.equal(!!e,!!pending.length,chapter);
    assert.equal(Reader.find(items,'重生与记忆').some(match),!!e);
    const plain=Reader.machine(data,e,chapter);
    if(!e){assert.equal(plain,null);continue}
    assert.equal(plain.answer,null);
    assert.deepEqual(plain.verified_claims,[]);
    assert(!plain.editor_preview);
    assert.equal(e.category,'天地法则');
    assert(e.lead.length);
    if(yes.includes('rebirth.memory'))assert.equal(e.lead[0].id,'rebirth.memory');
    assert(!Reader.machine(data,e,chapter,{draft:true}).editor_preview.issues);
    const draft=Reader.machine(data,e,chapter,{draft:true,evidence:true,issues:true}).editor_preview;
    assert.deepEqual(ids(draft.pending),pending,chapter);
    assert.deepEqual(ids(draft.issues||[]),issues,chapter);
    assert(Object.values(draft.sources).every(s=>s.volume===4&&s.file<=n));
    const locators=draft.source_locators||[];
    assert.deepEqual(ids(locators),yes.filter(k=>!pending.includes(k)));
    assert(locators.every(c=>!c.statement));
  }
}
"""], input=json.dumps([commit == build.READER_V3, FACTS, pages], ensure_ascii=False), text=True, check=True)


if __name__ == "__main__":
    unittest.main()
