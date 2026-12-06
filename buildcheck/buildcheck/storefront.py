"""Local-only storefront prototype (mock checkout). NOT for public deployment.

    python -m buildcheck.storefront serve            # http://127.0.0.1:8079
    python -m buildcheck.storefront orders           # list orders (no addresses printed)
    python -m buildcheck.storefront advance ID STATUS

Safety properties
- Binds to 127.0.0.1 only; refuses any other host.
- Payments are simulated. There is no payment provider, no card field and no network call.
- Every order is checked server-side against the fail-closed release gate (buildcheck.gate), at intake and
  again at mock payment. While the gate blocks a market, no order can be created there.
- BUILDCHECK_STOREFRONT_TEST_MODE=1 bypasses the gate for local testing only: every page shows a TEST MODE
  banner and orders are marked test_mode=1.
- No analytics, no third-party scripts, no emails. The request log records method, route pattern and status
  only; addresses are sent by POST and stored only in the local SQLite file (out/storefront.sqlite3).
"""
from __future__ import annotations

import argparse
import os
import re
import secrets
import sqlite3
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIRequestHandler, make_server

from jinja2 import DictLoader, Environment, select_autoescape

from . import gate
from .address import SUPPORTED, AddressError, municipality_gate
from .rules import GFA_PROVENANCE, PROJECT_TYPES, validate_inputs

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "out" / "storefront.sqlite3"
SAMPLES_DIR = ROOT / "samples"
PRICE_CENTS = 7900
HOST = "127.0.0.1"
PORT = 8079
STATUSES = ("awaiting_payment", "paid", "researching", "in_review", "delivered", "cancelled")
TRANSITIONS = {"awaiting_payment": {"paid", "cancelled"}, "paid": {"researching", "cancelled"},
               "researching": {"in_review"}, "in_review": {"delivered", "researching"},
               "delivered": set(), "cancelled": set()}
STATUS_TEXT = {
    "awaiting_payment": "Awaiting payment (mock checkout).",
    "paid": "Payment received (simulated). Research is queued.",
    "researching": "Public-record research is running.",
    "in_review": "Draft report is with a human reviewer.",
    "delivered": "Reviewed report delivered.",
    "cancelled": "Order cancelled. Nothing was charged.",
}
SAMPLES = [("22-lake-ave-newton", "22 Lake Ave, Newton: local historic district"),
           ("96-olde-field-rd-newton", "96 Olde Field Rd, Newton: FEMA flood zone"),
           ("90-gore-st-cambridge", "90 Gore St, Cambridge: no mapped overlays; local rules not yet configured")]
ORDER_ID = re.compile(r"^[A-Za-z0-9_-]{12,32}$")

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
  id TEXT PRIMARY KEY, created_at TEXT NOT NULL, address TEXT NOT NULL, municipality TEXT NOT NULL,
  project_type TEXT NOT NULL, proposed_sqft REAL, principal_gfa_sqft REAL, gfa_provenance TEXT,
  price_cents INTEGER NOT NULL, status TEXT NOT NULL, payment_key TEXT NOT NULL,
  paid_at TEXT, mock_payment_ref TEXT, test_mode INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS order_events (
  order_id TEXT NOT NULL, at TEXT NOT NULL, status TEXT NOT NULL, note TEXT
);
"""

BASE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>BuildCheck{% block t %}{% endblock %}</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#1d2433}
.banner{background:#fff3cd;border:1px solid #e0b100;padding:.5rem .75rem;margin-bottom:1rem}
.test{background:#ffe0e0;border-color:#c00}.muted{color:#5b6475}.price{font-size:2rem;font-weight:700}
form label{display:block;margin:.6rem 0 .2rem}input,select{font:inherit;padding:.3rem;width:100%;max-width:420px}
button{display:block;font:inherit;padding:.5rem 1rem;margin-top:1rem;cursor:pointer}.err{color:#a00}
.box{border:1px solid #d0d5dd;padding:1rem;margin:1rem 0}small{color:#5b6475}</style></head><body>
<div class="banner">Local prototype. Payments are simulated; nothing is charged and no report is sent automatically.</div>
{% if test_mode %}<div class="banner test"><strong>TEST MODE:</strong> release gate bypassed for local testing.
Orders are marked as test orders.</div>{% endif %}
{% block body %}{% endblock %}
<hr><p><small>BuildCheck summarizes public records and rules that may matter for an ADU. It does not determine
whether an ADU is allowed or eligible and is not legal, engineering or permitting advice. Every report is
reviewed by a person before delivery.</small></p></body></html>"""

