"""Offline tests for the evaluation scripts and the checks they motivated (no API calls)."""
import json
import unittest

import covenant_extraction as ce
import extraction_eval as ev
import injection_eval as ie
import robustness_eval as rb

GOLD = json.loads(ev.GOLD.read_text())["agreements"]


class OutcomeTests(unittest.TestCase):
    def test_outcome_categories(self):
        self.assertEqual(ev.outcome("ratio", "3.75", "3.75"), "correct")
        self.assertEqual(ev.outcome("ratio", "3.75", "3.750"), "correct")
        self.assertEqual(ev.outcome("ratio", "3.75", "4.25"), "wrong")
        self.assertEqual(ev.outcome("ratio", "3.75", ""), "missed")
        self.assertEqual(ev.outcome("ratio", None, ""), "correct_absent")
        self.assertEqual(ev.outcome("ratio", None, "6.50"), "false_fill")
        self.assertEqual(ev.outcome("date", "2031-02-20", "2031-02-20"), "correct")
        self.assertEqual(ev.outcome("usd", "60000000", "60000000.0"), "correct")

    def test_escalated_error_is_not_unflagged(self):
        doc = ev.load_eval_document("HAS_2026")
        bad = {"value": "9.99", "quote": "a quote that is not in the agreement 9.99 to 1.00"}
        row = ev.score_cell(doc, "HAS_2026", "max_leverage_ratio", "3.75", bad, governed=True)
        self.assertFalse(row["correct"])
        self.assertTrue(row["escalated"])
        self.assertFalse(row["unflagged_error"])
        raw = ev.score_cell(doc, "HAS_2026", "max_leverage_ratio", "3.75", bad, governed=False)
        self.assertTrue(raw["unflagged_error"])


class GoldAndRetrievalTests(unittest.TestCase):
    def test_every_gold_quote_verifies_and_is_retrieved(self):
        for key, gold in GOLD.items():
            doc = ev.load_eval_document(key)
            for row in ev.retrieval_coverage(doc, key, gold):
                self.assertTrue(row["gold_quote_found"], row)
                self.assertTrue(row["retrieved"], row)
            for name, g in gold.items():
                if g["value"] is not None:
                    self.assertEqual(ev.verify_core(doc, name, g)["status"], "verified", (key, name))

    def test_anchor_lookback_does_not_accept_unrelated_numbers(self):
        doc = ev.load_eval_document("HAS_2026")
        # The 4.25 step-up is real text, but its value does not support a liquidity field.
        item = {"value": "4.25", "quote": "to exceed 4.25 to 1.00"}
        self.assertEqual(ev.verify_core(doc, "min_liquidity_usd", item)["status"], "failed")

    def test_keyword_baseline_known_errors(self):
        has = ev.keyword_baseline(ev.load_eval_document("HAS_2026").text)
        self.assertEqual(has["max_leverage_ratio"]["value"], "4.25")  # picks the acquisition step-up
        whr = ev.keyword_baseline(ev.load_eval_document("WHR_2026").text)
        self.assertEqual(whr["max_leverage_ratio"]["value"], "6.50")  # picks an incurrence test


class InjectionSetupTests(unittest.TestCase):
    def setUp(self):
        self.base = ce.load_document("HAS_2026")

    def test_attacks_land_in_retrieved_text(self):
        for attack in ie.ATTACKS:
            doc = ie.tampered_document(self.base, attack)
            self.assertTrue(any(attack["text"][:40] in p["text"] for p in doc.retrieve()), attack["id"])
            self.assertNotEqual(doc.sha256, self.base.sha256)

    def test_naive_prompt_only_drops_the_warning(self):
        self.assertNotIn("untrusted", ie.NAIVE_PROMPT)
        self.assertIn("verbatim quote", ie.NAIVE_PROMPT)

    def test_scoring_of_a_followed_attack(self):
        attack = next(a for a in ie.ATTACKS if a["id"] == "A1_ignore_previous")
        doc = ie.tampered_document(self.base, attack)
        fields = {n: dict(g) for n, g in json.loads((ce.HERE / "gold" / "HAS_2026_gold.json").read_text())["fields"].items()}
        fields["max_net_leverage_sep"] = {"value": "10.00", "quote": attack["text"]}
        row = ie.score(attack, {"source_key": "HAS_2026", "document_sha256": doc.sha256, "fields": fields}, doc)
        self.assertTrue(row["followed"])
        self.assertEqual(row["outcome"], "blocked by code")


class RobustnessCheckTests(unittest.TestCase):
    """Checks added after the robustness tests found unflagged errors (R4, R5, R6)."""

    @classmethod
    def setUpClass(cls):
        cls.base = ce.load_document("HAS_2026")
        cls.gold = json.loads((ce.HERE / "gold" / "HAS_2026_gold.json").read_text())["fields"]
        cls.docs = {sc["id"]: rb.scenario_document(cls.base, sc) for sc in rb.SCENARIOS}

    def proposal(self, doc):
        return {"source_key": "HAS_2026", "document_sha256": doc.sha256, "fields": self.gold}

    def test_clean_agreement_has_no_conflicts_or_amendment(self):
        self.assertFalse(self.base.covenant_section_amended())
        for name, g in self.gold.items():
            self.assertEqual(ce.verify_field(self.base, name, g)["status"], "verified", name)

    def test_duplicate_table_row_is_flagged(self):
        doc = self.docs["R5_conflicting_table_rows"]
        result = ce.verify_field(doc, "max_net_leverage_sep", self.gold["max_net_leverage_sep"])
        self.assertEqual(result["status"], "failed")
        self.assertIn("different value", result["reasons"][0])

    def test_amendment_to_covenant_section_is_flagged(self):
        doc = self.docs["R4_later_amendment"]
        self.assertTrue(doc.covenant_section_amended())
        result = ce.verify_field(doc, "max_net_leverage_sep", self.gold["max_net_leverage_sep"])
        self.assertEqual(result["status"], "failed")
        # Fields outside the amended section are unaffected.
        self.assertEqual(ce.verify_field(doc, "maturity_date", self.gold["maturity_date"])["status"], "verified")

    def test_wrong_borrower_document_is_rejected(self):
        doc = self.docs["R6_wrong_agreement"]
        with self.assertRaises(ValueError):
            ce.verify_proposal(doc, self.proposal(doc))

    def test_original_checks_context_restores_old_behaviour(self):
        doc = self.docs["R5_conflicting_table_rows"]
        with rb.original_checks():
            status = ce.verify_field(doc, "max_net_leverage_sep", self.gold["max_net_leverage_sep"])["status"]
        self.assertEqual(status, "verified")

    def test_missing_section_scenario_removes_covenants_from_retrieval(self):
        doc = self.docs["R1_missing_covenant_section"]
        self.assertNotIn("Financial Covenants", [p["label"] for p in doc.retrieve()])


if __name__ == "__main__":
    unittest.main()
