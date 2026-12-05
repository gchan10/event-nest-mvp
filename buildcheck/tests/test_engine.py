"""Engine tests.

Recorded tests replay real responses captured from MassGIS, Newton GIS and Cambridge Open Data
on 2026-12-05 (tests/fixtures/http). Re-record with:
    python -m buildcheck.cli "<addr>" <town> --project-type ... --record tests/fixtures/http
Tests marked SYNTHETIC use small hand-built stub responses to exercise branches that no real
address reproduced on demand; they are test scaffolding only and never appear in reports.
"""
import json
import re
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

import requests

from buildcheck import parcels
from buildcheck.engine import ma_fiscal_year, research
from buildcheck.http import Fetcher, SourceError
from buildcheck.provenance import Fact
from buildcheck.report import render_html

FIX = Path(__file__).parent / "fixtures" / "http"
CLOCK = lambda: datetime(2026, 12, 5, 23, 0, tzinfo=timezone.utc)


def replay(**kw):
    return Fetcher(replay_dir=FIX, clock=CLOCK, **kw)


def run(addr, town, ptype="detached", proposed=700, gfa=None, prov=None, fetcher=None, today=None):
    return research(addr, town, ptype, proposed, gfa, prov, fetcher=fetcher or replay(), today=today)


def codes(r):
    return {i["code"] for i in r["issues"]}


def fact(r, key):
    return next(x for x in r["facts"] if x["key"] == key)


class FactInvariants(unittest.TestCase):
    def test_known_needs_source(self):
        with self.assertRaises(ValueError):
            Fact("k", "l", 5, "known")
        with self.assertRaises(ValueError):
            Fact("k", "l", 5, "unknown", source_id="x")

    def assert_all_sourced(self, r):
        for x in r["facts"]:
            if x["status"] in ("known", "conflict"):
                self.assertTrue(x["source_id"] and x["retrieved_at"], x)
                self.assertIn(x["source_id"], r["sources"], x)
            else:
                self.assertIsNone(x["value"], x)
                self.assertTrue(x["note"], x)


class RecordedNewton(FactInvariants):
    def test_96_olde_field_rd(self):
        r = run("96 Olde Field Rd", "Newton", proposed=750)
        self.assertEqual(r["meta"]["status"], "draft_pending_review")
        self.assertEqual(r["resolution"]["status"], "resolved")
        self.assertTrue(fact(r, "zoning_district")["value"].startswith("SR3 (100% of parcel)"))
        self.assertIn("OVERLAY_FEMA_FLOOD_ZONES", codes(r))
        fema = fact(r, "overlay_fema_flood_zones")
        self.assertEqual(fema["source_id"], "ma_nfhl")                  # statewide NFHL, with geometry
        self.assertIn("AE FLOODWAY", fema["value"])
        self.assertNotIn("share unknown", fema["value"])
        self.assertIn("PRIOR_FY_ASSESSOR", codes(r))          # Newton is FY2026 in Dec 2026
        self.assertIn("ZONING_VINTAGE_UNKNOWN", codes(r))
        # Missing principal GFA stays unknown; assessor area is not substituted.
        self.assertEqual(r["screening"]["size_screen"], "unknown")
        self.assertIsNone(r["screening"]["state_size_threshold_sqft"])
        self.assertTrue(any("gross floor area" in m for m in r["missing"]))
        self.assertEqual(fact(r, "units")["status"], "unknown")  # Newton UNITS=0 means not recorded
        self.assert_all_sourced(r)

    def test_22_lake_ave_historic_and_assessor_gfa(self):
        r = run("22 Lake Ave", "Newton", "internal", 600, 2364, "assessor_record")
        self.assertIn("OVERLAY_LOCAL_HISTORIC_DISTRICTS", codes(r))
        self.assertIn("Auburndale", fact(r, "overlay_local_historic_districts")["value"])
        self.assertEqual(fact(r, "site_addr")["note"], "assessor village code AUB")
        self.assertEqual(r["screening"]["size_screen"], "unknown")
        self.assertEqual(r["screening"]["indicative_result"], "within_state_size_threshold")
        self.assertIn("GFA_FROM_ASSESSOR", codes(r))
        self.assert_all_sourced(r)

    def test_multi_district_parcel(self):
        r = run("246 Walnut St", "Newton")
        self.assertIn("MULTIPLE_DISTRICTS", codes(r))
        self.assertEqual(fact(r, "zoning_district")["status"], "conflict")
        self.assertIn("NOT_SINGLE_FAMILY_USE", codes(r))
        self.assertIn("COMBINED_DISTRICT_CODE", codes(r))

    def test_local_rules_listed_not_applied(self):
        r = run("96 Olde Field Rd", "Newton", proposed=750, gfa=2000, prov="owner_measured")
        local = r["rules"]["local"]
        self.assertEqual([x["id"] for x in local], ["NEWTON-ADU"])
        self.assertTrue(all(not x["verified"] and not x["applied"] for x in local))
        # 900 cap from state arithmetic only; no local exception changes it.
        self.assertEqual(r["screening"]["state_size_threshold_sqft"], 900)
        self.assertEqual(r["screening"]["size_screen"], "within_state_size_threshold")
        self.assertEqual(r["screening"]["eligibility"], "not_determined")


