import copy
import unittest

from buildcheck import ruleset
from tests.test_engine import run


def pw(r, pid):
    return next(p for p in r["pathways"] if p["pathway_id"] == pid)


def cond(p, cid):
    return next(c for c in p["conditions"] if c["id"] == cid)


class Schema(unittest.TestCase):
    def test_shipped_rulesets_valid(self):
        for j in ("MA", "NEWTON", "CAMBRIDGE"):
            self.assertIsNotNone(ruleset.load(j))
        self.assertIsNone(ruleset.load("SOMERVILLE"))

    def test_none_approved_yet(self):
        for j in ("MA", "NEWTON", "CAMBRIDGE"):
            rs = ruleset.load(j)
            self.assertFalse(rs["approved_for_release"])
            self.assertNotEqual(rs["status"], "approved")

    def test_cambridge_not_configured(self):
        rs = ruleset.load("CAMBRIDGE")
        self.assertEqual(rs["status"], "not_configured")
        self.assertEqual(rs["pathways"], [])

    def _bad(self, mutate, msg):
        rs = copy.deepcopy(ruleset.load("NEWTON"))
        mutate(rs)
        with self.assertRaisesRegex(ruleset.RulesetError, msg):
            ruleset.validate(rs)

    def test_rejects_uncited_condition(self):
        self._bad(lambda rs: rs["pathways"][0]["conditions"][0].update(citation="NOPE"), "uncited")

    def test_rejects_unknown_source(self):
        self._bad(lambda rs: rs["citations"][0].update(source_id="made_up"), "unknown source")

    def test_rejects_release_without_approval(self):
        self._bad(lambda rs: rs.update(approved_for_release=True), "requires status 'approved'")

    def test_approval_needs_reviewer(self):
        self._bad(lambda rs: rs.update(status="approved"), "reviewed_by")

    def test_rejects_unknown_evaluator(self):
        self._bad(lambda rs: rs["pathways"][0]["conditions"][0].update(evaluator="magic"), "unknown evaluator")

    def test_lesser_of_needs_pct(self):
        self._bad(lambda rs: rs["pathways"][0]["size_limit"].update(max_pct_principal_gfa=None), "max_pct")

    def test_schema_version(self):
        for j in ("MA", "NEWTON", "CAMBRIDGE"):
            self.assertEqual(ruleset.load(j)["schema_version"], "1.1")

    def test_not_encoded_requires_suppression(self):
        def m(rs):
            p = next(x for x in rs["pathways"] if x["id"] == "NEWTON-CONDITIONAL-1200")
            p["customer_display"] = "full"
        self._bad(m, "must be suppressed")

    def test_suppressed_needs_reason(self):
        def m(rs):
            p = next(x for x in rs["pathways"] if x["id"] == "NEWTON-CONDITIONAL-1200")
            p["suppression_reason"] = ""
        self._bad(m, "suppression_reason")

    def test_exception_kind_required(self):
        rs = copy.deepcopy(ruleset.load("MA"))
        rs["pathways"][0]["exceptions"][0].pop("kind")
        with self.assertRaisesRegex(ruleset.RulesetError, "needs kind"):
            ruleset.validate(rs)

    def test_findings_need_provenance(self):
        rs = copy.deepcopy(ruleset.load("MA"))
        rs["findings"][0]["provenance"] = ""
        with self.assertRaisesRegex(ruleset.RulesetError, "provenance"):
            ruleset.validate(rs)


