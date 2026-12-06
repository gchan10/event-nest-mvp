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

FORM = {"address": "22 Lake Ave", "municipality": "Newton", "project_type": "internal", "proposed_sqft": "600",
        "principal_gfa_sqft": "", "gfa_provenance": ""}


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


class Storefront(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        os.environ.pop("BUILDCHECK_STOREFRONT_TEST_MODE", None)
        self.store = sf.Store(self.dir / "t.sqlite3")
        self.c = Client(sf.App(self.store))

    def count(self):
        return self.store.db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]

    def test_landing_shows_price_samples_and_gate_state(self):
        r = self.c.req("GET", "/")
        self.assertEqual(r["code"], 200)
        self.assertIn("$79", r["body"])
        self.assertIn("/samples/22-lake-ave-newton.html", r["body"])
        self.assertIn("not yet taking orders", r["body"])
        self.assertNotIn("<script", r["body"])
        self.assertIn("Content-Security-Policy", r["headers"])

    def test_samples_served_and_paths_whitelisted(self):
        self.assertEqual(self.c.req("GET", "/samples/90-gore-st-cambridge.html")["code"], 200)
        for bad in ("/samples/../sources.json", "/samples/22-lake-ave-newton.json", "/samples/x.html"):
            self.assertEqual(self.c.req("GET", bad)["code"], 404, bad)

    def test_gate_blocks_orders_under_current_configuration(self):
        r = self.c.req("POST", "/check", FORM)
        self.assertEqual(r["code"], 403)
        self.assertIn("not taking orders for Newton", r["body"])
        self.assertIn("not approved for release", r["body"])
        self.assertEqual(self.count(), 0)

    def test_unsupported_and_excluded_markets(self):
        for town in ("Boston", "Other", "Chestnut Hill"):
            r = self.c.req("POST", "/check", FORM | {"municipality": town})
            self.assertEqual(r["code"], 403, town)
            self.assertIn("does not cover", r["body"])
        self.assertEqual(self.count(), 0)

    def test_input_validation(self):
        for bad in ({"address": ""}, {"project_type": "garage"}, {"proposed_sqft": "big"},
                    {"principal_gfa_sqft": "2000"}, {"proposed_sqft": "-5"}):
            r = self.c.req("POST", "/check", FORM | bad)
            self.assertEqual(r["code"], 400, bad)
        self.assertEqual(self.count(), 0)

    @mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate)
    def test_order_flow_with_open_gate_and_idempotent_mock_payment(self, _):
        r = self.c.req("POST", "/check", FORM)
        self.assertEqual(r["code"], 303)
        oid = r["headers"]["Location"].rsplit("/", 1)[1]
        page = self.c.req("GET", f"/order/{oid}")
        self.assertIn("Simulate payment", page["body"])
        self.assertNotIn("22 Lake Ave", page["body"])  # status page does not echo the address
        key = self.store.get(oid)["payment_key"]
        self.assertEqual(self.c.req("POST", f"/order/{oid}/pay", {"payment_key": "wrong"})["code"], 409)
        self.assertEqual(self.c.req("POST", f"/order/{oid}/pay", {"payment_key": key})["code"], 303)
        ref = self.store.get(oid)["mock_payment_ref"]
        self.assertEqual(self.c.req("POST", f"/order/{oid}/pay", {"payment_key": key})["code"], 303)  # replay
        o = self.store.get(oid)
        self.assertEqual((o["status"], o["mock_payment_ref"], o["price_cents"], o["test_mode"]), ("paid", ref, 7900, 0))
        self.assertEqual([e["status"] for e in self.store.events(oid)], ["awaiting_payment", "paid"])
        self.assertIn("Payment received (simulated)", self.c.req("GET", f"/order/{oid}")["body"])
        for s in ("researching", "in_review", "delivered"):
            self.store.advance(oid, s)
        with self.assertRaises(ValueError):
            self.store.advance(oid, "paid")

    def test_payment_rechecks_gate(self):
        with mock.patch("buildcheck.storefront.gate.check_release", side_effect=open_gate):
            oid = self.c.req("POST", "/check", FORM)["headers"]["Location"].rsplit("/", 1)[1]
        key = self.store.get(oid)["payment_key"]
        r = self.c.req("POST", f"/order/{oid}/pay", {"payment_key": key})  # real gate: blocked
        self.assertEqual(r["code"], 403)
        self.assertEqual(self.store.get(oid)["status"], "awaiting_payment")

    def test_test_mode_bypasses_gate_and_labels_everything(self):
        with mock.patch.dict(os.environ, {"BUILDCHECK_STOREFRONT_TEST_MODE": "1"}):
            self.assertIn("TEST MODE", self.c.req("GET", "/")["body"])
            r = self.c.req("POST", "/check", FORM)
            self.assertEqual(r["code"], 303)
            oid = r["headers"]["Location"].rsplit("/", 1)[1]
            self.assertEqual(self.store.get(oid)["test_mode"], 1)
            self.assertIn("Test order", self.c.req("GET", f"/order/{oid}")["body"])

    def test_unknown_routes_and_order_ids(self):
        self.assertEqual(self.c.req("GET", "/order/doesnotexist123")["code"], 404)
        self.assertEqual(self.c.req("GET", "/order/<script>")["code"], 404)
        self.assertEqual(self.c.req("GET", "/admin")["code"], 404)

    def test_refuses_non_local_bind(self):
        with self.assertRaises(SystemExit):
            sf.serve("0.0.0.0", 0)

    def test_log_line_has_no_order_id_or_query(self):
        h = sf.QuietHandler.__new__(sf.QuietHandler)
        h.command, h.path = "GET", "/order/abcDEF123456789/pay?address=22+Lake"
        with mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            h.log_request(200)
        self.assertEqual(err.getvalue(), "GET /order/<id>/pay 200\n")


if __name__ == "__main__":
    unittest.main()
