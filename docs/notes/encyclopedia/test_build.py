"""在仓库根目录运行 python3 docs/notes/encyclopedia/test_build.py。"""

from functools import lru_cache
import json
import subprocess
import unittest
from unittest.mock import patch

import build
import preview


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notes = build.NOTES.read_text(encoding="utf-8")
        # 固定提交的文件只读一次，仍用真实底本解析每组输入。
        for name in ("git_file", "index"):
            cache = patch.object(build, name, lru_cache(None)(getattr(build, name)))
            cache.start()
            cls.addClassCleanup(cache.stop)
        cls.full = build.build(cls.notes)

    def claims(self, through=None, *withdrawn, lines=()):
        data = self.full if not (through or withdrawn or lines) else build.build(
            self.notes, through=through, withdrawn=withdrawn, withdrawn_lines=lines)
        self.assertIsNone(data["answer"])
        self.assertEqual(data["verified_claims"], [])
        used, rows = set(), {}
        for entry in data["entries"]:
            supported = set()
            for row in entry["claims"]:
                self.assertEqual(row["review"], "pending")
                self.assertNotIn(row["id"], withdrawn)
                self.assertTrue(set(row["parents"]) <= supported)
                for parent in row["parents"]:
                    self.assertTrue(set(rows[parent]["refs"]) <= set(row["refs"]))
                if row["verdict"] == "支持":
                    supported.add(row["id"])
                rows[row["id"]] = row
                used.update(row["refs"])
            self.assertTrue(set(entry["lead"]) <= supported)
        self.assertEqual(used, set(data["sources"]))
        if through:
            for ref in data["sources"].values():
                self.assertLessEqual((ref["volume"], ref["file"]), through)
        return rows

    def test_default(self):
        rows = self.claims()
        self.assertEqual({cid.split(".")[0] for cid in rows}, {"notice", "boar", "price"})
        self.assertEqual(rows["notice.unknown"]["review_route"], "human")

    def test_notice(self):
        self.assertNotIn("notice.heard", self.claims((1, 20)))
        rows = self.claims((1, 21))
        self.assertEqual(rows["notice.unknown"]["verdict"], "未证")
        self.assertEqual(rows["notice.belief"]["parents"], ["notice.heard"])
        rows = self.claims((1, 21), "notice.heard")
        self.assertNotIn("notice.belief", rows)
        self.assertCountEqual(rows["notice.before"]["parents"], ["notice.doubt", "notice.posted"])
        self.assertNotIn("notice.before", self.claims((1, 21), "notice.posted"))

    def test_boar(self):
        rows = self.claims((1, 71))
        self.assertIn("boar.test", rows)
        self.assertNotIn("boar.confirmed", rows)
        self.assertIn("boar.confirmed", self.claims((1, 79)))
        rows = self.claims((1, 100), "boar.lasting")
        self.assertIn("boar.retained", rows)
        self.assertNotIn("boar.remove", rows)
        self.assertIn("boar.remove", self.claims((2, 98)))

    def test_price(self):
        rows = self.claims((1, 23), "price.trade")
        self.assertCountEqual(rows["price.five"]["parents"], ["price.mental", "price.meal"])
        self.assertNotIn("price.mix", rows)
        rows = self.claims((1, 23), "price.meal")
        self.assertNotIn("price.five", rows)
        self.assertEqual(rows["price.days"]["parents"], ["price.mental"])
        both = ("price.trade", "price.mental")
        rows = self.claims((1, 23), *both)
        self.assertIn("price.keep", rows)
        self.assertTrue({"price.five", "price.days"}.isdisjoint(rows))
        rows = self.claims((1, 39), *both)
        self.assertIn("price.quote", rows["price.five"]["parents"])
        self.assertNotIn("price.cart", rows)

    def test_shared_lines(self):
        self.assertIn("price.pack", self.claims((1, 23), "price.keep"))
        rows = self.claims((1, 127), lines=["1.23.67"])
        self.assertTrue({"price.keep", "price.pack", "price.wilt"}.isdisjoint(rows))
        self.assertIn("price.wilt", self.claims((1, 128), lines=["1.23.67"]))
        self.assertIn("price.storage", self.claims((1, 156), lines=["1.23.67", "1.128.37"]))
        rows = self.claims((1, 23), lines=["1.21.15"])
        self.assertTrue({"notice.heard", "notice.unknown", "notice.belief"}.isdisjoint(rows))
        self.assertTrue({"notice.before", "notice.receipt"} <= rows.keys())
        self.assertIn("boar.test", self.claims((1, 71), lines=["1.71.26"]))
        self.assertNotIn("boar.test", self.claims((1, 71), lines=["1.71.27"]))

    def test_repricing(self):
        lost = ["1.23.29-31", "1.23.47"]
        rows = self.claims((1, 39), lines=lost + ["1.39.57"])
        self.assertEqual(set(rows["price.five"]["refs"]), {"1.23.36", "1.39.58"})
        self.assertTrue({"price.mix", "price.ten", "price.threshold"}.isdisjoint(rows))
        rows = self.claims((1, 39), lines=lost + ["1.39.58"])
        self.assertTrue({"price.ask", "price.mix", "price.ten"} <= rows.keys())
        self.assertTrue({"price.five", "price.days", "price.threshold"}.isdisjoint(rows))
        rows = self.claims((1, 39), "price.trade", lines=["1.39.58"])
        self.assertEqual(rows["price.threshold"]["parents"], ["price.mix", "price.ask", "price.mental"])
        rows = self.claims((1, 39), lines=["1.39.53-58"])
        self.assertTrue({"price.mix", "price.quote", "price.ask", "price.threshold"}.isdisjoint(rows))
        self.assertIn("price.five", rows)

    def test_invalid_ranges(self):
        for spec in ["1.23", "1.23.0", "1.23.32-29", "1.23.36-999", "1.23.2", "9.2.3"]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                build.build(self.notes, withdrawn_lines=[spec])

    def test_draft_edit(self):
        template = build.git_file(build.READER, "docs/notes/encyclopedia-preview/gu-reader.html").decode()
        def notice(notes, withdrawn):
            page = preview.render(template, build.build(notes, withdrawn=withdrawn))
            data = json.loads(page.split(preview.DATA_OPEN)[1].split("</script>")[0])
            return next(e for e in data["entries"] if e["id"] == "notice")
        updated = "\n".join(line for line in self.notes.splitlines()
                            if "`notice.posted`" not in line)
        edited = notice(updated, [])
        self.assertEqual(edited["name"], "头名奖励")
        self.assertNotIn("放榜", edited["keywords"])
        self.assertEqual(edited["keywords"], notice(self.notes, ["notice.posted"])["keywords"])

    def test_bad_notes(self):
        for old, new in (("第23章.txt#L29-L31)", "第23章.txt#L29-L32)"),
                         ("`notice.doubt`、`notice.posted`", "`notice.missing`、`notice.posted`"),
                         ("<br>`notice.identity`", "<br>`notice.night`")):
            with self.subTest(old=old):
                self.assertEqual(self.notes.count(old), 1)
                line = self.notes[:self.notes.index(old)].count("\n") + 1
                with self.assertRaisesRegex(ValueError, f"第 {line} 行"):
                    build.build(self.notes.replace(old, new))

    def test_preview(self):
        if subprocess.run(["git", "cat-file", "-e", build.READER], cwd=build.ROOT).returncode:
            self.skipTest("本地没有试读页提交")
        template = build.git_file(build.READER, "docs/notes/encyclopedia-preview/gu-reader.html").decode()
        page = preview.render(template, self.full)
        payload = json.loads(page.split(preview.DATA_OPEN)[1].split("</script>")[0])
        entries = {e["id"]: e for e in payload["entries"]}
        for entry in self.full["entries"]:
            self.assertEqual(entries[entry["id"]]["claims"], entry["claims"])
        with self.assertRaises(ValueError):
            preview.render(template + " ", self.full)


if __name__ == "__main__":
    unittest.main()