class RecordedCambridge(FactInvariants):
    def test_90_gore_st(self):
        r = run("90 Gore St", "Cambridge", "attached", 900, 2954, "assessor_record")
        self.assertEqual(r["meta"]["status"], "draft_pending_review")
        self.assertEqual(fact(r, "zoning_district")["value"], "C-1 (100% of parcel)")
        self.assertEqual(fact(r, "zoning_district")["vintage"], "2026-12-02")
        self.assertEqual(fact(r, "fy")["value"], 2027)
        self.assertNotIn("PRIOR_FY_ASSESSOR", codes(r))
        for k in ["overlay_cambridge_zoning_overlays", "overlay_local_historic_districts",
                  "overlay_neighborhood_conservation_districts", "overlay_historic_landmarks",
                  "overlay_fema_flood_zones", "overlay_zone2_wellhead"]:
            self.assertEqual(fact(r, k)["status"], "known", k)
        self.assertEqual(fact(r, "overlay_fema_flood_zones")["source_id"], "ma_nfhl")
        self.assert_all_sourced(r)

    def test_conflicting_records(self):
        r = run("102 Gore St", "Cambridge", "attached", 600)
        self.assertIn("CONFLICT_UNITS", codes(r))
        self.assertEqual(fact(r, "units")["status"], "conflict")

    def test_condominium_multi_record(self):
        r = run("7 Springfield St", "Cambridge", "internal", 500)
        self.assertIn("MULTI_RECORD_PARCEL", codes(r))
        self.assertEqual(sum(1 for i in r["issues"] if i["code"] == "NOT_SINGLE_FAMILY_USE"), 2)  # deduped
        self.assertGreaterEqual(sum(1 for x in r["facts"] if x["key"].startswith("parcel_id")), 5)


class Resolution(unittest.TestCase):
    def test_misspelling_not_silently_corrected(self):
        r = run("33 Schol St", "Newton")
        self.assertEqual(r["meta"]["status"], "not_found")
        self.assertEqual(r["facts"], [])
        self.assertTrue(any("SCHOOL" in n for n in r["resolution"]["notes"]))

    def test_other_town_candidate_rejected(self):
        r = run("1 Main St", "Newton")
        self.assertEqual(r["meta"]["status"], "not_found")
        self.assertTrue(any("WATERTOWN" in n for n in r["resolution"]["notes"]))

    def test_unsupported_municipality_no_network(self):
        for town in ["Boston", "Somerville"]:
            f = replay()
            r = run("1 Main St", town, fetcher=f)
            self.assertEqual(r["meta"]["status"], "rejected")
            self.assertEqual(f.ledger, [])


