import json
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from buildcheck import gate, review, zoning
from buildcheck.provenance import SOURCES_PATH
from buildcheck.ruleset import RULES_DIR
from tests.test_engine import run

NOW = datetime(2026, 12, 5, 23, 0, tzinfo=timezone.utc)


class Tmp(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.reviews = self.dir / "reviews.jsonl"
        self.addCleanup(shutil.rmtree, self.dir)

    def write_report(self, name, addr="96 Olde Field Rd", town="Newton"):
        p = self.dir / f"{name}.json"
        p.write_text(json.dumps(run(addr, town)))
        return p

    def approve(self, path):
        return review.record(path, self.reviews, rerender=False, reviewer="R", minutes=12,
                             checked=review.CHECK_IDS, decision="approved", now=NOW)


class GateFailsClosed(Tmp):
    def test_current_configuration_blocks_everything(self):
        for town in ("Newton", "Cambridge"):
            g = gate.check_release(town, reviews_path=self.reviews)
            self.assertFalse(g.allowed, town)
            self.assertTrue(any("not approved for release" in r for r in g.reasons))
            self.assertTrue(any("sample reports approved" in r for r in g.reasons))
        newton = gate.check_release("Newton", reviews_path=self.reviews)
        self.assertTrue(any("City of Newton Zoning" in r and "'pending'" in r for r in newton.reasons))
        cam = gate.check_release("Cambridge", reviews_path=self.reviews)
        self.assertFalse(any(c["name"].startswith("source:") and not c["passed"] for c in cam.checks))

    def test_unsupported_and_excluded(self):
        for town in ("Boston", "Somerville", "", "Chestnut Hill"):
            g = gate.check_release(town, reviews_path=self.reviews)
            self.assertFalse(g.allowed)
            self.assertEqual(g.checks[0]["name"], "jurisdiction")

    def _fully_configured(self, newton_reuse="verified"):
        """Copy config into a temp dir and mark everything approved/verified."""
        src = json.loads(SOURCES_PATH.read_text())
        for s in src:
            if s["id"] == "newton_zoning":
                s["commercial_reuse"] = newton_reuse
        sp = self.dir / "sources.json"
        sp.write_text(json.dumps(src))
        rd = self.dir / "rules"
        shutil.copytree(RULES_DIR, rd)
        for name in ("ma_state.json", "newton.json"):
            rs = json.loads((rd / name).read_text())
            rs.update(status="approved", approved_for_release=True)
            rs["verification"].update(reviewed_by="Test Reviewer", reviewed_at="2026-12-05")
            (rd / name).write_text(json.dumps(rs))
        return sp, rd

    def test_allows_only_when_every_check_passes(self):
        sp, rd = self._fully_configured()
        g = gate.check_release("Newton", sp, rd, self.reviews)
        self.assertFalse(g.allowed)  # no approved samples yet
        for i, (addr, town) in enumerate([("96 Olde Field Rd", "Newton"), ("22 Lake Ave", "Newton"),
                                          ("90 Gore St", "Cambridge")]):
            self.approve(self.write_report(f"r{i}", addr, town))
        self.assertEqual(len(review.approved_report_ids(self.reviews)), 3)
        g = gate.check_release("Newton", sp, rd, self.reviews)
        self.assertTrue(g.allowed, g.reasons)
        # Cambridge still blocked: its municipal ruleset is not configured.
        self.assertFalse(gate.check_release("Cambridge", sp, rd, self.reviews).allowed)

    def test_unverified_source_blocks(self):
        sp, rd = self._fully_configured(newton_reuse="pending")
        g = gate.check_release("Newton", sp, rd, self.reviews)
        self.assertFalse(g.allowed)
        self.assertTrue(any("newton" in c["name"] and not c["passed"] for c in g.checks))

    def test_config_error_fails_closed(self):
        bad = self.dir / "sources.json"
        bad.write_text("{not json")
        g = gate.check_release("Newton", bad, reviews_path=self.reviews)
        self.assertFalse(g.allowed)
        self.assertEqual(g.checks[-1]["name"], "gate_error")

    def test_required_sources_cover_adapter_layers(self):
        used_n = {s.source_id for s in zoning.NEWTON_OVERLAYS + zoning.STATEWIDE_OVERLAYS} | {"newton_zoning"}
        used_c = {s.source_id for s in zoning.CAMBRIDGE_OVERLAYS + zoning.STATEWIDE_OVERLAYS} | {"cambridge_zoning"}
        self.assertTrue(used_n <= set(gate.required_sources("NEWTON")))
        self.assertTrue(used_c <= set(gate.required_sources("CAMBRIDGE")))


class Reviews(Tmp):
    def test_record_changes_requested_with_unresolved(self):
        p = self.write_report("a")
        rev = review.record(p, self.reviews, rerender=False, reviewer="R", minutes=18,
                            checked=["parcel_match", "zoning"], decision="changes_requested",
                            corrections=["FEMA wording"], unresolved=["Sec. 6.7.1 conditions"], now=NOW)
        self.assertFalse(rev["within_target"])
        self.assertEqual(rev["checklist"]["rules"], False)
        stored = json.loads(p.read_text())["review"]
        self.assertEqual((stored["status"], stored["minutes"]), ("changes_requested", 18))
        s = review.summary(self.reviews)
        self.assertEqual((s["reviews"], s["approved_reports"], s["corrections"], s["over_target"]), (1, 0, 1, 1))
        self.assertEqual(s["open_unresolved"], ["Sec. 6.7.1 conditions"])

    def test_approval_rules(self):
        p = self.write_report("b")
        with self.assertRaisesRegex(review.ReviewError, "not confirmed"):
            review.record(p, self.reviews, rerender=False, reviewer="R", minutes=10, checked=["zoning"],
                          decision="approved")
        with self.assertRaisesRegex(review.ReviewError, "unresolved"):
            review.record(p, self.reviews, rerender=False, reviewer="R", minutes=10, checked=review.CHECK_IDS,
                          decision="approved", unresolved=["x"])
        bad = self.write_report("c", "33 Schol St")  # not_found report
        with self.assertRaisesRegex(review.ReviewError, "status not_found"):
            self.approve(bad)
        for kw in ({"reviewer": " "}, {"minutes": 0}, {"minutes": True}, {"checked": ["nope"]}):
            args = dict(reviewer="R", minutes=10, checked=[], decision="changes_requested") | kw
            with self.assertRaises(review.ReviewError):
                review.record(p, self.reviews, rerender=False, **args)
        self.assertFalse(self.reviews.exists())  # nothing written on failures
        self.approve(p)
        self.assertEqual(len(review.approved_report_ids(self.reviews)), 1)

    def test_latest_review_wins(self):
        p = self.write_report("d")
        self.approve(p)
        review.record(p, self.reviews, rerender=False, reviewer="R2", minutes=5, checked=[],
                      decision="changes_requested", unresolved=["found error"])
        self.assertEqual(review.approved_report_ids(self.reviews), set())

    def test_rerender_shows_review(self):
        p = self.write_report("e")
        review.record(p, self.reviews, reviewer="Rev", minutes=9, checked=review.CHECK_IDS, decision="approved")
        html = p.with_suffix(".html").read_text()
        self.assertIn("Reviewed by Rev", html)
        # The reviewer checklist is an internal record kept in the JSON, not shown to the customer.
        self.assertNotIn("☑", html)
        self.assertEqual(json.loads(p.read_text())["review"]["reviewer"], "Rev")


if __name__ == "__main__":
    unittest.main()
