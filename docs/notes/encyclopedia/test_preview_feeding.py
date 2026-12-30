"""按章复查缺食、自封和唤醒。"""
import unittest

import build
import preview
from test_preview_cultivation import data, entries


class FeedingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = build.materials(build.NOTES.read_text(encoding="utf-8"), all_notes=True)

    def at(self, chapter, *lines, omit=()):
        packet = build.select(self.catalog, (1, chapter), omit, lines)
        return {r["id"].split(".")[1]: r for r in entries(packet)["feeding"]["claims"]}

    def test_usual_and_exception(self):
        self.assertEqual(self.at(39), {})
        rows = self.at(40)
        self.assertIn("自封", rows["rare"]["aliases"])
        self.assertEqual(rows["certain"]["verdict"], "排除")
        self.assertNotIn("awake", rows)
        self.assertNotIn("mimic", rows)
        self.assertNotIn("rare", self.at(62, "1.40.22"))
        after = self.at(63, "1.40.22")
        self.assertNotIn("condition", after)
        self.assertEqual(after["rare"]["refs"], ["1.63.78"])
        self.assertEqual(after["usual"]["refs"], ["1.40.17"])
        self.assertEqual(self.at(63, "1.40.22", "1.40.17")["usual"]["refs"], ["1.63.78"])
        later = self.at(91, "1.40.22", "1.40.17", "1.63.78")
        self.assertEqual(later["usual"]["refs"], ["1.91.29"])
        self.assertFalse({"certain", "rare"} & later.keys())
        self.assertNotIn("delay", later)
        self.assertNotIn("usual", self.at(91, "1.40.22", "1.40.17", "1.63.78", "1.91.29"))
        self.assertNotIn("flower", later)
        self.assertIn("mimic", later)
        self.assertNotIn("sleep", self.at(40, "1.40.19"))

    def test_six_stones(self):
        early = self.at(41)
        self.assertTrue({"stone", "falsealarm", "warning", "fifth"} <= early.keys())
        self.assertFalse({"awake", "species", "which", "empty"} & early.keys())
        seen = self.at(42)
        self.assertEqual(seen["order"]["parents"], ["feeding.refine", "feeding.awake"])
        self.assertEqual(seen["cause"]["verdict"], "未证")
        for line in ("1.42.44", "1.42.41", "1.42.42"):
            after = self.at(42, line)
            self.assertNotIn("order", after)
            self.assertIn("alive", after)
            self.assertEqual("refine" in after, line == "1.42.44")
            self.assertEqual("awake" in after, line != "1.42.44")
        self.assertNotIn("which", self.at(54, "1.41.72"))
        self.assertEqual(seen["which"]["source"], "叙述者")
        for chapter, key, lines, ref in [(55, "shop", ["1.41.72"], "1.55.52-54"),
                                         (56, "witness", ["1.41.72", "1.55.54"], "1.56.7")]:
            after = self.at(chapter, *lines)
            self.assertNotIn("which", after)
            self.assertEqual(after[key]["refs"], [ref])
            self.assertEqual(after[key]["kind"], "对话")
            self.assertEqual(after[key]["source"], "当事人对话")

    def test_witness_and_counterevidence(self):
        planned = self.at(43)
        self.assertIn("托辞", planned["reject"]["correction"])
        self.assertFalse({"cave", "said", "story", "witness", "proof"} & planned.keys())
        self.assertIn("cave", self.at(46))
        self.assertNotIn("cave", self.at(46, "1.46.14"))
        self.assertNotIn("shop", self.at(55, "1.55.52"))
        self.assertIn("witness", self.at(56, "1.55.53"))
        self.assertIn("said", self.at(55))
        self.assertNotIn("story", self.at(55))
        first = self.at(56, "1.43.30")
        self.assertEqual(first["empty"]["refs"], ["1.43.21-24"])
        self.assertIn("conflict", first)
        lost = self.at(56, "1.43.30", "1.43.24")
        self.assertFalse({"empty", "conflict", "reject"} & lost.keys())
        self.assertTrue({"witness", "proof", "story", "prior", "excuse"} <= lost.keys())
        self.assertNotIn("proof", self.at(56, "1.56.7"))
        self.assertIn("conflict", self.at(56, "1.56.7"))
        self.assertNotIn("conflict", self.at(56, omit=["feeding.story"]))
        self.assertNotIn("retell", self.at(68))
        self.assertIn("江鹤", self.at(69)["retell"]["aliases"])
        self.assertNotIn("retell", self.at(69, "1.69.43"))

    def test_preservation_and_devolution(self):
        self.assertIn("前世", self.at(61)["loss"]["life"])
        self.assertNotIn("different", self.at(63, "1.63.83"))
        self.assertNotIn("different", self.at(63, "1.40.19"))
        self.assertIn("mimic", self.at(63, "1.40.19"))
        self.assertNotIn("same", self.at(104))
        late = self.at(105)
        self.assertEqual(late["same"]["verdict"], "未证")
        self.assertIn("花酒行者", late["revert"]["life"])
        self.assertEqual(late["revert"]["review_route"], "human")
        self.assertNotIn("same", self.at(105, "1.40.21"))
        fewer = self.at(105, "1.105.25")
        self.assertTrue({"silk", "route", "feed", "ability", "same"} <= fewer.keys())
        self.assertFalse({"revert", "butterfly"} & fewer.keys())

    def test_append_only_and_roles(self):
        full = build.select(self.catalog)
        self.assertEqual(set(entries(full)), preview.WITH_FEEDING)
        ten = dict(full, entries=full["entries"][:-1])
        for rev in (build.READER, build.READER_V2, build.READER_V3):
            with self.subTest(rev=rev):
                raw = build.git_file(rev, "docs/notes/encyclopedia-preview/gu-reader.html").decode()
                page = preview.render(raw, full)
                result = data(page)
                self.assertEqual(result["entries"][:-1], data(preview.render(raw, ten))["entries"])
                self.assertEqual(entries(result)["wine"], entries(data(raw))["wine"])
                self.assertIn("本批选入 19 个", page.split(preview.DATA_OPEN)[0])
                rows = {r["id"]: r for r in entries(result)["feeding"]["claims"]}
                if rev == build.READER_V3:
                    self.assertEqual(rows["feeding.usual"]["role"], "fact")
                    self.assertEqual(rows["feeding.mimic"]["role"], "fact")
                    for key in ("awake", "story", "witness", "revert"):
                        row = rows["feeding." + key]
                        self.assertEqual(row["role"], "locator")
                        self.assertIsNone(row["statement"])
                    self.assertEqual(rows["feeding.reject"]["role"], "issue")
                else:
                    self.assertIn("唤醒", rows["feeding.awake"]["statement"])


if __name__ == "__main__":
    unittest.main()
