"""从仓库根目录运行 python3 docs/notes/encyclopedia/test_preview_cultivation.py。"""

from copy import deepcopy
import json
import shutil
import subprocess
import unittest

import build
import preview


def data(page):
    return json.loads(page.split(preview.DATA_OPEN)[1].split("</script>")[0])


def entries(packet):
    return {e["id"]: e for e in packet["entries"]}


class CultivationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = build.materials(build.NOTES.read_text(encoding="utf-8"), all_notes=True)
        cls.packet = build.select(cls.catalog)
        cls.packet["entries"] = [e for e in cls.packet["entries"] if e["id"] in preview.WITH_CULTIVATION]
        cls.templates = {
            commit: build.git_file(commit, "docs/notes/encyclopedia-preview/gu-reader.html").decode()
            for commit in (build.READER, build.READER_V2, build.READER_V3)
        }

    def test_append_only_to_nine(self):
        old = dict(self.packet, entries=[e for e in self.packet["entries"] if e["id"] != "cultivation"])
        saved = deepcopy(self.packet)
        for commit, template in self.templates.items():
            with self.subTest(commit=commit):
                original = entries(data(template))
                self.assertNotIn("cultivation", original)
                eight = data(preview.render(template, old))
                self.assertEqual(list(entries(eight)), list(original))
                page = preview.render(template, self.packet)
                self.assertIn("九题考据", page)
                self.assertNotIn("16 个", page.split(preview.DATA_OPEN)[0])
                self.assertIn("17 个试读词条" if commit == build.READER else "17 个词条", page)
                self.assertIn("限章或撤回证据后，目录只列仍有依据的词条。", page)
                result = data(page)
                self.assertEqual(result["entries"][:-1], eight["entries"])
                self.assertEqual(entries(result)["wine"], original["wine"])
                item = result["entries"][-1]
                self.assertEqual((item["id"], item["name"], item["category"], item["related"]),
                                 ("cultivation", "真元与修为", "07", ["08"]))
                self.assertEqual(result["sources"].keys(), {k for e in result["entries"]
                                 for c in e["claims"] for k in c["refs"]})
                if commit == build.READER:
                    self.assertEqual(item["claims"], entries(self.packet)["cultivation"]["claims"])
                    self.assertIn("make('p','纠正　'+c.correction)", page)
                elif commit == build.READER_V2:
                    self.assertEqual([at for at, label in item["chapterLinks"]],
                                     [f"1-{n}" for n in (29, 33, 34, 35, 43, 47, 50, 52, 66, 68, 70)])
                else:
                    self.assertEqual(item["lead"], ["cultivation.quality"])
                    self.assertEqual(item["details"], ["cultivation.steps", "cultivation.wall"])
        self.assertEqual(self.packet, saved)

    @unittest.skipUnless(shutil.which("node"), "需要 Node.js 运行试读页原有引擎")
    def test_reader(self):
        lines = ["1.29.29", "1.35.17", "1.43.10-14", "1.70.71"]
        packets = [build.select(self.catalog, withdrawn_lines=lines[:i]) for i in range(len(lines)+1)]
        facts = ["cultivation." + k for k in ("quality", "steps", "wall")]
        packets.append(build.select(self.catalog, withdrawn=facts))
        packets.extend(build.select(self.catalog, withdrawn_lines=[line]) for line in ("1.52.27", "1.52.29"))
        for commit in (build.READER_V2, build.READER_V3):
            with self.subTest(commit=commit):
                template = self.templates[commit]
                cases = [data(preview.render(template, p)) for p in packets]
                # 只执行固定模板的 Reader，正文和定位数据均从标准输入读取。
                engine = template.split("const Reader = ", 1)[1].split("</script>", 1)[0]
                subprocess.run(["node", "-e", "const Reader = " + engine + """
const assert = require('node:assert/strict');
const [attributes, cases] = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const [all, second, third, last, gone, events, noWall, noConfirmation] = cases;
const match = e => e.id==='cultivation';
const get = (d,n) => Reader.list(d,'1-'+n).find(match);
const has = (d,n,q) => Reader.find(Reader.list(d,'1-'+n),q).some(match);
const ids = rows => rows.map(c=>c.id);
assert(!get(all,28));
assert(has(noWall,52,'家老确认修为'));
assert(!has(noWall,52,'家老验窍'));
assert(!has(noConfirmation,52,'家老确认修为'));
assert(!has(noConfirmation,52,'家老验窍'));
for(const [n,term] of [[29,'小境界'],[35,'断骨'],[43,'全海精炼'],[50,'水膜厚度'],
                       [50,'窍壁变化'],[50,'晋阶自述'],[52,'家老确认修为'],[52,'家老验窍'],
                       [66,'月刃威力'],[68,'高阶真元']]){
  assert(!has(all,n-1,term),term);
  assert(has(all,n,term),term);
}
// 第 68 章写了催动月刃的真元，第 70 章才把真元与此时本人修为并列。
for(const n of [67,68,69,70]){
  const draft=Reader.machine(all,get(all,n),'1-'+n,{draft:true,evidence:true}).editor_preview;
  const records=ids(attributes?draft.source_locators:draft.pending);
  assert.equal(records.includes('cultivation.use'),n>=68);
  assert.equal(records.includes('cultivation.higher'),n>=70);
}
for(const [d,n] of [[all,29],[second,35],[third,43],[last,70]]){
  for(const term of ['修为判断','真元品质']){
    assert(!has(d,n-1,term));
    assert(has(d,n,term));
  }
  const row = get(d,n).lead.find(c=>c.id==='cultivation.quality');
  assert(row.refs.some(ref=>ref.startsWith('1.'+n+'.')));
  for(const end of [29,34,35,42,43,49,50,51,52,69,70]){
    const e=get(d,end);
    assert(e.lead.length);
    const draft=Reader.machine(d,e,'1-'+end,{draft:true,issues:true,evidence:true}).editor_preview;
    assert(Object.values(draft.sources).every(s=>s.volume===1&&s.file<=end));
    assert.equal(ids(draft.pending).includes('cultivation.quality'),end>=n);
  }
}
assert(!has(gone,70,'修为判断'));
assert(!has(gone,70,'真元品质'));
const e=get(all,70);
assert.equal(e.category,'修炼体系');
const plain=Reader.machine(all,e,'1-70');
assert.equal(plain.answer,null);
assert.deepEqual(plain.verified_claims,[]);
assert(!plain.editor_preview);
assert(!Reader.machine(all,e,'1-70',{draft:true}).editor_preview.issues);
for(const [n,id,verdict] of [[35,'misread','排除'],[43,'capacity','冲突'],[50,'fixed','未证'],[52,'timing','冲突']]){
  const issue=c=>c.id==='cultivation.'+id;
  assert(!get(all,n-1).issues.some(issue));
  const expanded=Reader.machine(all,get(all,n),'1-'+n,{draft:true,issues:true}).editor_preview;
  assert.equal(expanded.issues.find(issue).verdict,verdict);
  if(verdict==='排除')assert(expanded.issues.find(issue).correction);
}
if(attributes){
  const expanded=Reader.machine(all,e,'1-70',{draft:true,evidence:true}).editor_preview;
  assert.deepEqual(ids(expanded.pending).sort(),['cultivation.quality','cultivation.steps','cultivation.wall']);
  assert(ids(expanded.source_locators).includes('cultivation.confirm'));
  assert(expanded.source_locators.every(c=>!c.statement));
  assert(!get(events,70));
  assert(!has(events,70,'家老确认'));
  assert.equal(Reader.machine(events,get(events,70),'1-70',{draft:true}),null);
}else{
  assert(ids(e.pending).includes('cultivation.confirm'));
  assert(get(events,70).lead.length);
}
"""], input=json.dumps([commit == build.READER_V3, cases], ensure_ascii=False), text=True, check=True)


if __name__ == "__main__":
    unittest.main()
