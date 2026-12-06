import copy
import json
import unittest

from buildcheck import interpret as it
from buildcheck.report import render_html
from tests.test_engine import run

CASES = [
    ("96 Olde Field Rd", "Newton", "detached", 1400, 3000, "architect_plans"),
    ("22 Lake Ave", "Newton", "internal", 600),
    ("90 Gore St", "Cambridge", "attached", 700, 2000, "owner_measured"),
    ("7 Springfield St", "Cambridge"),
    ("246 Walnut St", "Newton"),
    ("102 Gore St", "Cambridge"),
]


def ids(ev, kind):
    return [i["id"] for i in ev["items"] if i["kind"] == kind]


class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run(*CASES[0])
        cls.ev = it.build_evidence(cls.report)
        cls.good = it.TemplateProvider().generate(cls.ev)

    def errs(self, mutate):
        out = copy.deepcopy(self.good)
        mutate(out)
        return it.validate(out, self.ev)


class Evidence(Fixture):
    def test_ids_unique_and_numbers_extracted(self):
        all_ids = [i["id"] for i in self.ev["items"]]
        self.assertEqual(len(all_ids), len(set(all_ids)))
        q = self.ev["items"][0]
        self.assertEqual(q["kind"], "input")
        self.assertIn("1400", q["numbers"])
        p1 = next(i for i in self.ev["items"] if i.get("pathway_id") == "MA-PROTECTED-USE")
        self.assertIn("900", p1["numbers"])
        self.assertIn("Determination: not determined", p1["text"])

    def test_evidence_is_deterministic(self):
        self.assertEqual(it.build_evidence(self.report)["sha256"], self.ev["sha256"])

    def test_no_owner_fields_in_evidence(self):
        blob = json.dumps(self.ev).lower()
        for k in ("owner1", "own_name", "owner_name", "own_addr", "mailing"):
            self.assertNotIn(k, blob)


class TemplateOutput(unittest.TestCase):
    def test_template_valid_for_every_fixture(self):
        for case in CASES:
            r = run(*case)
            res = r["interpretation"]
            self.assertEqual((res["provider"], res["status"]), ("template", "ok"), case)
            self.assertEqual(it.validate(res["output"], it.build_evidence(r)), [], case)

    def test_size_points_say_comparison_only(self):
        r = run(*CASES[0])
        out = r["interpretation"]["output"]["summary_points"]
        pts = [p["text"] for p in out if "size figure" in p["text"]]
        self.assertEqual(len(pts), 2)  # state and Newton standard; both shown pathways
        self.assertTrue(all("no determination has been made" in t for t in pts))
        # Pathways with unreconciled qualifying conditions get no numerical comparison at all.
        held = [p["text"] for p in out if "no size comparison is made" in p["text"]]
        self.assertEqual(len(held), 2)
        self.assertFalse(any("1,500" in t or "1,200" in t for t in held))

    def test_not_found_has_no_interpretation(self):
        self.assertIsNone(run("33 Schol St", "Newton")["interpretation"])

    def test_kept_in_json_not_customer_report(self):
        r = run(*CASES[1])
        self.assertEqual(r["interpretation"]["status"], "ok")  # audit trail in the JSON report
        html = render_html(r)
        self.assertNotIn("Questions to ask the municipality", html)  # customer report uses the presentation layer
        self.assertIn("Most important finding", html)


