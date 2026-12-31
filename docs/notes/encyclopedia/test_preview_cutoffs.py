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
const entries = new Map(data.entries.map(e => [e.id, e]));
function check(data, at, visible) {
  const [vol, file] = at.split("-").map(Number);

  for (const e of visible) {
    const ctx = `at=${at} id=${e.id}`;
    const base = Reader.machine(data, e, at);
    assert.equal(base.answer, null, `${ctx}: 默认答案应为空`);
    assert.deepEqual(base.verified_claims, [], `${ctx}: 默认已核项应为空`);
    assert.ok(!("editor_preview" in base), `${ctx}: 默认输出含试读内容`);

    const dPrev = Reader.machine(data, e, at, {draft: true}).editor_preview;
    assert.ok(dPrev, `${ctx}: 缺少试读内容`);
    assert.ok(!("issues" in dPrev), `${ctx}: 未开启疑点却包含疑点`);
    const pendIds = new Set((e.pending || []).map(j => j.id));
    const locIds = new Set((e.locators || []).map(j => j.id));
    const allowedLoc = new Set((e.pending || []).flatMap(j => j.parents || []).filter(p => locIds.has(p)));;
    const dLocIds = new Set((dPrev.source_locators || []).map(j => j.id));
    assert.deepEqual(dLocIds, allowedLoc, `${ctx}: 未开索引时只应列出属性依赖的直接出处`);

    const full = Reader.machine(data, e, at, {draft: true, issues: true, evidence: true});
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
    if (original.nameNeeds && !allParentIds.has(original.nameNeeds)) {
      assert.equal(e.name, original.early, ctx + ' 名称');
    }
    if (original.questionNeeds && !allParentIds.has(original.questionNeeds)) {
      assert.notEqual(e.question, original.question, ctx + ' 题问');
    }
    const searchable = [e.name, ...e.aliases, ...e.pending.flatMap(c => [c.id, c.relation, c.statement])];
    assert.deepEqual(new Set(e.search), new Set(searchable), ctx + ' 检索范围');
    const usedKeys = new Set();
    const checkGroup = (name, srcArr, previewArr) => {
      const srcIds = new Set((srcArr || []).map(j => j.id));
      const prevIds = (previewArr || []).map(j => j.id);
      assert.equal(new Set(prevIds).size, prevIds.length, `${ctx}: ${name}编号重复`);
      assert.deepEqual(new Set(prevIds), srcIds, `${ctx}: ${name}编号不匹配`);
      assert.equal(srcArr.length, srcIds.size, ctx + ' 页面编号重复');
      const refs = new Map(srcArr.map(c => [c.id, c.refs]));
      for (const j of (previewArr || [])) {
        assert.deepEqual(j.refs, refs.get(j.id), ctx + ' ' + j.id);
        for (const r of j.refs) usedKeys.add(r);
      }
    };
    checkGroup("pending", e.pending, prev.pending);
    checkGroup("issues", e.issues, prev.issues);
    checkGroup("locators", e.locators, prev.source_locators);

    assert.deepEqual(new Set(Object.keys(prev.sources)), usedKeys, `${ctx}: 引文表与实际引用不符`);
    for (const k of Object.keys(prev.sources)) {
      const meta = prev.sources[k];
      assert.ok(Number.isInteger(meta.volume) && meta.volume >= 1 && meta.volume <= Reader.limits.length, `${ctx}: 卷号越界`);
      const limit = Reader.limits[meta.volume - 1];
      assert.ok(Number.isInteger(meta.file) && meta.file >= 1 && meta.file <= limit, `${ctx}: 文件号超出该卷文件数`);
      assert.ok(meta.volume < vol || (meta.volume === vol && meta.file <= file), `${ctx}: 原文位置${k}超出当前截止章at=${at}`);
    }
  }
}

// 属性版不单列只有人物经历或疑点的词条。比较时仍按原考据编号追溯。
const topics = Object.keys(snapshots[chapters[0].join('-')]);
assert.equal(Reader.limits.reduce((sum, count) => sum + count, 0), chapters.length);
let expected;
for (const [v, f] of chapters) {
  const at = v + '-' + f;
  if (snapshots[at]) {
    expected = new Map();
    for (const [id, refs] of Object.entries(snapshots[at])) {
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
