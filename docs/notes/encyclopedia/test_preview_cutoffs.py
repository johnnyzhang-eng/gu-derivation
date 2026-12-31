"""校对完整属性版的逐章视图、机器读取结果与按章生成的候选。"""

import json
import subprocess
import unittest

import build
import preview


class CutoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = build.materials(build.NOTES.read_text(encoding="utf-8"), all_notes=True)
        cls.template = build.git_file(build.READER_V3, "docs/notes/encyclopedia-preview/gu-reader.html").decode()

    def compare(self, **withdrawals):
        page = preview.render(self.template, build.select(self.catalog, **withdrawals))
        engine = page.split("const Reader = ", 1)[1].split("</script>", 1)[0]
        data = json.loads(page.split(preview.DATA_OPEN)[1].split("</script>", 1)[0])
        chapters, _, sources, _, _ = self.catalog

        # 截止位置只有跨过引文时才会改变可用路径。包括全书视图未选用的备选引文。
        boundaries = {(s["volume"], s["file"]) for s in sources.values()} | {min(chapters)}
        snapshots = {}
        for at in sorted(boundaries):
            packet = build.select(self.catalog, through=at, **withdrawals)
            snapshots["%d-%d" % at] = {
                e["id"]: {c["id"]: c["refs"] for c in e["claims"]} for e in packet["entries"]
            }
        request = dict(data=data, chapters=sorted(chapters), snapshots=snapshots)
        subprocess.run(["node", "-e", "const Reader = " + engine + CHECK],
                       input=json.dumps(request, ensure_ascii=False), text=True, check=True)

    def test_every_cutoff(self):
        self.compare()

    def test_after_withdrawal(self):
        self.compare(withdrawn=["price.trade", "price.mental", "notice.posted", "soul.searched"],
                     withdrawn_lines=["1.64.27", "4.52.58", "1.113.51"])


