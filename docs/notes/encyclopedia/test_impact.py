"""对照同一版本、同一截止章的撤回结果。"""

import unittest

import build
import impact


class ImpactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = build.materials(build.NOTES.read_text(encoding="utf-8"), all_notes=True)

    def test_trade_can_be_replaced_before_its_last_basis_is_lost(self):
        first = impact.report(self.cat, (1, 23), ["price.trade", "price.trade"])
        self.assertEqual(first["withdrawn"], ["price.trade"])
        self.assertEqual(first["removed"], ["price.trade"])
        self.assertEqual(first["before"] - first["after"], 1)
        self.assertEqual(first["changed"], [
            {"id": "price.five",
             "before": {"refs": ["1.23.29-31", "1.23.36"], "parents": ["price.trade", "price.meal"]},
             "after": {"refs": ["1.23.47", "1.23.36"], "parents": ["price.mental", "price.meal"]}}
        ])
        both = ["price.trade", "price.mental"]
        early = impact.report(self.cat, (1, 23), both)
        self.assertIn("price.five", early["removed"])
        self.assertIn("price.days", early["removed"])
        self.assertFalse(early["changed"])
        later = impact.report(self.cat, (1, 39), both)
        changes = {x["id"]: x["after"] for x in later["changed"]}
        self.assertEqual(changes["price.five"]["parents"], ["price.quote", "price.meal"])
        self.assertIn("1.39.58", changes["price.days"]["refs"])

    def test_one_claim_or_shared_line(self):
        one = impact.report(self.cat, (1, 23), ["price.keep"])
        shared = impact.report(self.cat, (1, 23), withdrawn_lines=["1.23.67"])
        self.assertEqual(one["removed"], ["price.keep"])
        self.assertEqual(set(shared["removed"]), {"price.keep", "price.pack"})

    def test_parent_change_with_same_source(self):
        # 原文位置相同，两条父判断却不能互相代签。
        ref = "1.23.36"
        rows = {
            "price.a": ("a", "甲", "原文", [([ref], [])], "甲", ""),
            "price.b": ("b", "乙", "原文", [([ref], [])], "乙", ""),
            "price.c": ("c", "丙", "推断", [([], ["price.a"]), ([], ["price.b"])], "丙", ""),
        }
        chapters, _, sources, hashes, _ = self.cat
        catalog = chapters, rows, {ref: sources[ref]}, hashes, ["price"]
        result = impact.report(catalog, withdrawn=["price.a"])
        self.assertEqual(result["removed"], ["price.a"])
        self.assertEqual(result["changed"], [
            {"id": "price.c", "before": {"refs": [ref], "parents": ["price.a"]},
             "after": {"refs": [ref], "parents": ["price.b"]}}
        ])

    def test_alternate_quote_without_parents(self):
        result = impact.report(self.cat, (1, 113), withdrawn_lines=["1.113.51"])
        self.assertEqual(set(result["removed"]), {"bid.missed", "bid.motive"})
        self.assertEqual(result["changed"], [
            {"id": "bid.bought", "before": {"refs": ["1.113.51"], "parents": []},
             "after": {"refs": ["1.113.50"], "parents": []}}
        ])

    def test_before_future_source_and_invalid_request(self):
        result = impact.report(self.cat, (1, 35), withdrawn_lines=["1.52.4"])
        self.assertEqual(result["before"], result["after"])
        self.assertFalse(result["removed"] or result["changed"])
        with self.assertRaises(ValueError):
            impact.report(self.cat, withdrawn=["price.unknown_id"])
        with self.assertRaises(ValueError):
            impact.report(self.cat, withdrawn_lines=["1.23.999"])


if __name__ == "__main__":
    unittest.main()