class ResearchFindings(unittest.TestCase):
    def test_state_regulation_date_and_findings(self):
        rs = ruleset.load("MA")
        self.assertEqual(rs["regulation_date"], "2025-01-31")
        self.assertEqual({f["id"] for f in rs["findings"]},
                         {"regulation_date", "sfrzd_definition", "flood_not_self_executing"})
        self.assertTrue(all("not professional approval" in f["provenance"] for f in rs["findings"]))
        exc = rs["pathways"][0]["exceptions"][0]
        self.assertEqual(exc["kind"], "mapped_exposure_only")
        self.assertIn("does not by itself establish", exc["text"])

    def test_newton_conditional_has_50pct_and_is_suppressed(self):
        rs = ruleset.load("NEWTON")
        c = next(p for p in rs["pathways"] if p["id"] == "NEWTON-CONDITIONAL-1200")
        self.assertEqual(c["size_limit"]["type"], "lesser_of")
        self.assertEqual((c["size_limit"]["max_sqft"], c["size_limit"]["max_pct_principal_gfa"]), (1200, 50))
        self.assertEqual(c["customer_display"], "suppressed")
        self.assertEqual(next(p for p in rs["pathways"] if p["id"] == "NEWTON-SP-1500")["customer_display"],
                         "suppressed")
        self.assertEqual(next(p for p in rs["pathways"] if p["id"] == "NEWTON-STANDARD")["customer_display"], "full")
        self.assertIn("conditional_existing_structure", {f["id"] for f in rs["findings"]})


