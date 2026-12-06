"""Customer-facing report: plain language, property-specific emphasis, no internal identifiers, no eligibility claims.

Replays the recorded responses used by the engine tests (tests/fixtures/http).
"""
import re
import unittest

from buildcheck import presentation
from buildcheck.report import render_html
from tests.test_engine import codes, run

SAMPLES = {
    "flood": ("96 Olde Field Rd", "Newton", "detached", 750, None, None),
    "historic": ("22 Lake Ave", "Newton", "internal", 600, 2364, "assessor_record"),
    "cambridge": ("90 Gore St", "Cambridge", "attached", 900, 2954, "assessor_record"),
}
_CACHE = {}


def sample(key):
    if key not in _CACHE:
        r = run(*SAMPLES[key])
        _CACHE[key] = (r, presentation.build(r), render_html(r))
    return _CACHE[key]


def customer_text(html):
    """Visible text of the customer pages: drops markup and the technical appendix."""
    body = html.split('<section class="page appendix"')[0]
    body = re.sub(r"<style.*?</style>|<svg.*?</svg>", " ", body, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))


INTERNAL = ["MA-STATE-ADU", "NEWTON-ADU", "NEWTON-STANDARD", "NEWTON-CONDITIONAL", "NEWTON-SP-1500",
            "MA-PROTECTED-USE", "source_supported_unreconciled", "needs_review", "not_compared", "mapped_exposure",
            "not_evaluated", "not_encoded", "Reviewer must", "evaluator", "RULESET_UNRECONCILED", "LOT_AREA_DISCREPANCY",
            "ADDRESS_UNIT_DESIGNATION", "LOCAL_RULES_NOT_CONFIGURED", "DISTRICT_CLASSIFICATION", "ZONING_VINTAGE",
            "GFA_FROM_ASSESSOR", "approved_for_release", "provenance"]
ELIGIBILITY = ["is eligible", "will be approved", "you can build", "qualifies for", "is allowed by right",
               "permitted by right", "guaranteed", "constraint-free", "free of constraints"]


class NoInternalsOrDeterminations(unittest.TestCase):
    def test_whole_html_has_no_internal_ids_or_statuses(self):
        for key in SAMPLES:
            html = sample(key)[2]
            text = re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>", " ", html, flags=re.S))
            for bad in INTERNAL:
                self.assertNotIn(bad, text, f"{key}: {bad}")
            # Raw empty values never leak ("None mapped" is the deliberate wording for an empty layer).
            self.assertNotRegex(text, r"\bNone\b(?! mapped)|\bnull\b|\bundefined\b|\bnan\b", key)

    def test_no_eligibility_language(self):
        for key in SAMPLES:
            text = re.sub(r"<[^>]+>", " ", sample(key)[2]).lower()
            for bad in ELIGIBILITY:
                self.assertNotIn(bad, text, f"{key}: {bad}")

    def test_disclaimer_and_review_status_on_page_one(self):
        for key in SAMPLES:
            p1 = sample(key)[2].split('class="page"')[1]
            self.assertIn("not yet professionally reviewed", p1)
            self.assertIn("does not determine whether an ADU is allowed", p1)

    def test_four_core_pages_then_appendix(self):
        html = sample("flood")[2]
        core = html.split('<section class="page appendix"')[0]
        self.assertEqual(core.count('<section class="page'), 4)


class Headlines(unittest.TestCase):
    def test_flood_property_leads_with_flood(self):
        r, v, html = sample("flood")
        self.assertEqual(v["headline"]["tone"], "flood")
        self.assertIn("floodway", v["headline"]["title"].lower())
        text = customer_text(html)
        self.assertIn("88.72%", text)
        self.assertIn("11.28%", text)
        self.assertIn("not a building footprint", text.lower())
        # Neither a prohibition nor a mandatory permit is asserted.
        low = text.lower()
        for bad in ["is prohibited", "cannot build", "special permit is required", "must obtain a special permit"]:
            self.assertNotIn(bad, low)

    def test_historic_property_leads_with_lhd(self):
        r, v, html = sample("historic")
        self.assertEqual(v["headline"]["tone"], "historic")
        self.assertIn("Auburndale", v["headline"]["title"])
        self.assertIn("exterior", v["headline"]["why"].lower())

    def test_lot_area_discrepancy_is_surfaced_without_choosing(self):
        r, v, html = sample("historic")
        self.assertIn("LOT_AREA_DISCREPANCY", codes(r))
        self.assertTrue(v["lot"]["flagged"])
        self.assertIsNotNone(v["lot"]["assessor"])
        self.assertIsNotNone(v["lot"]["mapped"])
        text = customer_text(html)
        self.assertTrue(any("lot area" in u.lower() for u in v["lists"]["unresolved"]))
        self.assertIn("8.4%", text)

    def test_cambridge_not_presented_as_constraint_free(self):
        r, v, html = sample("cambridge")
        self.assertEqual(v["headline"]["tone"], "incomplete")
        text = customer_text(html).lower()
        self.assertIn("not yet covered", text)
        self.assertIn("does not establish that no constraint applies", text)
        self.assertIn("ADDRESS_UNIT_DESIGNATION", codes(r))


class Requirements(unittest.TestCase):
    def test_suppressed_pathways_show_no_size_comparison(self):
        r, v, html = sample("flood")
        sup = v["requirements"]["suppressed"]
        self.assertEqual(len(sup), 2)
        text = customer_text(html)
        for row in v["requirements"]["rows"]:
            self.assertNotIn("1,200", row.get("limit", "") or "")
            self.assertNotIn("1,500", row.get("limit", "") or "")
        self.assertIn("not yet been reconciled", text)

    def test_three_prioritized_next_steps(self):
        for key in SAMPLES:
            v = sample(key)[1]
            self.assertEqual(len(v["next_steps"]), 3, key)


class SiteMap(unittest.TestCase):
    def test_map_svg_legend_attribution(self):
        for key in SAMPLES:
            r, v, html = sample(key)
            self.assertIn("<svg", html, key)
            self.assertIn("Parcel outline (approximate assessor mapping, not a survey)", html)
            self.assertTrue(v["map"]["attribution"], key)
            self.assertNotRegex(html, r"<img[^>]+src=\"https?://", key)  # no remote imagery

    def test_floodway_hatched_on_flood_map(self):
        html = sample("flood")[2]
        self.assertIn("hatch-floodway", html)
        self.assertIn("FEMA regulatory floodway", html)


if __name__ == "__main__":
    unittest.main()