class StubFetcher(Fetcher):
    """SYNTHETIC: maps URL substrings to hand-built responses."""

    def __init__(self, routes, **kw):
        super().__init__(clock=CLOCK, **kw)
        self.routes = routes

    def get_json(self, url, params=None, method="GET"):
        for frag, resp in self.routes:
            if frag in url:
                if isinstance(resp, Exception):
                    raise resp
                body = resp(params) if callable(resp) else resp
                self._log(method, url, 200, json.dumps(body).encode(), "stub")
                return body
        raise AssertionError(f"unrouted {url}")


def _cand(x, y, num="10", street="ELM", typ="ST", city="NEWTON"):
    return {"location": {"x": x, "y": y}, "score": 100,
            "attributes": {"Addr_type": "PointAddress", "AddNum": num, "StName": street, "StType": typ,
                           "City": city, "Match_addr": f"{num} {street} {typ}"}}


SQ = {"rings": [[[0, 0], [0, 1e-4], [1e-4, 1e-4], [1e-4, 0], [0, 0]]]}


def _parcel(loc, addr_num="10", street="ELM ST", town=207):
    return {"attributes": {"OBJECTID": hash(loc) % 10000, "LOC_ID": loc, "POLY_TYPE": "FEE", "TOWN_ID": town,
                           "ADDR_NUM": addr_num, "FULL_STR": street, "SITE_ADDR": f"{addr_num} {street}"},
            "geometry": SQ}


class SyntheticBranches(unittest.TestCase):
    def test_address_points_on_two_parcels_is_ambiguous(self):
        def parcels_at(params):
            loc = "A" if params["geometry"].startswith("-71.1,") else "B"
            return {"features": [_parcel(loc)]}
        f = StubFetcher([("findAddressCandidates", {"candidates": [_cand(-71.1, 42.3), _cand(-71.2, 42.3)]}),
                         ("FeatureServer/0/query", parcels_at)])
        r = parcels.resolve(f, "10 Elm St", "NEWTON", 207)
        self.assertEqual(r.status, "ambiguous")
        self.assertIn("2 different parcels", r.reason)

    def test_assessor_address_mismatch_is_ambiguous(self):
        f = StubFetcher([("findAddressCandidates", {"candidates": [_cand(-71.1, 42.3)]}),
                         ("FeatureServer/0/query", {"features": [_parcel("A", "2", "OAK ST")]})])
        r = parcels.resolve(f, "10 Elm St", "NEWTON", 207)
        self.assertEqual(r.status, "ambiguous")
        self.assertIn("2 OAK ST", r.reason)

    def test_parcel_in_other_town_not_found(self):
        f = StubFetcher([("findAddressCandidates", {"candidates": [_cand(-71.1, 42.3)]}),
                         ("FeatureServer/0/query", {"features": [_parcel("A", town=314)]})])
        self.assertEqual(parcels.resolve(f, "10 Elm St", "NEWTON", 207).status, "not_found")


class Failures(unittest.TestCase):
    def test_network_failure_produces_no_facts(self):
        class Down:
            headers = {}
            def get(self, *a, **k): raise requests.ConnectionError("simulated outage")
            post = get
        f = Fetcher(session=Down(), retries=2, backoff=0, clock=CLOCK)
        r = run("96 Olde Field Rd", "Newton", fetcher=f)
        self.assertEqual(r["meta"]["status"], "source_unavailable")
        self.assertEqual(r["facts"], [])
        self.assertIn("SOURCE_UNAVAILABLE", codes(r))

    def test_zoning_outage_leaves_zoning_unknown(self):
        class ZoningDown(Fetcher):
            def get_json(self, url, params=None, method="GET"):
                if "gisweb.newtonma.gov" in url:
                    raise SourceError("network", url, "simulated outage")
                return super().get_json(url, params, method)
        r = run("96 Olde Field Rd", "Newton", fetcher=ZoningDown(replay_dir=FIX, clock=CLOCK))
        self.assertEqual(r["meta"]["status"], "incomplete")
        self.assertEqual(fact(r, "zoning_district")["status"], "unknown")
        self.assertIn("ZONING_UNAVAILABLE", codes(r))

    def test_arcgis_error_body_raises(self):
        with self.assertRaises(SourceError) as cm:
            Fetcher._decode(b'{"error":{"code":400,"message":"Invalid query"}}', "u")
        self.assertEqual(cm.exception.kind, "service_error")

    def test_replay_miss_is_source_error(self):
        f = replay()
        with self.assertRaises(SourceError) as cm:
            f.get_json("https://example.invalid/none")
        self.assertEqual(cm.exception.kind, "replay_miss")