class NewtonPathways(unittest.TestCase):
    def test_standard_pathway_more_permissive_than_state(self):
        # 2,400 sq ft regulatory GFA: state limit 900, Newton standard limit min(1000, 1200) = 1000.
        r = run("96 Olde Field Rd", "Newton", "attached", 950, 2400, "architect_plans")
        self.assertEqual(r["screening"]["size_screen"], "above_state_size_threshold")
        state = pw(r, "MA-PROTECTED-USE")
        self.assertEqual((state["size"]["limit_sqft"], state["size"]["result"]), (900, "above"))
        std = pw(r, "NEWTON-STANDARD")
        self.assertEqual((std["size"]["limit_sqft"], std["size"]["result"]), (1000, "within"))
        self.assertIn("LOCAL_PATHWAY_SIZE_NEWTON-STANDARD", {i["code"] for i in r["issues"]})
        self.assertTrue(all(p["determination"] == "not_determined" for p in r["pathways"]))

    def test_half_gfa_binds_below_1000(self):
        std = pw(run("96 Olde Field Rd", "Newton", "attached", 800, 1500, "owner_measured"), "NEWTON-STANDARD")
        self.assertEqual((std["size"]["limit_sqft"], std["size"]["result"]), (750, "above"))

    def test_conditional_1200_internal_and_detached_only(self):
        for ptype, covered in (("internal", True), ("detached", True), ("attached", False)):
            p = pw(run("96 Olde Field Rd", "Newton", ptype, 1150, 3000, "architect_plans"), "NEWTON-CONDITIONAL-1200")
            self.assertEqual(p["project_type_covered"], covered, ptype)
            # Suppressed: no numerical comparison is made until qualifying conditions are reconciled.
            self.assertEqual((p["size"]["limit_sqft"], p["size"]["result"]), (None, "not_compared"))
            self.assertEqual(p["customer_display"], "suppressed")
            self.assertTrue(p["suppression_reason"])
            self.assertEqual(cond(p, "qualifying_conditions")["status"], "not_evaluated")

    def test_special_permit_1500_detached_only(self):
        r = run("96 Olde Field Rd", "Newton", "detached", 1400, 3000, "architect_plans")
        sp = pw(r, "NEWTON-SP-1500")
        self.assertTrue(sp["project_type_covered"])
        self.assertEqual(sp["size"]["result"], "not_compared")
        self.assertIn("Special permit", sp["review"])
        self.assertEqual(pw(r, "NEWTON-CONDITIONAL-1200")["size"]["result"], "not_compared")
        self.assertFalse(pw(run("96 Olde Field Rd", "Newton", "internal", 1400), "NEWTON-SP-1500")["project_type_covered"])

    def test_above_all_pathways(self):
        r = run("96 Olde Field Rd", "Newton", "detached", 1600, 4000, "architect_plans")
        shown = [p for p in r["pathways"] if p["customer_display"] == "full"]
        self.assertEqual({p["pathway_id"] for p in shown}, {"MA-PROTECTED-USE", "NEWTON-STANDARD"})
        self.assertTrue(all(p["size"]["result"] == "above" for p in shown))
        self.assertTrue(all(p["size"]["result"] == "not_compared" for p in r["pathways"] if p not in shown))
        self.assertFalse(any(i["code"].startswith("LOCAL_PATHWAY_SIZE") for i in r["issues"]))

    def test_missing_gfa_leaves_share_based_limits_unknown(self):
        r = run("96 Olde Field Rd", "Newton", "detached", 700)
        for pid in ("MA-PROTECTED-USE", "NEWTON-STANDARD"):
            self.assertEqual(pw(r, pid)["size"]["result"], "unknown", pid)
            self.assertIsNone(pw(r, pid)["size"]["limit_sqft"])
        self.assertEqual(cond(pw(r, "MA-PROTECTED-USE"), "regulatory_gfa")["status"], "unknown")
        # Suppressed pathways are never compared, even against their absolute cap.
        c = pw(r, "NEWTON-CONDITIONAL-1200")["size"]
        self.assertEqual((c["result"], c["limit_sqft"]), ("not_compared", None))

    def test_assessor_gfa_is_indicative_only(self):
        std = pw(run("22 Lake Ave", "Newton", "internal", 600, 2364, "assessor_record"), "NEWTON-STANDARD")
        self.assertEqual(std["size"]["result"], "unknown")
        self.assertEqual(std["size"]["indicative_result"], "within")

    def test_lawful_occupancy_unknown(self):
        r = run("96 Olde Field Rd", "Newton", "detached", 700, 2000, "owner_measured")
        for pid in ("NEWTON-STANDARD", "NEWTON-CONDITIONAL-1200", "NEWTON-SP-1500"):
            self.assertEqual(cond(pw(r, pid), "lawful_occupancy")["status"], "unknown", pid)

    def test_historic_district_triggers_condition(self):
        r = run("22 Lake Ave", "Newton", "internal", 600)
        c = cond(pw(r, "NEWTON-STANDARD"), "historic_structure")
        self.assertEqual(c["status"], "triggered")
        self.assertIn("Auburndale", c["detail"])
        # Outside a mapped district the structure's own historic status is still unknown, not "clear".
        c2 = cond(pw(run("96 Olde Field Rd", "Newton"), "NEWTON-STANDARD"), "historic_structure")
        self.assertEqual(c2["status"], "unknown")

    def test_floodplain_triggers_state_exception(self):
        r = run("96 Olde Field Rd", "Newton", "detached", 700)
        e = next(x for x in pw(r, "MA-PROTECTED-USE")["exceptions"] if x["id"] == "flood_aquifer_special_permit")
        # Mapped exposure only: a FEMA intersection does not establish that a special permit is required.
        self.assertEqual((e["status"], e["kind"]), ("mapped_exposure", "mapped_exposure_only"))
        self.assertIn("AE", e["detail"])
        self.assertIn("has not been verified", e["detail"])
        self.assertTrue(any("FEMA Flood Insurance Rate Map" in s for s in r["next_steps"]))
        e2 = next(x for x in pw(run("22 Lake Ave", "Newton"), "MA-PROTECTED-USE")["exceptions"])
        self.assertEqual(e2["status"], "not_mapped_in_published_data")

    def test_newton_requirements_cited(self):
        r = run("96 Olde Field Rd", "Newton")
        newton = next(rs for rs in r["rulesets"] if rs["ruleset_id"] == "NEWTON-ADU")
        self.assertEqual({q["id"] for q in newton["requirements"]},
                         {"no_additional_parking", "short_term_rental_restricted", "other_standards"})
        self.assertIn("newton_zo_671", r["sources"])


class CambridgeRules(unittest.TestCase):
    def test_only_state_pathway_and_flagged(self):
        r = run("90 Gore St", "Cambridge", "attached", 700)
        self.assertEqual([p["pathway_id"] for p in r["pathways"]], ["MA-PROTECTED-USE"])
        self.assertIn("LOCAL_RULES_NOT_CONFIGURED", {i["code"] for i in r["issues"]})


if __name__ == "__main__":
    unittest.main()