CHECK = r"""
const assert = require("node:assert/strict");
const {data, chapters, snapshots} = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
// 保留独立输入，避免读取器在原对象上添字段时把预期结果一起改了。
const initial = JSON.parse(JSON.stringify(data));
const entries = new Map(initial.entries.map(e => [e.id, e]));
const claims = new Map();
const fields = new Set(("aliases amounts classification condition correction fallbackFor grade id kind life limit note " +
  "noteId notePath parents rank refs relation review review_reason review_route revision role source statement verdict").split(" "));
for (const e of entries.values()) {
  for (const c of e.claims) {
    for (const key of Object.keys(c)) assert.ok(fields.has(key), e.id + ' ' + key);
    assert.ok(!claims.has(c.id), c.id);
    claims.set(c.id, c);
  }
  // 模拟示例只借父判断追溯出处。
  if (e.simulation) assert.deepEqual(Object.keys(e.simulation).sort(),
    ['assumption', 'estimate', 'grade', 'parents', 'question', 'review', 'unknown'], e.id);
}
function check(data, at, visible) {
  const [vol, file] = at.split("-").map(Number);

  for (const e of visible) {
    const ctx = `at=${at} id=${e.id}`;
    const base = Reader.machine(data, e, at);
    assert.deepEqual(base, {entry:e.name, as_of:at, answer:null, verified_claims:[]}, ctx);

    const draft = Reader.machine(data, e, at, {draft: true});
    const {editor_preview: dPrev, ...header} = draft;
    assert.deepEqual(header, base, ctx);
    assert.ok(dPrev, `${ctx}: 缺少试读内容`);
    assert.ok(!("issues" in dPrev), `${ctx}: 未开启疑点却包含疑点`);
    const pendIds = new Set((e.pending || []).map(j => j.id));
    const locIds = new Set((e.locators || []).map(j => j.id));
    const allowedLoc = new Set((e.pending || []).flatMap(j => j.parents || []).filter(p => locIds.has(p)));
    const dLocIds = new Set((dPrev.source_locators || []).map(j => j.id));
    assert.deepEqual(dLocIds, allowedLoc, `${ctx}: 未开索引时只应列出属性依赖的直接出处`);

    const full = Reader.machine(data, e, at, {draft: true, issues: true, evidence: true, simulation: true});
    const prev = full.editor_preview;
    assert.ok(prev, `${ctx}: 缺少完整试读内容`);

    const allParentIds = new Set([...pendIds, ...locIds]);
    for (const row of [...e.pending, ...e.locators, ...e.issues]) {
      for (const p of row.parents) assert.ok(allParentIds.has(p), ctx + ' 父项缺失 ' + p);
    }
    // 同一个词可由多条判断支持，只要当前还有一条成立，就能继续用它检索。
    const original = entries.get(e.id);
    const terms = original.aliases.filter(a => allParentIds.has(a.claim)).flatMap(a => a.terms);
    assert.deepEqual(new Set(e.aliases), new Set([e.category, ...terms]), ctx + ' 检索别名');
    const ready = id => !id || allParentIds.has(id);
    assert.equal(e.name, ready(original.nameNeeds) ? original.name : original.early, ctx + ' 名称');
    const question = ready(original.questionNeeds) ? original.question : '读到这里，书中交代了什么？';
    assert.equal(e.question, question, ctx + ' 题问');
    const sim = original.simulation;
    const simulated = sim && sim.parents.every(ready) ? {simulation_example:sim} : {};
    const {editor_preview, ...outer} = full;
    assert.deepEqual(outer, {...base, ...simulated}, ctx + ' 机器读取和模拟条件');
    for (const obj of [dPrev, prev]) {
      const fields = ['pending', 'sources'];
      if (obj === prev && e.issues.length) fields.push('issues');
      if (obj === prev ? locIds.size : allowedLoc.size) fields.push('source_locators');
      assert.deepEqual(Object.keys(obj).sort(), fields.sort(), ctx + ' 试读字段');
      const pending = e.pending.map(c => {
        const {fallbackFor, ...row} = claims.get(c.id);
        return row;
      });
      assert.deepEqual(obj.pending, pending, ctx + ' 待核判断');
      if (obj.issues) assert.deepEqual(obj.issues, e.issues.map(c => claims.get(c.id)), ctx + ' 疑点');
      const ids = obj === prev ? locIds : allowedLoc;
      const locators = e.locators.filter(c => ids.has(c.id)).map(c => {
        const {id, role, relation, refs, revision} = claims.get(c.id);
        return {id, role, relation, refs, revision};
      });
      assert.deepEqual(obj.source_locators || [], locators, ctx + ' 出处字段');
      const shown = [...obj.pending, ...(obj.issues || []), ...(obj.source_locators || [])];
      assert.deepEqual(new Set(Object.keys(obj.sources)), new Set(shown.flatMap(c => c.refs)), ctx);
      for (const [id, meta] of Object.entries(obj.sources)) {
        assert.deepEqual(meta, initial.sources[id], ctx + ' ' + id);
        assert.ok(meta.volume < vol || (meta.volume === vol && meta.file <= file), ctx + ' 越章 ' + id);
      }
    }
    const searchable = [e.name, ...e.aliases, ...e.pending.flatMap(c => [c.id, c.relation, c.statement])];
    assert.deepEqual(new Set(e.search), new Set(searchable), ctx + ' 检索范围');
    const rows = [...e.pending, ...e.issues, ...e.locators];
    assert.equal(new Set(rows.map(c => c.id)).size, rows.length, ctx + ' 页面编号重复');
    for (const k of Object.keys(prev.sources)) {
      const meta = prev.sources[k];
      assert.ok(Number.isInteger(meta.volume) && meta.volume >= 1 && meta.volume <= Reader.limits.length, `${ctx}: 卷号越界`);
      const limit = Reader.limits[meta.volume - 1];
      assert.ok(Number.isInteger(meta.file) && meta.file >= 1 && meta.file <= limit, `${ctx}: 文件号超出该卷文件数`);
    }
  }
}

// 属性版不单列只有人物经历或疑点的词条。比较时仍按原考据编号追溯。
const topics = new Set(Object.values(snapshots).flatMap(s => Object.keys(s)));
const files = Reader.limits.flatMap((count, i) => Array.from({length:count}, (_, j) => [i + 1, j + 1]));
assert.deepEqual(chapters, files, '底本和阅读器的卷、文件号不一致');
let expected;
for (const [v, f] of chapters) {
  const at = v + '-' + f;
  if (snapshots[at]) {
    expected = new Map();
    for (const id of topics) {
      const refs = snapshots[at][id] || {};
      const rows = entries.get(id).claims.filter(c => Object.hasOwn(refs, c.noteId));
      assert.equal(rows.length, Object.keys(refs).length, at + ' ' + id);
      for (const c of rows) assert.deepEqual(c.refs, refs[c.noteId], at + ' ' + c.noteId);
      if (rows.some(c => c.role === 'fact')) expected.set(id, rows.map(c => c.id).sort());
    }
  }
  assert.equal(Reader.cutoff(at), v * 10000 + f, at);
  const visible = Reader.list(data, at);
  check(data, at, visible);
  const actual = new Map(visible.map(e => [e.id, e]));
  assert.equal(actual.size, visible.length, at);
  for (const id of topics) {
    const e = actual.get(id);
    const ids = e && [...e.pending, ...e.locators, ...e.issues].map(c => c.id).sort();
    assert.deepEqual(ids, expected.get(id), at + ' ' + id);
  }
}
"""


if __name__ == "__main__":
    unittest.main()