INDEX = """{% extends "base" %}{% block body %}
<h1>BuildCheck: ADU public-record research for Massachusetts homes</h1>
<p>A reviewed report on your property's public records: parcel data, mapped zoning district and overlays
(historic, flood, water supply), the state and local ADU rule pathways that may apply, what is unknown, and
questions to ask the city, each with its source.</p>
<p class="price">${{ price }}</p>
<h2>Markets</h2><ul>{% for m in markets %}<li><strong>{{ m.name }}</strong>:
{% if m.allowed %}taking orders{% elif test_mode %}not yet taking orders (test orders allowed){% else %}not yet taking orders{% endif %}</li>{% endfor %}</ul>
<h2>Sample reports</h2><ul>{% for s, label in samples %}<li><a href="/samples/{{ s }}.html">{{ label }}</a>
(<a href="/samples/{{ s }}.pdf">PDF</a>)</li>{% endfor %}</ul>
<p class="muted">Samples are unreviewed drafts and show exactly what the engine produces.</p>
<h2>Check your address</h2>
{% if error %}<p class="err">{{ error }}</p>{% endif %}
<form method="post" action="/check">
<label>Street address</label><input name="address" required maxlength="120" value="{{ f.address }}" placeholder="22 Lake Ave">
<label>City</label><select name="municipality">{% for m in markets %}<option{% if f.municipality == m.name %} selected{% endif %}>{{ m.name }}</option>{% endfor %}
<option value="Other"{% if f.municipality == 'Other' %} selected{% endif %}>Somewhere else</option></select>
<label>ADU type</label><select name="project_type">{% for p in project_types %}<option{% if f.project_type == p %} selected{% endif %}>{{ p }}</option>{% endfor %}</select>
<label>Proposed ADU size, sq ft (optional)</label><input name="proposed_sqft" inputmode="numeric" value="{{ f.proposed_sqft }}">
<label>Main house gross floor area, sq ft (optional)</label><input name="principal_gfa_sqft" inputmode="numeric" value="{{ f.principal_gfa_sqft }}">
<label>Where the floor area comes from</label><select name="gfa_provenance"><option value="">(not provided)</option>
{% for p in provenances %}<option{% if f.gfa_provenance == p %} selected{% endif %}>{{ p }}</option>{% endfor %}</select>
<button type="submit">Check availability</button></form>{% endblock %}"""

BLOCKED = """{% extends "base" %}{% block t %}: not available yet{% endblock %}{% block body %}
<h1>Not available yet</h1>
<p>{{ message }}</p><p>No order was created and nothing was charged.</p>
{% if reasons %}<div class="box"><strong>Release checks not yet passed (shown in this local prototype only):</strong>
<ul>{% for r in reasons %}<li>{{ r }}</li>{% endfor %}</ul></div>{% endif %}
<p><a href="/">Back</a></p>{% endblock %}"""

ORDER = """{% extends "base" %}{% block t %}: order{% endblock %}{% block body %}
<h1>Order {{ o.id }}</h1>
{% if o.test_mode %}<p class="err">Test order.</p>{% endif %}
<div class="box"><strong>Status:</strong> {{ status_text }}<br>
<small>{{ o.municipality|title }} · {{ o.project_type }} ADU{% if o.proposed_sqft %} · {{ "{:,.0f}".format(o.proposed_sqft) }} sq ft proposed{% endif %}</small></div>
{% if o.status == 'awaiting_payment' %}
<h2>Mock checkout</h2><p>Total: <strong>${{ price }}</strong></p>
<form method="post" action="/order/{{ o.id }}/pay"><input type="hidden" name="payment_key" value="{{ o.payment_key }}">
<button type="submit">Simulate payment (no card, nothing charged)</button></form>
{% endif %}
<h2>History</h2><ul>{% for e in events %}<li>{{ e.at }}: {{ e.status|replace('_',' ') }}{% if e.note %} ({{ e.note }}){% endif %}</li>{% endfor %}</ul>
<p class="muted">Keep this page's link; it is the only way to see this order.</p>{% endblock %}"""

ENV = Environment(loader=DictLoader({"base": BASE, "index": INDEX, "blocked": BLOCKED, "order": ORDER}),
                  autoescape=select_autoescape(default=True))


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def test_mode_enabled() -> bool:
    return os.environ.get("BUILDCHECK_STOREFRONT_TEST_MODE") == "1"


