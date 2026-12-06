"""Storefront purchase workflow. Address lookups replay recorded MassGIS responses (tests/fixtures/http)."""
import io
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import urlencode
from wsgiref.util import setup_testing_defaults

from buildcheck import storefront as sf
from buildcheck.gate import GateResult
from buildcheck.http import Fetcher

FIX = Path(__file__).parent / "fixtures" / "http"
START = {"address": "22 Lake Ave", "municipality": "Newton"}
DETAILS = {"project_type": "internal", "proposed_sqft": "600", "gfa_known": "no", "principal_gfa_sqft": "",
           "gfa_provenance": "", "notes": "", "email": "owner@example.com"}


def open_gate(muni, *a, **k):
    return GateResult(True, muni.upper(), [{"name": "all", "passed": True, "detail": "ok"}])


class Client:
    def __init__(self, app):
        self.app = app

    def req(self, method, path, data=None):
        env = {}
        setup_testing_defaults(env)
        body = urlencode(data or {}).encode()
        env.update(REQUEST_METHOD=method, PATH_INFO=path, CONTENT_LENGTH=str(len(body)),
                   CONTENT_TYPE="application/x-www-form-urlencoded")
        env["wsgi.input"] = io.BytesIO(body)
        out = {}

        def start(status, headers):
            out["status"], out["headers"] = status, dict(headers)

        out["body"] = b"".join(self.app(env, start)).decode("utf-8", "replace")
        out["code"] = int(out["status"].split()[0])
        return out


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        os.environ.pop("BUILDCHECK_STOREFRONT_TEST_MODE", None)
        self.store = sf.Store(self.dir / "t.sqlite3")
        self.c = Client(sf.App(self.store, fetcher_factory=lambda: Fetcher(replay_dir=FIX)))

    def count(self, table="orders"):
        return self.store.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def intake_url(self, data=START):
        r = self.c.req("POST", "/start", data)
        self.assertEqual(r["code"], 303, r["body"][:300])
        return r["headers"]["Location"].rsplit("/", 1)[0]  # /intake/<token>

    def to_review(self, details=DETAILS):
        base = self.intake_url()
        r = self.c.req("POST", f"{base}/details", details)
        self.assertEqual(r["code"], 303, r["body"][:500])
        return base


class Landing(Base):
    def test_landing_shows_price_samples_scope_and_gate_state(self):
        r = self.c.req("GET", "/")
        self.assertEqual(r["code"], 200)
        b = r["body"]
        for s in ("$79", "/samples/96-olde-field-rd-newton.pdf", "not yet taking orders", "What you get",
                  "What it is not", "Proposed delivery", "/refund", "/privacy", "/terms"):
            self.assertIn(s, b)
        self.assertNotIn("<script", b)
        self.assertIn("Content-Security-Policy", r["headers"])

    def test_samples_served_and_paths_whitelisted(self):
        self.assertEqual(self.c.req("GET", "/samples/90-gore-st-cambridge.html")["code"], 200)
        for bad in ("/samples/../sources.json", "/samples/22-lake-ave-newton.json", "/samples/x.html"):
            self.assertEqual(self.c.req("GET", bad)["code"], 404, bad)

    def test_policy_pages_are_marked_draft(self):
        for p in ("/terms", "/refund", "/privacy"):
            r = self.c.req("GET", p)
            self.assertEqual(r["code"], 200, p)
            self.assertIn("DRAFT for owner and legal review", r["body"])
        self.assertIn("Full refund if we cannot produce your report", self.c.req("GET", "/refund")["body"])


class AddressVerification(Base):
    def test_gate_blocks_after_verifying_address(self):
        r = self.c.req("POST", "/start", START)
        self.assertEqual(r["code"], 403)
        self.assertIn("Address verified", r["body"])
        self.assertIn("22 Lake Ave", r["body"])
        self.assertIn("not approved for release", r["body"])
        self.assertEqual((self.count(), self.count("intakes")), (0, 0))

    @mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate)
    def test_misspelled_address_blocked_with_suggestion_not_substituted(self, _):
        r = self.c.req("POST", "/start", {"address": "33 Schol St", "municipality": "Newton"})
        self.assertEqual(r["code"], 422)
        self.assertIn("couldn&#39;t verify this address", r["body"])
        self.assertIn("33 School St", r["body"])
        self.assertIn("do not substitute", r["body"])
        self.assertEqual(self.count("intakes"), 0)

    @mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate)
    def test_other_town_candidate_blocked(self, _):
        r = self.c.req("POST", "/start", {"address": "1 Main St", "municipality": "Newton"})
        self.assertEqual(r["code"], 422)
        self.assertEqual(self.count("intakes"), 0)

    @mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate)
    def test_ambiguous_resolution_blocked(self, _):
        amb = sf.parcels.Resolution(status="ambiguous", reason="address points fall on 2 different parcels")
        with mock.patch("buildcheck.storefront.parcels.resolve", return_value=amb):
            r = self.c.req("POST", "/start", START)
        self.assertEqual(r["code"], 422)
        self.assertIn("single property", r["body"])
        self.assertEqual(self.count("intakes"), 0)

    def test_unsupported_and_excluded_markets(self):
        for town in ("Boston", "Other", "Chestnut Hill"):
            r = self.c.req("POST", "/start", START | {"municipality": town})
            self.assertEqual(r["code"], 403, town)
            self.assertIn("does not cover this location", r["body"])
        self.assertEqual(self.count("intakes"), 0)

    def test_bad_address_input(self):
        for bad in ("", "Lake Ave", "x" * 200):
            self.assertEqual(self.c.req("POST", "/start", START | {"address": bad})["code"], 400, bad)

    @mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate)
    def test_lookup_outage_fails_closed(self, _):
        c = Client(sf.App(self.store, fetcher_factory=lambda: Fetcher(replay_dir=self.dir)))  # empty: replay miss
        r = c.req("POST", "/start", START)
        self.assertEqual(r["code"], 503)
        self.assertEqual(self.count("intakes"), 0)


@mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate)
class Workflow(Base):
    def test_verified_property_shown_on_details_step(self, _):
        base = self.intake_url()
        b = self.c.req("GET", f"{base}/details")["body"]
        for s in ("We found your property", "22 Lake Ave", "Not your property?", "I don't know it yet",
                  "Email for delivery"):
            self.assertIn(s, b)

    def test_details_validation(self, _):
        base = self.intake_url()
        for bad in ({"project_type": "garage"}, {"proposed_sqft": "big"}, {"proposed_sqft": "20"},
                    {"proposed_sqft": ""}, {"email": "not-an-email"}, {"email": ""},
                    {"gfa_known": "yes", "principal_gfa_sqft": ""},
                    {"gfa_known": "yes", "principal_gfa_sqft": "2400", "gfa_provenance": ""},
                    {"gfa_known": "yes", "principal_gfa_sqft": "50", "gfa_provenance": "owner_measured"}):
            r = self.c.req("POST", f"{base}/details", DETAILS | bad)
            self.assertEqual(r["code"], 400, bad)
        self.assertEqual(self.count(), 0)

    def test_unknown_gfa_is_accepted_and_not_invented(self, _):
        base = self.to_review(DETAILS | {"principal_gfa_sqft": "2400", "gfa_provenance": "owner_measured"})
        i = self.store.db.execute("SELECT * FROM intakes").fetchone()
        self.assertIsNone(i["principal_gfa_sqft"])  # "I don't know" wins over a stray number
        self.assertIn("Not provided", self.c.req("GET", f"{base}/review")["body"])

    def test_review_lists_includes_excludes_and_requires_terms(self, _):
        base = self.to_review(DETAILS | {"gfa_known": "yes", "principal_gfa_sqft": "2364",
                                         "gfa_provenance": "assessor_record"})
        b = self.c.req("GET", f"{base}/review")["body"]
        for s in ("Your report includes", "It does not include", "2,364 sq ft (The assessor&#39;s online record)",
                  "owner@example.com", "Proposed delivery", "refund you in full"):
            self.assertIn(s, b)
        r = self.c.req("POST", f"{base}/order", {})
        self.assertEqual(r["code"], 400)
        self.assertEqual(self.count(), 0)

    def test_full_flow_and_idempotent_mock_payment(self, _):
        base = self.to_review()
        r = self.c.req("POST", f"{base}/order", {"accept": "yes"})
        self.assertEqual(r["code"], 303)
        oid = r["headers"]["Location"].rsplit("/", 1)[1]
        self.assertEqual(self.c.req("POST", f"{base}/order", {"accept": "yes"})["headers"]["Location"],
                         f"/order/{oid}")  # resubmitting does not create a second order
        self.assertEqual(self.count(), 1)
        o = self.store.get(oid)
        self.assertEqual((o["address"], o["email"], o["project_type"], o["terms_version"]),
                         ("22 Lake Ave", "owner@example.com", "internal", sf.TERMS_VERSION))
        self.assertTrue(o["parcel_id"])
        page = self.c.req("GET", f"/order/{oid}")["body"]
        self.assertIn("Simulate payment", page)
        self.assertNotIn("22 Lake Ave", page)
        self.assertNotIn("owner@example.com", page)
        key = o["payment_key"]
        self.assertEqual(self.c.req("POST", f"/order/{oid}/pay", {"payment_key": "wrong"})["code"], 409)
        self.assertEqual(self.c.req("POST", f"/order/{oid}/pay", {"payment_key": key})["code"], 303)
        ref = self.store.get(oid)["mock_payment_ref"]
        self.assertEqual(self.c.req("POST", f"/order/{oid}/pay", {"payment_key": key})["code"], 303)
        o = self.store.get(oid)
        self.assertEqual((o["status"], o["mock_payment_ref"], o["price_cents"]), ("paid", ref, 7900))
        self.assertIn("What happens next", self.c.req("GET", f"/order/{oid}")["body"])
        for s in ("researching", "in_review", "delivered", "refunded"):
            self.store.advance(oid, s)
        with self.assertRaises(ValueError):
            self.store.advance(oid, "paid")

    def test_cambridge_review_discloses_incomplete_local_rules(self, _):
        base = self.intake_url({"address": "90 Gore St", "municipality": "Cambridge"})
        self.c.req("POST", f"{base}/details", DETAILS | {"project_type": "attached", "proposed_sqft": "900"})
        self.assertIn("local ADU provisions are not yet covered", self.c.req("GET", f"{base}/review")["body"])

    def test_review_before_details_redirects(self, _):
        base = self.intake_url()
        self.assertEqual(self.c.req("GET", f"{base}/review")["code"], 303)
        self.assertEqual(self.c.req("POST", f"{base}/order", {"accept": "yes"})["code"], 303)
        self.assertEqual(self.count(), 0)

    def test_expired_intake(self, _):
        base = self.intake_url()
        self.store.db.execute("UPDATE intakes SET created_at='2000-01-01T00:00:00+00:00'")
        self.assertEqual(self.c.req("GET", f"{base}/details")["code"], 404)
        self.assertEqual(self.store.purge_intakes(), 1)