class Staleness(unittest.TestCase):
    def test_stale_sources_flagged(self):
        r = run("90 Gore St", "Cambridge", today=date(2028, 9, 1))
        self.assertTrue({"STALE_PARCEL_LAYER", "STALE_ASSESSOR_FY", "STALE_ZONING"} <= codes(r))

    def test_fiscal_year(self):
        self.assertEqual(ma_fiscal_year(date(2026, 12, 5)), 2027)
        self.assertEqual(ma_fiscal_year(date(2026, 6, 30)), 2026)


class Inputs(unittest.TestCase):
    def test_invalid_area_rejected_before_network(self):
        for bad in [-1, 0, float("nan"), float("inf"), True, "900"]:
            f = replay()
            r = run("96 Olde Field Rd", "Newton", proposed=bad, fetcher=f)
            self.assertEqual(r["meta"]["status"], "rejected", bad)
            self.assertEqual(f.ledger, [])

    def test_gfa_requires_provenance(self):
        self.assertEqual(run("96 Olde Field Rd", "Newton", gfa=1800)["meta"]["status"], "rejected")
        self.assertEqual(run("96 Olde Field Rd", "Newton", prov="owner_measured")["meta"]["status"], "rejected")

    def test_bad_project_type(self):
        self.assertEqual(run("96 Olde Field Rd", "Newton", ptype="garage")["meta"]["status"], "rejected")

    def test_size_cap_and_half_rule(self):
        r = run("96 Olde Field Rd", "Newton", proposed=900, gfa=2400, prov="architect_plans")
        self.assertEqual((r["screening"]["state_size_threshold_sqft"], r["screening"]["size_screen"]),
                         (900, "within_state_size_threshold"))
        r = run("96 Olde Field Rd", "Newton", proposed=800, gfa=1500, prov="owner_measured")
        self.assertEqual((r["screening"]["state_size_threshold_sqft"], r["screening"]["size_screen"]),
                         (750, "above_state_size_threshold"))
        self.assertIn("ABOVE_STATE_SIZE", codes(r))

    def test_missing_proposed(self):
        r = run("96 Olde Field Rd", "Newton", proposed=None)
        self.assertEqual(r["screening"]["size_screen"], "unknown")
        self.assertTrue(any("Proposed ADU size" in m for m in r["missing"]))


class Rendering(unittest.TestCase):
    def test_html_has_guardrails(self):
        html = render_html(run("22 Lake Ave", "Newton", "internal", 600, 2364, "assessor_record"))
        for s in ["DRAFT, pending human review", "Source ledger", "Limitations", "unverified paraphrase",
                  "not a determination"]:
            self.assertIn(s, html)
        text = re.sub(r"<[^>]+>", " ", html).lower()
        # No affirmative approval language.
        for bad in ["is approved", "is eligible", "you can build", "permitted by right", "guaranteed"]:
            self.assertNotIn(bad, text)

    def test_owner_names_not_requested(self):
        self.assertNotIn("OWNER1", parcels.PARCEL_FIELDS)
        self.assertNotIn("OWN_ADDR", parcels.PARCEL_FIELDS)


if __name__ == "__main__":
    unittest.main()