class Store:
    def __init__(self, path: Path = DB_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def create(self, address, municipality, project_type, proposed, gfa, prov, test_mode) -> str:
        oid = secrets.token_urlsafe(12)
        with self.db:
            self.db.execute("INSERT INTO orders (id, created_at, address, municipality, project_type, proposed_sqft,"
                            " principal_gfa_sqft, gfa_provenance, price_cents, status, payment_key, test_mode)"
                            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                            (oid, now(), address, municipality, project_type, proposed, gfa, prov, PRICE_CENTS,
                             "awaiting_payment", secrets.token_urlsafe(16), int(test_mode)))
            self._event(oid, "awaiting_payment", "order created")
        return oid

    def get(self, oid):
        return self.db.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()

    def events(self, oid):
        return self.db.execute("SELECT * FROM order_events WHERE order_id=? ORDER BY rowid", (oid,)).fetchall()

    def _event(self, oid, status, note=None):
        self.db.execute("INSERT INTO order_events VALUES (?,?,?,?)", (oid, now(), status, note))

    def mock_pay(self, oid, key) -> tuple[str, str]:
        """Idempotent: the same key on a paid order is a no-op. Returns (outcome, detail)."""
        with self.db:
            o = self.get(oid)
            if o is None:
                return "not_found", "no such order"
            if not secrets.compare_digest(o["payment_key"], key or ""):
                return "rejected", "payment key does not match this order"
            if o["status"] != "awaiting_payment":
                return ("duplicate", "already paid; no second charge") if o["paid_at"] else \
                       ("rejected", f"order is {o['status']}")
            ref = "mock_" + secrets.token_hex(6)
            cur = self.db.execute("UPDATE orders SET status='paid', paid_at=?, mock_payment_ref=? "
                                  "WHERE id=? AND status='awaiting_payment'", (now(), ref, oid))
            if cur.rowcount != 1:
                return "duplicate", "already paid; no second charge"
            self._event(oid, "paid", f"simulated payment {ref}")
        return "paid", ref

    def advance(self, oid, status, note=None):
        with self.db:
            o = self.get(oid)
            if o is None:
                raise KeyError(oid)
            if status not in TRANSITIONS[o["status"]]:
                raise ValueError(f"cannot move order from {o['status']} to {status}")
            self.db.execute("UPDATE orders SET status=? WHERE id=?", (status, oid))
            self._event(oid, status, note)


def _num(v):
    v = (v or "").replace(",", "").strip()
    if not v:
        return None
    try:
        return float(v) if "." in v else int(v)
    except ValueError:
        raise ValueError(f"'{v}' is not a number") from None


def market_status():
    out = []
    for key in SUPPORTED:
        g = gate.check_release(key)
        out.append({"name": key.title(), "allowed": g.allowed})
    return out


class App:
    def __init__(self, store: Store | None = None):
        self.store = store or Store()

    def __call__(self, environ, start_response):
        method, path = environ["REQUEST_METHOD"], environ.get("PATH_INFO", "/")
        try:
            status, headers, body = self.route(method, path, environ)
        except Exception as e:  # never echo request data in errors
            status, headers, body = "500 Internal Server Error", [], f"error: {type(e).__name__}".encode()
        headers = headers or [("Content-Type", "text/html; charset=utf-8")]
        headers += [("Cache-Control", "no-store"), ("Referrer-Policy", "no-referrer"),
                    ("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'"),
                    ("X-Content-Type-Options", "nosniff")]
        start_response(status, headers)
        return [body]

    def render(self, name, status="200 OK", **ctx):
        return status, None, ENV.get_template(name).render(test_mode=test_mode_enabled(), price=PRICE_CENTS // 100,
                                                            **ctx).encode()

    def form(self, environ) -> dict:
        n = int(environ.get("CONTENT_LENGTH") or 0)
        raw = environ["wsgi.input"].read(min(n, 10_000)).decode("utf-8", "replace")
        return {k: v[0] for k, v in parse_qs(raw).items()}

    def index(self, f=None, error=None, status="200 OK"):
        return self.render("index", status, markets=market_status(), samples=SAMPLES, project_types=PROJECT_TYPES,
                           provenances=[p for p in GFA_PROVENANCE], f=f or {}, error=error)

    def route(self, method, path, environ):
        if path == "/" and method == "GET":
            return self.index()
        if path.startswith("/samples/") and method == "GET":
            return self.sample(path[len("/samples/"):])
        if path == "/check" and method == "POST":
            return self.check(self.form(environ))
        m = re.fullmatch(r"/order/([^/]+)(/pay)?", path)
        if m and ORDER_ID.match(m.group(1)):
            oid = m.group(1)
            if m.group(2) and method == "POST":
                return self.pay(oid, self.form(environ).get("payment_key"))
            if not m.group(2) and method == "GET":
                return self.order(oid)
        return "404 Not Found", None, b"not found"

    def sample(self, name):
        stem, _, ext = name.rpartition(".")
        if stem not in {s for s, _ in SAMPLES} or ext not in ("html", "pdf"):
            return "404 Not Found", None, b"not found"
        p = SAMPLES_DIR / f"{stem}.{ext}"
        if not p.exists():
            return "404 Not Found", None, b"not found"
        ctype = "application/pdf" if ext == "pdf" else "text/html; charset=utf-8"
        return "200 OK", [("Content-Type", ctype)], p.read_bytes()

    def check(self, f):
        address = re.sub(r"\s+", " ", f.get("address", "")).strip()
        if not address or len(address) > 120:
            return self.index(f, "Please enter a street address.", "400 Bad Request")
        try:
            proposed, gfa = _num(f.get("proposed_sqft")), _num(f.get("principal_gfa_sqft"))
            prov = f.get("gfa_provenance") or None
            validate_inputs(f.get("project_type"), proposed, gfa, prov)
        except ValueError as e:
            return self.index(f, f"Please check the form: {e}.", "400 Bad Request")
        try:
            muni, _ = municipality_gate(f.get("municipality", ""))
        except AddressError as e:
            return self.render("blocked", "403 Forbidden", message=f"BuildCheck does not cover this location yet. {e}",
                               reasons=[])
        g = gate.check_release(muni)
        if not g.allowed and not test_mode_enabled():
            return self.render("blocked", "403 Forbidden",
                               message=f"BuildCheck is not taking orders for {muni.title()} yet.", reasons=g.reasons)
        oid = self.store.create(address, muni, f["project_type"], proposed, gfa, prov, test_mode_enabled())
        return "303 See Other", [("Location", f"/order/{oid}"), ("Content-Type", "text/plain")], b""

    def order(self, oid):
        o = self.store.get(oid)
        if o is None:
            return "404 Not Found", None, b"not found"
        return self.render("order", o=dict(o), status_text=STATUS_TEXT[o["status"]], events=self.store.events(oid))

    def pay(self, oid, key):
        o = self.store.get(oid)
        if o is None:
            return "404 Not Found", None, b"not found"
        if not o["test_mode"] and not gate.check_release(o["municipality"]).allowed:
            return self.render("blocked", "403 Forbidden", message="Orders are paused for this market. Nothing was "
                               "charged.", reasons=gate.check_release(o["municipality"]).reasons)
        outcome, detail = self.store.mock_pay(oid, key)
        if outcome in ("paid", "duplicate"):
            return "303 See Other", [("Location", f"/order/{oid}"), ("Content-Type", "text/plain")], b""
        return "409 Conflict", None, f"payment not recorded: {escape(detail)}".encode()


class QuietHandler(WSGIRequestHandler):
    """Log method, route pattern and status only: never query strings, bodies or order ids."""

    def log_request(self, code="-", size="-"):
        path = self.path.split("?", 1)[0]
        path = re.sub(r"^/order/[^/]+", "/order/<id>", path)
        sys.stderr.write(f"{self.command} {path} {code}\n")


def serve(host=HOST, port=PORT):
    if host != HOST:
        raise SystemExit("refusing to bind to anything but 127.0.0.1: this prototype is local-only")
    with make_server(host, port, App(), handler_class=QuietHandler) as httpd:
        print(f"BuildCheck local prototype on http://{host}:{port} (mock payments; test mode "
              f"{'ON' if test_mode_enabled() else 'off'})")
        httpd.serve_forever()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="buildcheck.storefront")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--host", default=HOST)
    s.add_argument("--port", type=int, default=PORT)
    sub.add_parser("orders")
    a = sub.add_parser("advance")
    a.add_argument("order_id")
    a.add_argument("status", choices=STATUSES)
    a.add_argument("--note")
    args = p.parse_args(argv)
    if args.cmd == "serve":
        serve(args.host, args.port)
        return 0
    store = Store()
    if args.cmd == "orders":
        for o in store.db.execute("SELECT id, created_at, municipality, project_type, status, test_mode FROM orders"):
            print(f"{o['id']}  {o['created_at']}  {o['municipality']:10} {o['project_type']:9} {o['status']}"
                  f"{'  [test]' if o['test_mode'] else ''}")
        return 0
    try:
        store.advance(args.order_id, args.status, args.note)
    except (KeyError, ValueError) as e:
        print(f"not changed: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
