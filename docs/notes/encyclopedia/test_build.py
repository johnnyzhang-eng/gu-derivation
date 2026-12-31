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
        for name in ("git_file", "git_blob", "index"):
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

    def test_boar_identification(self):
        self.assertNotIn("boar.series", self.claims((1, 61)))
        listed = self.claims((1, 62))
        self.assertTrue({"boar.rare", "boar.series"} <= listed.keys())
        self.assertTrue({"boar.look", "boar.rank", "boar.flight"}.isdisjoint(listed))
        found = self.claims((1, 63))
        self.assertEqual(found["boar.look"]["refs"], ["1.63.87-92"])
        self.assertNotIn("boar.rank", found)
        self.assertEqual(self.claims((1, 64))["boar.rank"]["rank"], "一转")
        self.assertNotIn("boar.look", self.claims((1, 63), lines=["1.63.92"]))
        remaining = self.claims((1, 70), lines=["1.63.91"])
        self.assertNotIn("boar.look", remaining)
        self.assertTrue({"boar.flight", "boar.rank", "boar.fed"} <= remaining.keys())
        self.assertNotIn("boar.fed", self.claims((1, 70), lines=["1.70.62"]))

    def test_boar_rank_sources(self):
        for at, lost, ref in [
            ((1, 64), [], "1.64.27"),
            ((1, 70), ["1.64.27"], None),
            ((1, 71), ["1.64.27"], "1.71.49"),
            ((2, 62), ["1.64.27", "1.71.49"], None),
            ((2, 63), ["1.64.27", "1.71.49"], "2.63.4"),
            ((6, 368), ["1.64.27", "1.71.49", "2.63.4"], None),
        ]:
            with self.subTest(at=at):
                rows = self.claims(at, lines=lost)
                self.assertEqual(rows["boar.rare"]["refs"], ["1.62.73"])
                if ref is None:
                    self.assertNotIn("boar.rank", rows)
                else:
                    expected = [ref, "1.62.57-58"] if ref == "2.63.4" else [ref]
                    self.assertEqual(rows["boar.rank"]["refs"], expected)
        lost = ["1.64.27", "1.71.49", "1.62.57"]
        self.assertEqual(self.claims((2, 63), lines=lost)["boar.rank"]["refs"],
                         ["2.63.4", "2.31.55"])
        self.assertNotIn("boar.rank", self.claims((2, 63), lines=lost + ["2.31.55"]))
        self.assertNotIn("boar.rank", self.claims((2, 63), "boar.series", lines=lost))
        self.assertNotIn("boar.rare", self.claims((2, 63), "boar.series", lines=lost + ["1.62.73"]))
        removed = self.claims((2, 63), "boar.rank")
        self.assertNotIn("boar.rank", removed)
        self.assertIn("boar.look", removed)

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

    def test_appearance_and_comparison_require_a_subject(self):
        rows = self.claims((1, 62), lines=["1.62.57-58", "1.62.66-67", "1.62.69", "1.62.73"])
        self.assertFalse([k for k in rows if k.startswith("boar.")])
        rows = self.claims((1, 62), lines=["1.62.67"])
        self.assertEqual(rows["boar.short"]["parents"], ["boar.lasting"])
        rows = self.claims((1, 71), lines=["1.64.27"])
        self.assertIn("boar.rank", rows)
        self.assertNotIn("boar.peer", rows)
        self.assertIn("boar.next", rows)
        rows = self.claims((1, 71), lines=["1.64.30"])
        self.assertFalse({"boar.route", "boar.next"} & rows.keys())
        self.assertIn("boar.peer", rows)

    def test_five_days_do_not_require_a_purchase(self):
        rows = self.claims((1, 23))
        sale = rows["price.trade"]["amounts"]
        meal = rows["price.meal"]["amounts"]
        self.assertEqual(sale, dict(quantity=10, unit="片", paid=1, currency="元石", transaction="成交"))
        self.assertEqual(sale["quantity"] / meal["quantityPerMeal"], rows["price.five"]["amounts"]["meals"])
        self.assertEqual(meal["quantityPerMeal"] * meal["mealsPerDay"] * 5,
                         rows["price.fivedays"]["amounts"]["quantityForFiveDays"])
        rows = self.claims((1, 23), "price.trade", "price.mental", "price.keep")
        self.assertNotIn("price.five", rows)
        self.assertEqual(rows["price.fivedays"]["parents"], ["price.meal"])
        rows = self.claims((1, 23), "price.meal")
        self.assertEqual(rows["price.fivedays"]["parents"], ["price.mental"])
        self.assertNotIn("月兰", rows["price.fivedays"]["statement"])
        rows = self.claims((1, 39), "price.meal", "price.mental")
        self.assertNotIn("price.fivedays", rows)
        self.assertNotIn("quantityForFiveDays", rows["price.five"]["amounts"])
        with self.assertRaisesRegex(ValueError, "量词"):
            build.build(self.notes.replace("每顿两片，每天两顿", "每顿三片，每天两顿"))

    def test_two_balances(self):
        rows = self.claims((1, 23))
        self.assertEqual(rows["price.unsettled"]["verdict"], "未证")
        self.assertEqual(rows["price.gap"]["refs"], ["1.23.50", "1.23.51-53"])
        self.assertEqual(rows["price.prorated"]["refs"], ["1.23.47", "1.23.49"])
        later = self.claims((1, 23), lines=["1.23.43"])["price.restock"]
        self.assertNotIn("三块", later["statement"] + later["limit"])
        self.assertNotIn("notice.receipt", self.claims((1, 23), lines=["1.23.50"]))
        for line, gone, kept in [
            (43, ["advance", "unsettled"], ["gap", "prorated"]),
            (47, ["mental", "wine", "rate", "prorated"], ["gap", "period", "five"]),
            (49, ["period", "prorated"], ["rate", "ledger", "gap"]),
            (50, ["ledger", "recount", "gap", "unsettled"], ["prorated", "cash"]),
            (53, ["cash", "gap", "unsettled"], ["prorated", "recount"]),
            (65, ["restock"], ["gap", "advance", "unsettled"]),
        ]:
            with self.subTest(line=line):
                rows = self.claims((1, 23), lines=[f"1.23.{line}"])
                self.assertFalse({"price." + key for key in gone} & rows.keys())
                self.assertTrue({"price." + key for key in kept} <= rows.keys())

    def test_simulation_needs_the_five_day_quantity(self):
        for commit in (build.READER, build.READER_V2):
            template = build.git_file(commit, "docs/notes/encyclopedia-preview/gu-reader.html").decode()
            for key in (None, "price.fivedays", "price.five", "price.trade", "price.meal", "price.keep"):
                with self.subTest(commit=commit, key=key):
                    packet = build.build(self.notes, withdrawn=[key] if key else [])
                    html = preview.render(template, packet)
                    data = json.loads(html.split(preview.DATA_OPEN)[1].split("</script>")[0])
                    entry = next(e for e in data["entries"] if e["id"] == "price")
                    self.assertEqual("simulation" in entry, key in (None, "price.keep"))
                    if key == "price.fivedays":
                        self.assertIn("price.five", [c["id"] for c in entry["claims"]])
                        self.assertNotIn("二十片", json.dumps(entry, ensure_ascii=False))

    def test_review_scope(self):
        rows = self.extended((6, 12))
        for key in ["boar.test", "boar.recall", "price.mental", "luck.estimate", "luck.resist"]:
            self.assertEqual(rows[key]["review_route"], "human", key)
            self.assertEqual(rows[key]["review"], "pending", key)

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
        for spec in ["1.23", "1.23.0", "1.23.32-29", "1.23.36-999", "1.23.2", "9.2.3", "1.20.63-64"]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                build.build(self.notes, withdrawn_lines=[spec])

    def extended(self, chapter, *lines):
        data = build.build(self.notes, chapter, withdrawn_lines=lines, extended=True)
        self.assertIsNone(data["answer"])
        self.assertFalse(data["verified_claims"])
        self.assertEqual(len(data["note_hashes"]), 3)
        for ref in data["sources"].values():
            self.assertLessEqual((ref["volume"], ref["file"]), chapter)
        rows = {}
        for entry in data["entries"]:
            for c in entry["claims"]:
                self.assertEqual(c["review"], "pending")
                if c["verdict"] != "支持":
                    self.assertNotIn(c["id"], entry["lead"])
                    self.assertIsNone(c["grade"])
                    self.assertEqual(c["review_route"], "human")
                for parent in c["parents"]:
                    self.assertEqual(rows[parent]["verdict"], "支持")
                    self.assertTrue(set(rows[parent]["refs"]) <= set(c["refs"]))
                rows[c["id"]] = c
        return rows

    def test_observer(self):
        rows = self.extended((3, 203))
        self.assertIn("luck.doubt", rows)
        self.assertNotIn("luck.ascended", rows)
        rows = self.extended((3, 206), "3.206.7")
        self.assertIn("luck.decrease", rows)
        self.assertNotIn("luck.remaining", rows)
        self.assertNotIn("luck.later", rows)
        self.assertNotIn("luck.conflict", self.extended((4, 110)))
        self.assertIn("luck.blind", self.extended((4, 25)))
        self.assertNotIn("luck.self", self.extended((4, 25)))
        rows = self.extended((4, 111))
        self.assertEqual(rows["luck.conflict"]["verdict"], "冲突")
        self.assertIn("luck.decrease", rows["luck.conflict"]["parents"])
        self.assertIn("luck.later", self.extended((4, 111), "3.206.6")["luck.conflict"]["parents"])
        self.assertNotIn("luck.conflict", self.extended((4, 111), "3.206.6", "3.213.6"))
        rows = self.extended((4, 174), "4.111.68")
        self.assertNotIn("luck.conflict", rows)
        self.assertTrue({"luck.self", "luck.decrease", "luck.ascended"} <= rows.keys())

    def test_identity_must_match_the_sighting(self):
        missing = ("3.204.49-60", "3.206.28-30")
        rows = self.extended((4, 111), *missing)
        self.assertNotIn("luck.ascended", rows)
        self.assertEqual(rows["luck.conflict"]["parents"], ["luck.duel", "luck.later", "luck.restriction"])
        rows = self.extended((4, 111), *missing, "3.213.6")
        self.assertTrue({"luck.decrease", "luck.duel", "luck.restriction"} <= rows.keys())
        self.assertNotIn("luck.conflict", rows)

    def test_soul(self):
        rows = self.extended((3, 5), "3.5.44")
        self.assertNotIn("soul.heal", rows)
        self.assertIn("soul.risk", rows)
        self.assertNotIn("soul.turn", self.extended((3, 38)))
        self.assertIn("soul.turn", self.extended((3, 49)))
        rows = self.extended((3, 96), "3.96.52")
        self.assertNotIn("soul.dilution", rows)
        self.assertIn("soul.relief", rows)
        self.assertIn("soul.pending", rows)
        self.assertNotIn("soul.change", rows)
        self.assertIn("soul.change", self.extended((4, 52)))

    def test_soul_recovery_and_quantity(self):
        rows = self.extended((3, 5))
        self.assertEqual(rows["soul.total"]["parents"], ["soul.first", "soul.heal"])
        self.assertEqual(rows["soul.total"]["refs"], ["3.5.42", "3.5.44"])
        for line, gone, kept in [
            (33, ["look", "ease"], ["nourish", "total"]),
            (38, ["nourish"], ["look", "heal", "total"]),
            (42, ["first", "look", "total"], ["heal", "risk"]),
            (43, ["stones"], ["total", "look"]),
            (44, ["heal", "total"], ["first", "stones", "ease"]),
            (51, ["risk"], ["margin"]),
            (54, ["margin"], ["risk"]),
        ]:
            with self.subTest(line=line):
                rows = self.extended((3, 5), f"3.5.{line}")
                self.assertFalse({"soul." + key for key in gone} & rows.keys())
                self.assertTrue({"soul." + key for key in kept} <= rows.keys())

    def test_container_and_contents(self):
        for name, chapter in [("container", 52), ("offer", 53), ("wrap", 56), ("pact", 56),
                              ("capacity", 58), ("sale", 58), ("spent", 58), ("break", 159),
                              ("rest", 159), ("disposable", 176)]:
            with self.subTest(name=name):
                self.assertNotIn("soul." + name, self.extended((4, chapter - 1)))
                self.assertIn("soul." + name, self.extended((4, chapter)))
        for line, missing in [(47, "shell"), (53, "cargo"), (61, "name")]:
            rows = self.extended((4, 52), f"4.52.{line}")
            self.assertNotIn("soul.container", rows)
            self.assertEqual({k for k in ("shell", "cargo", "name") if "soul." + k not in rows},
                             {missing})
            self.assertIn("soul.change", rows)
        rows = self.extended((4, 176), "4.58.59", "4.52.58", "4.52.1")
        self.assertNotIn("soul.capacity", rows)
        self.assertTrue({"soul.container", "soul.disposable", "soul.spent"} <= rows.keys())
        self.assertEqual(rows["soul.change"]["refs"], ["4.58.15"])
        self.assertEqual(rows["soul.vessel"]["refs"], ["4.56.61"])
        self.assertFalse(any("rank" in c for k, c in rows.items() if k.startswith("soul.")))

    def test_distinct_heading_and_file(self):
        packet = build.build(self.notes, (4, 347), extended=True)
        self.assertEqual(packet["sources"]["4.347.76"]["heading"], 348)
        self.assertNotIn("4.348.32", packet["sources"])
        self.assertIn("soul.mortal", self.extended((4, 348)))
        self.assertNotIn("soul.pack", self.extended((4, 348), "4.347.76"))
        chapters = build.index()
        path = chapters[4, 347]["path"]
        for label in ["文件347", "文件347 题347", "文件348 题349"]:
            with self.subTest(label=label), self.assertRaises(ValueError):
                build.locate(f"[卷4 {label} 行76]({build.BASE}{path}#L76)", chapters, {}, {})

    def test_wolf_inventory_by_chapter(self):
        order = ["soul.purchase", "soul.stock", "soul.used", "soul.search"]
        for chapter, count in [(87, 0), (88, 1), (95, 1), (96, 2), (102, 2), (103, 4)]:
            with self.subTest(chapter=chapter):
                rows = self.extended((3, chapter))
                self.assertEqual([key for key in rows if key in order], order[:count])
                self.assertEqual("soul.whereabouts" in rows, count >= 2)
        self.assertEqual(rows["soul.stock"]["kind"], "心声")
        purchase = rows["soul.purchase"]
        self.assertIn("十八只", purchase["statement"])
        self.assertIn("记载", purchase["statement"])
        self.assertIn("库存或用量", purchase["limit"])
        self.assertIn("最高为四转", rows["soul.used"]["statement"])
        self.assertNotIn("十八只", rows["soul.used"]["statement"])

    def test_wolf_inventory_withdrawals(self):
        evidence = {"soul.purchase": "3.88.63", "soul.stock": "3.96.56",
                    "soul.used": "3.103.16", "soul.search": "3.103.17"}
        for mask in range(16):
            omit = [line for i, line in enumerate(evidence.values()) if mask & (1 << i)]
            with self.subTest(omit=omit):
                rows = self.extended((3, 103), *omit)
                kept = [cid for cid, line in evidence.items() if line not in omit]
                self.assertEqual([cid for cid in evidence if cid in rows], kept)
                self.assertIn("soul.relief", rows)
                for cid in kept:
                    disputed = cid == "soul.purchase"
                    self.assertEqual(rows[cid]["review_route"], "human" if disputed else "independent_agent")
                    self.assertEqual(rows[cid]["revision"], 2 if disputed else 1)
                    self.assertEqual(rows[cid]["review"], "pending")
                if "soul.purchase" in kept and len(kept) >= 2:
                    gap = rows["soul.whereabouts"]
                    self.assertEqual(gap["verdict"], "未证")
                    self.assertEqual(gap["parents"], kept[:2])
                    self.assertEqual(gap["review_route"], "human")
                    self.assertEqual(gap["revision"], 2)
                    self.assertIn("实际取得和去向", gap["limit"])
                else:
                    self.assertNotIn("soul.whereabouts", rows)
                if "soul.purchase" not in kept:
                    self.assertFalse(any("十八只" in row["statement"] + row["limit"]
                                         for cid, row in rows.items() if cid.startswith("soul.")))

    def all_rows(self, at, *lines, omit=()):
        if not hasattr(self, "catalog"):
            self.catalog = build.materials(self.notes, all_notes=True)
        packet = build.select(self.catalog, at, omit, lines)
        self.assertIsNone(packet["answer"])
        self.assertEqual(packet["verified_claims"], [])
        self.assertEqual(len(packet["entries"]), 11)
        self.assertEqual(len(packet["note_hashes"]), 9)
        rows = {}
        for e in packet["entries"]:
            for row in e["claims"]:
                self.assertEqual(row["review"], "pending")
                if row["verdict"] != "支持":
                    self.assertIsNone(row["grade"])
                    self.assertEqual(row["review_route"], "human")
                    self.assertNotIn(row["id"], e["lead"])
                for key in row["parents"]:
                    self.assertEqual(rows[key]["verdict"], "支持")
                    self.assertTrue(set(rows[key]["refs"]) <= set(row["refs"]))
                rows[row["id"]] = row
        self.assertEqual(set(packet["sources"]), {key for r in rows.values() for key in r["refs"]})
        for source in packet["sources"].values():
            self.assertLessEqual((source["volume"], source["file"]), at)
        return rows

    def rebirth_at(self, n, *lines, omit=()):
        return {k.split(".")[1]: c for k, c in self.all_rows((4, n), *lines, omit=omit).items()
                if k.startswith("rebirth.")}

    def test_directions_and_delivery(self):
        self.assertEqual(self.rebirth_at(320), {})
        before = self.rebirth_at(322)
        self.assertEqual(set(before), {"return", "pause", "site", "want", "dig"})
        now = self.rebirth_at(323)
        self.assertTrue(all("义天山一役后" in c["life"] for c in now.values()))
        self.assertIn("found", now)
        self.assertNotIn("lack", now)
        self.assertEqual(now["haul"]["amounts"], {"quantity": 18, "unit": "块", "transaction": "取得"})
        self.assertEqual(now["left"]["verdict"], "未证")
        self.assertEqual(now["aware"]["verdict"], "排除")
        self.assertEqual(now["unknown"]["review_route"], "human")
        for line, gone, kept in [
                (4, "miss memory compare", "failed site haul"),
                (9, "unknown aware", "guess trigger failed"),
                (21, "pick memory compare", "haul formation"),
                (22, "grade wing", "haul pick"),
                (24, "haul compare left", "memory pick offer grade"),
                (41, "offer deal left", "compare haul")]:
            rows = self.rebirth_at(323, "4.323." + str(line))
            self.assertFalse(set(gone.split()) & rows.keys())
            self.assertTrue(set(kept.split()) <= rows.keys())
        self.assertNotIn("failed", self.rebirth_at(323, "4.323.12"))
        self.assertNotIn("failed", self.rebirth_at(323, "4.323.3", "4.323.5"))
        self.assertIn("failed", self.rebirth_at(323, "4.323.3"))
        self.assertEqual(self.rebirth_at(324, "4.323.12")["failed"]["refs"], ["4.324.33-34"])
        self.assertEqual(self.rebirth_at(324, "4.323.12", "4.324.33")["failed"]["refs"], ["4.324.34-35"])
        self.assertIn("compare", self.rebirth_at(323, omit=["rebirth.memory"]))
        self.assertNotIn("grade", self.rebirth_at(323, "4.323.19"))
        self.assertNotIn("memory", self.rebirth_at(323, omit=["rebirth.site"]))

    def test_tree_and_fruit(self):
        self.assertNotIn("before", self.rebirth_at(323, "4.323.93"))
        self.assertIn("before", self.rebirth_at(323, "4.323.96"))
        self.assertNotIn("fruit", self.rebirth_at(326))
        cutoff = self.rebirth_at(324, "4.324.22")
        self.assertNotIn("lack", cutoff)
        self.assertEqual(cutoff["need"]["refs"], ["4.324.28-29"])
        self.assertNotIn("need", self.rebirth_at(324, "4.324.22", "4.324.29"))
        removed = []
        for n, key, line in [(327, "picked", "4.327.82"), (330, "more", "4.330.3"), (331, "all", "4.331.83")]:
            rows = self.rebirth_at(n, *removed)
            self.assertEqual(rows["fruit"]["parents"], ["rebirth." + key])
            self.assertEqual("all" in rows, n == 331)
            removed.append(line)
            self.assertNotIn("fruit", self.rebirth_at(n, *removed))
        self.assertIn("all", self.rebirth_at(331, "4.331.80"))
        self.assertNotIn("period", self.rebirth_at(331, "4.331.80"))
        self.assertNotIn("all", self.rebirth_at(331, "4.331.81"))
        self.assertEqual(self.rebirth_at(331)["period"]["refs"], ["4.331.80", "4.331.81", "4.331.83"])
        after = self.rebirth_at(331, removed[-1])
        self.assertNotIn("period", after)
        self.assertTrue({"picked", "more", "fruit"} <= after.keys())

    def test_when_control_changes(self):
        self.assertIn("news", self.rebirth_at(348, "4.348.53"))
        self.assertIn("out", self.rebirth_at(348, "4.348.45"))
        self.assertIn("start", self.rebirth_at(352))
        self.assertNotIn("control", self.rebirth_at(352))
        self.assertNotIn("title", self.rebirth_at(352))
        self.assertIn("title", self.rebirth_at(353))
        self.assertNotIn("enter", self.rebirth_at(353))
        self.assertEqual(self.rebirth_at(353)["control"]["refs"], ["4.353.32-33"])
        lines = ["4.353.33", "4.353.34", "4.353.59"]
        self.assertIn("control", self.rebirth_at(353, *lines[:2], "4.353.61"))
        for count, refs in enumerate([["4.353.31", "4.353.34"], ["4.353.59"], ["4.354.83-87"]], 1):
            rows = self.rebirth_at(354, *lines[:count])
            self.assertNotIn("finish", rows)
            self.assertEqual(rows["control"]["refs"], refs)
        self.assertNotIn("control", self.rebirth_at(353, *lines))
        dropped = self.rebirth_at(360, *lines, "4.354.87")
        self.assertNotIn("arc", dropped)
        self.assertTrue({"use", "pilot", "again", "gone"} <= dropped.keys())
        self.assertNotIn("gone", self.rebirth_at(359, "4.359.99"))
        self.assertEqual(self.rebirth_at(360, "4.359.99")["gone"]["refs"], ["4.360.62"])
        self.assertNotIn("gone", self.rebirth_at(360, "4.359.99", "4.360.62"))
        self.assertIn("control", self.rebirth_at(360))
        self.assertNotIn("arc", self.rebirth_at(360, "4.323.12", "4.324.34"))

    def cultivation_at(self, n, *lines):
        return {k.split(".")[1]: c for k, c in self.all_rows((1, n), *lines).items()
                if k.startswith("cultivation.")}

    def test_essence_is_not_advancement(self):
        at = self.cultivation_at

        self.assertEqual(at(28), {})
        removed = []
        for chapter, last, parent in [(29, "1.29.29", "early"), (35, "1.35.17", "actual"),
                                      (43, "1.43.10", "full"), (70, "1.70.71", "higher")]:
            with self.subTest(chapter=chapter):
                self.assertNotIn("quality", at(chapter - 1, *removed))
                item = at(chapter, *removed)["quality"]
                self.assertEqual(item["parents"], ["cultivation." + parent])
                self.assertEqual(item["review_route"], "human")
                removed.append(last)
                self.assertNotIn("quality", at(chapter, *removed))
        self.assertNotIn("higher", at(68))
        self.assertIn("高阶真元", at(68)["use"]["aliases"])
        self.assertIn("高阶真元", at(70, *removed)["dark"]["aliases"])
        self.assertEqual(at(70, "1.68.29")["use"]["refs"], ["1.70.34"])
        self.assertNotIn("use", at(69, "1.68.29"))
        self.assertNotIn("use", at(70, "1.68.29", "1.70.34"))
        self.assertNotIn("higher", at(70, *removed))
        self.assertNotIn("cost", at(34, "1.29.19"))
        self.assertIn("again", at(34, "1.29.19"))
        self.assertIn("cost", at(34, "1.34.14"))

    def test_cultivation_issues_need_both_sides(self):
        at = self.cultivation_at

        issue = at(35)["misread"]
        self.assertEqual(issue["verdict"], "排除")
        self.assertIn("一转初阶", issue["correction"])
        self.assertNotIn("一转初阶", issue["statement"])
        self.assertNotIn("misread", at(35, "1.35.16"))
        self.assertIn("actual", at(35, "1.35.16"))
        self.assertIn("guess", at(35, "1.35.17"))
        self.assertNotIn("misread", at(35, "1.35.17"))
        self.assertEqual(at(43)["capacity"]["verdict"], "冲突")
        self.assertNotIn("capacity", at(43, "1.43.10"))
        self.assertNotIn("capacity", at(43, "1.29.13", "1.34.8"))
        self.assertIn("full", at(43, "1.29.13", "1.34.8"))
        self.assertNotIn("timing", at(51))
        self.assertEqual(at(52)["timing"]["verdict"], "冲突")
        self.assertEqual(at(52)["fixed"]["verdict"], "未证")
        for line, gone, kept in [
            ("1.50.66", {"start", "fixed"}, {"wash", "change", "declare", "rest"}),
            ("1.50.84", {"change"}, {"wall", "declare", "seen", "confirm"}),
            ("1.50.86", {"rest", "fixed"}, {"start", "change", "order"}),
            ("1.50.87", {"declare", "order", "timing"}, {"change", "defence", "confirm"}),
            ("1.50.91", {"door", "order", "timing"}, {"declare", "defence"}),
            ("1.52.5", {"defence", "timing"}, {"order", "check"}),
            ("1.52.25", {"colour", "check"}, {"seen", "confirm"}),
            ("1.52.27", {"seen", "check"}, {"colour", "confirm"}),
            ("1.52.29", {"confirm", "check"}, {"colour", "seen", "declare"}),
        ]:
            with self.subTest(withdrawn=line):
                rows = at(52, line)
                self.assertFalse(gone.intersection(rows))
                self.assertTrue(kept.issubset(rows))

    def test_healing_stages(self):
        early = self.all_rows((4, 68))
        self.assertNotIn("marks.clean", early)
        self.assertIn("治疗", early["marks.beast"]["aliases"])
        self.assertIn("治疗", early["marks.closure"]["aliases"])
        rows = self.all_rows((4, 69), "4.69.7")
        self.assertNotIn("marks.clean", rows)
        self.assertTrue({"marks.return", "marks.partial", "marks.recovery"} <= rows.keys())
        rows = self.all_rows((4, 69), "4.69.20")
        self.assertIn("marks.clean", rows)
        self.assertNotIn("marks.recovery", rows)
        rows = self.all_rows((4, 72), "4.72.44")
        self.assertNotIn("marks.organs", rows)
        self.assertIn("marks.bed", rows)
        self.assertIn("marks.progress", rows)
        self.assertNotIn("marks.progress", self.all_rows((4, 72), "4.72.38"))

    def test_healing_examples(self):
        self.assertNotIn("marks.scope", self.all_rows((5, 119)))
        rows = self.all_rows((5, 120), "5.120.57")
        self.assertTrue({"marks.ice", "marks.scope"}.isdisjoint(rows))
        self.assertTrue({"marks.mortal", "marks.heart", "marks.remain"} <= rows.keys())
        rows = self.all_rows((6, 174), "6.174.77")
        self.assertNotIn("marks.environment", rows)
        self.assertIn("marks.counter", rows)
        self.assertIn("marks.blood", self.all_rows((6, 366)))

    def test_bidding(self):
        rows = self.all_rows((1, 111), "1.111.47")
        self.assertNotIn("bid.difference", rows)
        self.assertTrue({"bid.estimate", "bid.exception", "bid.secret"} <= rows.keys())
        self.assertNotIn("bid.record", rows)
        rows = self.all_rows((1, 113), "1.113.52")
        self.assertNotIn("bid.motive", rows)
        self.assertTrue({"bid.offer", "bid.missed", "bid.record", "bid.gap"} <= rows.keys())
        rows = self.all_rows((1, 113), "1.113.51")
        self.assertEqual(rows["bid.bought"]["refs"], ["1.113.50"])
        rows = self.all_rows((1, 113), "1.113.47-48", "1.113.51")
        self.assertNotIn("bid.record", rows)
        self.assertTrue({"bid.read", "bid.offer", "bid.talent", "bid.bought"} <= rows.keys())
        self.assertNotIn("bid.bought", self.all_rows((1, 113), "1.113.51", "1.113.50"))
        self.assertNotIn("bid.gap", self.all_rows((1, 113), omit=["bid.record"]))

    def test_wine_purchase_and_use(self):
        self.assertNotIn("bid.fusion", self.all_rows((1, 120)))
        rows = self.all_rows((1, 121), "1.121.68")
        self.assertTrue({"bid.fusion", "bid.brew", "bid.reward"} <= rows.keys())
        self.assertNotIn("bid.expense", rows)
        rows = self.all_rows((1, 121), "1.121.69")
        self.assertNotIn("bid.reward", rows)
        self.assertEqual(rows["bid.balance"]["refs"], ["1.121.68", "1.121.70"])
        self.assertNotIn("bid.balance", self.all_rows((1, 121), "1.121.68-69"))
        self.assertNotIn("bid.balance", self.all_rows((1, 121), "1.121.70"))
        rows = self.all_rows((1, 120))
        self.assertIn("bid.order", rows)
        self.assertNotIn("bid.reward", rows)
        rows = self.all_rows((1, 121), "1.120.59")
        self.assertNotIn("bid.order", rows)
        self.assertTrue({"bid.reward", "bid.balance"} <= rows.keys())
        rows = self.all_rows((1, 124), "1.123.66")
        self.assertNotIn("bid.unavailable", rows)
        self.assertTrue({"bid.refusal", "bid.appeal", "bid.fusion", "bid.buyer"} <= rows.keys())
        rows = self.all_rows((1, 147), "1.147.85")
        self.assertTrue({"bid.supplied", "bid.need", "bid.identity", "bid.purpose"}.isdisjoint(rows))
        self.assertIn("bid.rebuff", rows)
        self.assertIn("bid.supplied", self.all_rows((1, 147), "1.147.88"))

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

    def test_inheritance_reading_order(self):
        def chapter(f):
            return {i.split(".")[1] for i in self.all_rows((1, f)) if i.startswith("treasure.")}
        self.assertEqual(chapter(59), set())
        self.assertEqual(chapter(60), {"kind", "leave", "powder"})
        self.assertEqual(chapter(61) - chapter(60), {"block", "collapse", "tools"})
        self.assertEqual(chapter(62), chapter(61))
        self.assertEqual(chapter(63) - chapter(62), {"purpose", "soil", "light", "got"})
        self.assertEqual(chapter(64) - chapter(63), {"held", "infer"})
        self.assertEqual(chapter(70) - chapter(69), {"use", "refining"})
        self.assertEqual(chapter(71) - chapter(70), {"fail", "weight"})
        self.assertEqual(chapter(78), chapter(71))
        self.assertTrue({"prior", "roll", "fifty", "pass", "door"} <= chapter(79) - chapter(78))

    def test_inheritance_recollection_and_observation(self):
        rows = self.all_rows((1, 79))
        for key in ("collapse", "purpose", "infer", "weight", "prior", "risk", "threshold",
                    "refining", "strength"):
            self.assertEqual(rows["treasure." + key]["review_route"], "human")
        self.assertEqual(rows["treasure.weight"]["source"], "当事人")
        self.assertEqual(rows["treasure.prior"]["source"], "方源")
        self.assertEqual(rows["treasure.threshold"]["verdict"], "未证")
        self.assertEqual(rows["treasure.refining"]["verdict"], "未证")
        for ref, gone, kept in [
            ("1.63.46", {"light"}, {"got", "held", "use"}),
            ("1.63.92", {"got", "refining"}, {"held", "infer", "use"}),
            ("1.71.39", {"fail"}, {"weight", "prior", "roll"}),
            ("1.71.40", {"weight"}, {"fail", "prior"}),
            ("1.79.7", {"threshold"}, {"prior", "roll", "fifty", "pass"}),
            ("1.79.12", {"prior", "threshold"}, {"roll", "fifty", "pass"}),
            ("1.79.22", {"fifty"}, {"platform", "pass", "chamber"}),
            ("1.79.23", {"fifty", "platform"}, {"pass", "chamber"}),
            ("1.79.24", {"pass", "chamber"}, {"platform", "fifty", "door"}),
            ("1.79.32", {"refined", "order"}, {"jade", "door"}),
            ("1.79.46", {"order"}, {"door", "strength", "refined"}),
            ("1.79.47", {"door", "strength"}, {"refined", "order", "pass"}),
        ]:
            with self.subTest(ref=ref):
                active = self.all_rows((1, 79), ref)
                for key in gone:
                    self.assertNotIn("treasure." + key, active)
                for key in kept:
                    self.assertIn("treasure." + key, active)

    def test_rock_location_and_later_account(self):
        key = "treasure.block"
        self.assertNotIn(key, self.all_rows((1, 62), "1.61.67"))
        self.assertEqual(self.all_rows((1, 63), "1.61.67")[key]["refs"], ["1.63.43", "1.63.51"])
        self.assertNotIn(key, self.all_rows((1, 70), "1.61.67", "1.63.43"))
        self.assertEqual(self.all_rows((1, 71), "1.61.67", "1.63.43")[key]["refs"], ["1.71.34-36"])
        self.assertNotIn("treasure.flowers", self.all_rows((1, 80)))
        rows = self.all_rows((1, 81), "1.63.92")
        self.assertIn("treasure.flowers", rows)
        self.assertNotIn("treasure.got", rows)
        self.assertNotIn("treasure.refining", rows)

    def test_separate_stone_and_door(self):
        rows = self.all_rows((1, 79), omit=["treasure.platform", "treasure.refined"])
        self.assertNotIn("treasure.fifty", rows)
        self.assertNotIn("treasure.order", rows)
        self.assertIn("treasure.pass", rows)
        self.assertIn("treasure.jade", rows)
        self.assertIn("treasure.door", rows)
        self.assertIn("treasure.strength", rows)
        self.assertNotIn("boar.fusion", rows)
        self.assertIn("boar.fusion", self.all_rows((1, 99)))

    def test_bad_notes(self):
        for old, new in (("第23章.txt#L29-L31)", "第23章.txt#L29-L32)"),
                         ("`notice.doubt`、`notice.posted`", "`notice.missing`、`notice.posted`"),
                         ("<br>`notice.identity`", "<br>`notice.night`")):
            with self.subTest(old=old):
                self.assertEqual(self.notes.count(old), 1)
                line = self.notes[:self.notes.index(old)].count("\n") + 1
                with self.assertRaisesRegex(ValueError, f"第 {line} 行"):
                    build.build(self.notes.replace(old, new))

    def test_columns(self):
        if subprocess.run(["git", "cat-file", "-e", build.READER_V2], cwd=build.ROOT).returncode:
            self.skipTest("本地没有栏目版提交")
        template = build.git_file(build.READER_V2, "docs/notes/encyclopedia-preview/gu-reader.html").decode()

        def data(html):
            return json.loads(html.split(preview.DATA_OPEN)[1].split("</script>")[0])

        original = data(template)
        for args in ({}, {"extended": True}, {"all_notes": True},
                     {"all_notes": True, "withdrawn": ["price.trade", "notice.posted", "soul.power"]},
                     {"all_notes": True, "withdrawn_lines": ["1.121.69", "1.23.30"]},
                     {"all_notes": True, "withdrawn": ["price.keep", "boar.ration"]},
                     {"all_notes": True, "withdrawn": ["boar.look", "boar.rank"]}):
            packet = build.build(self.notes, **args)
            incoming = {e["id"]: e for e in packet["entries"]}
            page = preview.render(template, packet)
            def engine(html):
                return html.split("const Reader = ", 1)[1].split("</script>", 1)[0]
            self.assertEqual(engine(template), engine(page))
            result = data(page)
            self.assertEqual(len(result["entries"]), len(original["entries"]) + len({"cultivation", "rebirth", "feeding"} & incoming.keys()))
            for old, entry in zip(original["entries"], result["entries"]):
                if old["id"] not in incoming:
                    self.assertEqual(old, entry)
                    continue
                notes = incoming[old["id"]]["claims"]
                self.assertEqual([c["noteId"] for c in entry["claims"]], [c["id"] for c in notes])
                for row, source in zip(entry["claims"], notes):
                    self.assertNotIn("note", row)
                    self.assertEqual(row["notePath"], source["note"])
                    self.assertEqual(row["refs"], source["refs"])
                    self.assertEqual(row["statement"], source["statement"])
                ids = {c["id"] for c in entry["claims"] if c["verdict"] == "支持"}
                self.assertEqual(ids, set(entry["lead"] + entry["details"]))
                self.assertFalse({"soul.power", "bid.motive"} & ids)
                self.assertTrue(all(a["claim"] in ids for a in entry["aliases"]))
                words = {t for a in entry["aliases"] for t in a["terms"]}
                if old["id"] == "boar":
                    self.assertEqual(["1-63", "外形"] in entry["chapterLinks"], "boar.look" in ids)
                    self.assertEqual("外形" in words, "boar.look" in ids)
                    ranks = [c["rank"] for c in entry["claims"] if "rank" in c]
                    self.assertEqual(ranks, ["一转"] if "boar.rank" in ids else [])
                    self.assertEqual(["1-64", "喂养"] in entry["chapterLinks"], "boar.ration" in ids)
                    self.assertEqual("口粮" in words, "boar.ration" in ids)
                if old["id"] == "price":
                    self.assertEqual("保质期" in words, "price.keep" in ids)
                if old["id"] == "soul":
                    self.assertEqual(entry["category"], "07")
                if old["id"] == "price" and "price.trade" not in ids:
                    self.assertNotIn("simulation", entry)
            self.assertEqual(set(result["sources"]), {k for e in result["entries"]
                             for c in e["claims"] for k in c["refs"]})
        with self.assertRaises(ValueError):
            preview.render(template + " ", self.full)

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
