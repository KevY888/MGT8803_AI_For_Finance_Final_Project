"""Tests for synthetic compliance-certificate checks."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

import certificate_check as cc
import covenant_extraction as ce
import covenant_testing as ct

GOLD = json.loads((Path(__file__).parent / "gold" / "HAS_2026_gold.json").read_text())


class CertificateChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = ce.load_document("HAS_2026")
        proposal = {"source_key": "HAS_2026", "document_sha256": cls.doc.sha256, "proposer": "offline-reference",
                    "fields": copy.deepcopy(GOLD["fields"])}
        verified = ce.verify_proposal(cls.doc, proposal)
        cls.terms = ce.authorize(cls.doc, verified, {n: {"action": "approve"} for n in ce.FIELDS}, "Test Analyst")
        cls.tmp = tempfile.TemporaryDirectory()
        path = Path(cls.tmp.name) / "terms.json"
        path.write_text(json.dumps(cls.terms))
        cls.refs = ct.evaluate_approved(path, cls.doc)
        cls.ref = cls.refs.iloc[2]
        cls.cases, cls.frame, cls.by_type, cls.summary = cc.evaluate(cls.refs, cls.terms)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def clean(self):
        return cc.clean_certificate(self.ref, self.terms, "test")

    def codes(self, cert):
        return {f["code"] for f in cc.check_certificate(cert, self.ref, self.terms)}

    def test_clean_certificate_passes(self):
        self.assertEqual(self.codes(self.clean()), set())

    def test_every_certificate_is_marked_synthetic(self):
        self.assertTrue(all(c["certificate"]["synthetic"] for c in self.cases))

    def test_dataset_shape(self):
        self.assertEqual(len(self.frame), 144)
        self.assertEqual(int(self.frame.label.sum()), 72)

    def test_dataset_is_reproducible(self):
        again = cc.build_dataset(self.refs, self.terms)
        self.assertEqual(json.dumps(again), json.dumps(cc.build_dataset(self.refs, self.terms)))

    def test_cash_cap_rule(self):
        cert = self.clean()
        cert["cash_netted"] = cert["cash_total"]
        cc.finalize(cert, self.terms)
        self.assertIn("cash_cap", self.codes(cert))

    def test_clause_v_caps_and_support(self):
        cert = self.clean()
        cert.update(clause_v_addbacks=260e6, clause_v_cumulative=260e6, clause_v_support=True)
        cc.finalize(cert, self.terms)
        self.assertIn("clause_v_ltm", self.codes(cert))
        cert.update(clause_v_addbacks=240e6, clause_v_cumulative=410e6)
        cc.finalize(cert, self.terms)
        self.assertIn("clause_v_term", self.codes(cert))
        cert.update(clause_v_addbacks=20e6, clause_v_cumulative=20e6, clause_v_support=False)
        cc.finalize(cert, self.terms)
        self.assertIn("clause_v_support", self.codes(cert))

    def test_step_up_needs_notice(self):
        cert = self.clean()
        cert["leverage_limit_used"] = 4.25
        cc.finalize(cert, self.terms)
        self.assertIn("covenant_limit", self.codes(cert))

    def test_arithmetic_error(self):
        cert = self.clean()
        cert["leverage"] -= 0.2
        self.assertIn("leverage_math", self.codes(cert))

    def test_wrong_period(self):
        cert = self.clean()
        cert["period_end"] = "2026-06-28"
        self.assertIn("period", self.codes(cert))

    def test_all_detectable_errors_are_caught(self):
        detectable = self.frame[self.frame.group == "detectable"]
        self.assertTrue(detectable.full_check.all(), detectable[~detectable.full_check].case_type.tolist())

    def test_blind_spots_are_not_claimed_as_caught(self):
        blind = self.frame[self.frame.group == "blind_spot"]
        self.assertEqual(int(blind.full_check.sum()), 0)

    def test_clean_variants_do_not_alarm(self):
        clean = self.frame[self.frame.label == 0]
        self.assertEqual(clean[clean.full_check].finding_codes.tolist(), [])

    def test_demo_case_reveals_breach(self):
        demo = cc.demo_case(self.refs, self.terms)
        self.assertTrue(demo["synthetic"])
        self.assertEqual(demo["stated_status"], "Compliant")
        self.assertEqual(demo["lender_view"]["status"], "Breach")
        self.assertIn("tie_debt", {f["code"] for f in demo["findings"]})


if __name__ == "__main__":
    unittest.main(verbosity=2)