class GateAtEveryStep(Base):
    def test_order_creation_and_payment_recheck_gate(self):
        with mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate):
            base = self.to_review()
        r = self.c.req("POST", f"{base}/order", {"accept": "yes"})  # real gate: blocked at order creation
        self.assertEqual(r["code"], 403)
        self.assertEqual(self.count(), 0)
        with mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate):
            oid = self.c.req("POST", f"{base}/order", {"accept": "yes"})["headers"]["Location"].rsplit("/", 1)[1]
        key = self.store.get(oid)["payment_key"]
        self.assertEqual(self.c.req("POST", f"/order/{oid}/pay", {"payment_key": key})["code"], 403)
        self.assertEqual(self.store.get(oid)["status"], "awaiting_payment")

    def test_test_mode_bypasses_gate_and_labels_everything(self):
        with mock.patch.dict(os.environ, {"BUILDCHECK_STOREFRONT_TEST_MODE": "1"}):
            self.assertIn("TEST MODE", self.c.req("GET", "/")["body"])
            base = self.to_review()
            oid = self.c.req("POST", f"{base}/order", {"accept": "yes"})["headers"]["Location"].rsplit("/", 1)[1]
            self.assertEqual(self.store.get(oid)["test_mode"], 1)
            self.assertIn("Test order", self.c.req("GET", f"/order/{oid}")["body"])


class Safety(Base):
    def test_unknown_routes_and_ids(self):
        for p in ("/order/doesnotexist123", "/order/<script>", "/admin", "/intake/short/details",
                  "/intake/doesnotexist1234567/details"):
            self.assertEqual(self.c.req("GET", p)["code"], 404, p)

    def test_refuses_non_local_bind(self):
        with self.assertRaises(SystemExit):
            sf.serve("0.0.0.0", 0)

    def test_log_line_has_no_ids_or_query(self):
        h = sf.QuietHandler.__new__(sf.QuietHandler)
        for path, want in (("/order/abcDEF123456789/pay?address=22+Lake", "GET /order/<id>/pay 200\n"),
                           ("/intake/abcDEF123456789xyz/details?email=a@b.c", "GET /intake/<id>/details 200\n")):
            h.command, h.path = "GET", path
            with mock.patch("sys.stderr", new_callable=io.StringIO) as err:
                h.log_request(200)
            self.assertEqual(err.getvalue(), want)

    def test_old_database_gets_new_columns(self):
        import sqlite3
        p = self.dir / "old.sqlite3"
        db = sqlite3.connect(p)
        db.executescript(sf.SCHEMA.split("CREATE TABLE IF NOT EXISTS orders")[0])  # intakes only
        db.execute("CREATE TABLE orders (id TEXT PRIMARY KEY, created_at TEXT NOT NULL, address TEXT NOT NULL,"
                   " municipality TEXT NOT NULL, project_type TEXT NOT NULL, proposed_sqft REAL,"
                   " principal_gfa_sqft REAL, gfa_provenance TEXT, price_cents INTEGER NOT NULL, status TEXT NOT NULL,"
                   " payment_key TEXT NOT NULL, paid_at TEXT, mock_payment_ref TEXT, test_mode INTEGER NOT NULL DEFAULT 0)")
        db.commit()
        db.close()
        cols = {r["name"] for r in sf.Store(p).db.execute("PRAGMA table_info(orders)")}
        self.assertTrue(set(sf.ORDER_COLUMNS) <= cols)


if __name__ == "__main__":
    unittest.main()