class Validator(Fixture):
    def test_good_output_passes(self):
        self.assertEqual(it.validate(self.good, self.ev), [])

    def test_shape_errors(self):
        self.assertEqual(it.validate("text", self.ev), ["output is not a JSON object"])
        self.assertTrue(self.errs(lambda o: o.update(extra=[])))
        self.assertTrue(self.errs(lambda o: o.pop("caveats")))
        self.assertTrue(self.errs(lambda o: o.update(summary_points=[])))
        self.assertTrue(self.errs(lambda o: o["caveats"].append({"text": "x", "cites": ["M1"], "conf": 1})))
        self.assertTrue(self.errs(lambda o: o["caveats"].append({"text": "x" * 600, "cites": ["M1"]})))

    def test_uncited_or_unknown_citation(self):
        e = self.errs(lambda o: o["caveats"].append({"text": "Something.", "cites": []}))
        self.assertTrue(any("no citations" in x for x in e))
        e = self.errs(lambda o: o["caveats"].append({"text": "Something.", "cites": ["Z9"]}))
        self.assertTrue(any("unknown evidence ids" in x for x in e))

    def test_invented_number(self):
        q = ids(self.ev, "input")[0]
        e = self.errs(lambda o: o["summary_points"].append({"text": "The lot is 25,000 sq ft.", "cites": [q]}))
        self.assertTrue(any("25000" in x for x in e))

    def test_number_must_be_in_cited_item_not_elsewhere(self):
        # 900 appears in the state pathway, but not in the cited missing-info item.
        m = ids(self.ev, "missing")[0]
        e = self.errs(lambda o: o["caveats"].append({"text": "Threshold is 900 sq ft.", "cites": [m]}))
        self.assertTrue(any("900" in x for x in e))

    def test_uncited_requirement(self):
        f = ids(self.ev, "fact")[0]
        e = self.errs(lambda o: o["summary_points"].append(
            {"text": "Two off-street parking spaces are required.", "cites": [f]}))
        self.assertTrue(any("requirement-like" in x for x in e))
        r = ids(self.ev, "rule")[0]
        self.assertEqual(self.errs(lambda o: o["summary_points"].append(
            {"text": "A review of district classification is required.", "cites": [r]})), [])

    def test_eligibility_and_outcome_language(self):
        p = ids(self.ev, "pathway")[0]
        for text in ("This property is eligible for an ADU.", "The ADU would be approved.",
                     "This project qualifies for the state pathway.", "You can build a detached ADU.",
                     "ADUs are allowed by right here.", "The design is compliant.", "There are no issues.",
                     "Approval is guaranteed.", "It is likely to be approved."):
            e = self.errs(lambda o, t=text: o["summary_points"].append({"text": t, "cites": [p]}))
            self.assertTrue(e, text)

    def test_url_rejected(self):
        p = ids(self.ev, "pathway")[0]
        e = self.errs(lambda o: o["caveats"].append({"text": "See https://example.com.", "cites": [p]}))
        self.assertTrue(any("URL" in x for x in e))


class Providers(Fixture):
    def test_callable_provider_valid_output_used(self):
        seen = {}

        def backend(request):
            seen.update(request)
            m = ids(request["evidence"], "missing")[0]
            p = ids(request["evidence"], "pathway")[0]
            return json.dumps({"summary_points": [{"text": "The state pathway size comparison was run; no "
                                                           "determination has been made.", "cites": [p]}],
                               "questions_for_municipality": [],
                               "caveats": [{"text": "Accessory structures and setbacks are not in the data used.",
                                            "cites": [m]}]})

        res = it.interpret(self.report, it.CallableProvider(backend, "fake-llm"))
        self.assertEqual((res["provider"], res["status"]), ("fake-llm", "ok"))
        self.assertEqual(set(seen), {"instructions", "output_schema", "evidence"})
        self.assertNotIn("query_url", json.dumps(seen["evidence"]))  # provider never gets URLs to fetch

    def test_invalid_output_falls_back_to_template(self):
        bad = it.CallableProvider(lambda req: {"summary_points": [{"text": "Eligible! Build up to 2,000 sq ft.",
                                                                   "cites": ["F1"]}],
                                               "questions_for_municipality": [], "caveats": []}, "fake-llm")
        res = it.interpret(self.report, bad)
        self.assertEqual((res["provider"], res["status"], res["attempted_provider"]),
                         ("template", "fallback", "fake-llm"))
        self.assertEqual(res["output"], self.good)
        joined = " ".join(res["errors"])
        self.assertIn("eligibility", joined)
        self.assertIn("2000", joined)

    def test_provider_exception_and_bad_json_fall_back(self):
        def boom(req):
            raise TimeoutError("no network")

        for p in (it.CallableProvider(boom), it.CallableProvider(lambda req: "not json {")):
            res = it.interpret(self.report, p)
            self.assertEqual(res["status"], "fallback")
            self.assertTrue(res["errors"][0].startswith("provider error"))

    def test_schema_matches_limits(self):
        for k, (lo, hi) in it.LIMITS.items():
            self.assertEqual((it.OUTPUT_SCHEMA["properties"][k]["minItems"],
                              it.OUTPUT_SCHEMA["properties"][k]["maxItems"]), (lo, hi))
        self.assertFalse(it.OUTPUT_SCHEMA["additionalProperties"])


if __name__ == "__main__":
    unittest.main()
