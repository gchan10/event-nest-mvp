"""Local-only storefront prototype (mock checkout). NOT for public deployment.

    python -m buildcheck.storefront serve [--replay DIR]   # http://127.0.0.1:8079
    python -m buildcheck.storefront orders                 # list orders (no addresses or emails printed)
    python -m buildcheck.storefront advance ID STATUS

Purchase workflow
1. Address: the street address and city are checked against the supported markets, then resolved to exactly
   one tax parcel with the same MassGIS address-point and parcel lookups the report engine uses
   (buildcheck.parcels.resolve). Unmatched, misspelled, other-town and ambiguous addresses are stopped here,
   before anything is saved and before checkout.
2. The fail-closed release gate is checked for the market. While it blocks, the flow stops here too.
3. Project: ADU type, proposed size, the main house's gross floor area and where that figure comes from
   (or "I don't know"), optional notes, and the customer's email.
4. Review: what the report includes and excludes, the proposed delivery promise and the draft terms, refund
   and privacy pages, which must be accepted.
5. Mock checkout: the gate is checked again when the order is created and again at simulated payment.

Safety properties
- Binds to 127.0.0.1 only; refuses any other host.
- Payments are simulated. There is no payment provider, no card field and no network call for payment.
- No emails are sent. The email address is stored only in the local SQLite file for a future delivery step.
- BUILDCHECK_STOREFRONT_TEST_MODE=1 bypasses the gate for local testing only: every page shows a TEST MODE
  banner and orders are marked test_mode=1.
- BUILDCHECK_STOREFRONT_REPLAY=DIR (or serve --replay DIR) serves address lookups from recorded responses,
  for tests and screenshots, with no network access.
- No analytics, no third-party scripts, no JavaScript. The request log records method, route pattern and
  status only; addresses and emails are sent by POST and stored only in out/storefront.sqlite3.
"""
from __future__ import annotations

import argparse
import os
import re
import secrets
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIRequestHandler, make_server

from jinja2 import DictLoader, Environment, select_autoescape

from . import gate, parcels
from .address import SUPPORTED, AddressError, municipality_gate, parse_address
from .http import Fetcher, SourceError
from .rules import GFA_PROVENANCE, PROJECT_TYPES, validate_inputs

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "out" / "storefront.sqlite3"
SAMPLES_DIR = ROOT / "samples"
PRICE_CENTS = 7900
HOST = "127.0.0.1"
PORT = 8079
INTAKE_TTL = timedelta(hours=24)
STATUSES = ("awaiting_payment", "paid", "researching", "in_review", "delivered", "cancelled", "refunded")
TRANSITIONS = {"awaiting_payment": {"paid", "cancelled"}, "paid": {"researching", "cancelled", "refunded"},
               "researching": {"in_review", "refunded"}, "in_review": {"delivered", "researching", "refunded"},
               "delivered": {"refunded"}, "cancelled": set(), "refunded": set()}
STATUS_TEXT = {
    "awaiting_payment": "Awaiting payment (simulated checkout).",
    "paid": "Payment received (simulated). Research is queued.",
    "researching": "Public-record research is running.",
    "in_review": "Your draft report is with a person for review.",
    "delivered": "Reviewed report delivered.",
    "cancelled": "Order cancelled. Nothing was charged.",
    "refunded": "Refunded in full (simulated).",
}
SAMPLES = [
    ("96-olde-field-rd-newton", "96 Olde Field Rd, Newton", "Flood: part of the lot is in the FEMA regulatory floodway"),
    ("22-lake-ave-newton", "22 Lake Ave, Newton", "Historic: inside the Auburndale local historic district"),
    ("90-gore-st-cambridge", "90 Gore St, Cambridge", "Incomplete: Cambridge local ADU rules not yet covered"),
]
PROJECT_CHOICES = [
    ("detached", "Detached", "A separate building, such as a backyard cottage or converted garage."),
    ("attached", "Attached", "An addition connected to the house."),
    ("internal", "Internal", "Created inside the existing house, such as a basement or attic unit."),
]
GFA_SOURCES = [
    ("owner_measured", "I measured it"),
    ("architect_plans", "Architect's or designer's plans"),
    ("permit_record", "A building permit or city record"),
    ("assessor_record", "The assessor's online record"),
    ("other", "Somewhere else"),
]
assert {k for k, _, _ in PROJECT_CHOICES} == set(PROJECT_TYPES)
assert {k for k, _ in GFA_SOURCES} == set(GFA_PROVENANCE)
TOKEN = re.compile(r"^[A-Za-z0-9_-]{12,32}$")
EMAIL = re.compile(r"^[^@\s<>\"']{1,64}@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$")
SIZE_BOUNDS = {"proposed": (150, 3000), "gfa": (400, 20000)}

INCLUDES = [
    "Page 1: the most consequential finding for your lot, in plain English, with your zoning, what is "
    "confirmed, potential constraints, open questions and three prioritized next steps.",
    "Page 2: a site map of the parcel outline, zoning and any mapped floodplain, floodway or historic "
    "district, with legend, scale, source and date.",
    "Page 3: the state and city ADU requirements we have researched, with your size compared against the "
    "verified formula where your inputs allow, and the items still to confirm.",
    "Page 4: an action plan: which city departments to contact, specific questions to ask, documents to "
    "gather and what to do before design, before permit and before construction.",
    "A technical appendix listing every source, record, retrieval date and data limitation.",
    "Review by a person before delivery.",
]
EXCLUDES = [
    "A determination that an ADU is allowed, or a permit or zoning opinion. Only the city decides.",
    "Legal, engineering, architectural or survey advice, or a site visit.",
    "A buildable footprint or design. Parcel lines are approximate assessor mapping, not a survey.",
    "Building code, septic, utility, deed restriction, HOA or condominium document review.",
    "Larger-ADU pathways (Newton's 1,200 and 1,500 sq ft options) beyond noting that they exist: their "
    "conditions have not been fully researched yet.",
]
DELIVERY = ("Proposed delivery: within 2 business days of payment, after a person reviews the report. "
            "If we cannot produce a reliable report for your property, we refund you in full.")

SCHEMA = """
CREATE TABLE IF NOT EXISTS intakes (
  token TEXT PRIMARY KEY, created_at TEXT NOT NULL, entered_address TEXT NOT NULL, municipality TEXT NOT NULL,
  matched_address TEXT NOT NULL, parcel_id TEXT, loc_id TEXT, unit TEXT, assessor_use TEXT, year_built INTEGER,
  project_type TEXT, proposed_sqft REAL, principal_gfa_sqft REAL, gfa_provenance TEXT, notes TEXT, email TEXT,
  order_id TEXT
);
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
ORDER_COLUMNS = {"parcel_id": "TEXT", "loc_id": "TEXT", "email": "TEXT", "notes": "TEXT", "terms_version": "TEXT"}
TERMS_VERSION = "draft-2026-12-06"

# --------------------------------------------------------------------------------------------- templates
BASE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>BuildCheck{% block t %}{% endblock %}</title>
<style>
:root{--ink:#17202e;--muted:#5a6475;--line:#dfe3ea;--soft:#f5f6f8;--accent:#1f4e5f;--warn:#8a5a00;--warnbg:#fdf6e7;--bad:#9b2c2c;--badbg:#fbeaea;--ok:#2f6f4e;--okbg:#eaf5ee}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;color:var(--ink);background:#fff}
.wrap{max-width:880px;margin:0 auto;padding:0 20px}
header.site{border-bottom:1px solid var(--line)}header.site .wrap{display:flex;justify-content:space-between;align-items:center;padding-top:14px;padding-bottom:14px}
.brand{font-weight:700;font-size:1.15rem;color:var(--accent);text-decoration:none;letter-spacing:-.01em}
.proto{font-size:.8rem;color:var(--muted)}
.banner{background:var(--warnbg);border-bottom:1px solid #ecd9a8;font-size:.85rem;padding:6px 0;color:#5c4400}
.banner.test{background:var(--badbg);border-color:#e7b9b9;color:var(--bad)}
main{padding:28px 0 40px}h1{font-size:1.9rem;line-height:1.2;margin:.2rem 0 .6rem;letter-spacing:-.015em}
h2{font-size:1.25rem;margin:2rem 0 .6rem;color:var(--accent)}h3{font-size:1.02rem;margin:1.1rem 0 .3rem}
p{margin:0 0 .8rem}.muted{color:var(--muted)}.small{font-size:.88rem}a{color:var(--accent)}
.lead{font-size:1.12rem;color:#2b3445}.price{font-size:2.1rem;font-weight:700;letter-spacing:-.02em}
.card{border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:14px 0;background:#fff}
.card.soft{background:var(--soft);border-color:var(--soft)}.card.ok{background:var(--okbg);border-color:#cfe6d7}
.card.warn{background:var(--warnbg);border-color:#ecd9a8}.card.bad{background:var(--badbg);border-color:#e7b9b9}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
@media (max-width:700px){.grid2,.grid3{grid-template-columns:1fr}h1{font-size:1.55rem}}
ul.clean{padding-left:1.1rem;margin:.3rem 0}ul.clean li{margin:.25rem 0}
ul.check li::marker{content:"✓  ";color:var(--ok)}ul.cross li::marker{content:"✕  ";color:var(--bad)}
label{display:block;font-weight:600;margin:1rem 0 .3rem}.hint{font-weight:400;color:var(--muted);font-size:.88rem;display:block}
input[type=text],input[type=email],input[type=number],select,textarea{font:inherit;padding:.55rem .65rem;width:100%;max-width:460px;border:1px solid #b9c0cc;border-radius:7px;background:#fff}
textarea{max-width:100%;min-height:80px}
.choice{display:flex;gap:.6rem;align-items:flex-start;border:1px solid var(--line);border-radius:8px;padding:.6rem .8rem;margin:.4rem 0;font-weight:400;max-width:620px}
.choice input{margin-top:.3rem}.choice b{display:block}
fieldset{border:0;padding:0;margin:0}legend{font-weight:600;margin:1rem 0 .3rem;padding:0}
button,.btn{display:inline-block;font:inherit;font-weight:600;padding:.7rem 1.3rem;margin-top:1.2rem;cursor:pointer;background:var(--accent);color:#fff;border:0;border-radius:8px;text-decoration:none}
.btn.secondary{background:#fff;color:var(--accent);border:1px solid var(--accent)}
.err{color:var(--bad);font-weight:600}
.steps{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 18px;padding:0;list-style:none;font-size:.85rem}
.steps li{padding:4px 10px;border-radius:99px;background:var(--soft);color:var(--muted)}.steps li.on{background:var(--accent);color:#fff}.steps li.done{background:var(--okbg);color:var(--ok)}
dl.kv{display:grid;grid-template-columns:max-content 1fr;gap:.35rem 1rem;margin:.2rem 0}dl.kv dt{color:var(--muted)}dl.kv dd{margin:0;font-weight:500}
.sample{display:block;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:10px;padding:14px}
.sample b{display:block;color:var(--ink)}.sample span{font-size:.9rem;color:var(--muted)}
.draft{border:2px dashed #c9a227;background:var(--warnbg);padding:10px 14px;border-radius:8px;margin-bottom:16px;font-weight:600;color:#5c4400}
footer{border-top:1px solid var(--line);padding:18px 0 30px;font-size:.85rem;color:var(--muted)}
footer a{margin-right:14px}
</style></head><body>
<div class="banner"><div class="wrap">Local prototype. Payments are simulated; nothing is charged and no email is sent.</div></div>
{% if test_mode %}<div class="banner test"><div class="wrap"><strong>TEST MODE:</strong> release gate bypassed for local testing. Orders are marked as test orders.</div></div>{% endif %}
<header class="site"><div class="wrap"><a class="brand" href="/">BuildCheck</a><span class="proto">ADU property research · Massachusetts</span></div></header>
<main><div class="wrap">{% block body %}{% endblock %}</div></main>
<footer><div class="wrap"><p>BuildCheck summarizes public records and researched rules that may matter for an accessory
dwelling unit. It does not determine whether an ADU is allowed and is not legal, engineering, survey or permitting
advice. Every report is reviewed by a person before delivery.</p>
<a href="/terms">Terms (draft)</a><a href="/refund">Refund policy (draft)</a><a href="/privacy">Privacy (draft)</a></div></footer>
</body></html>"""

STEPS = """{% macro steps(n) %}<ol class="steps">{% for s in ["Address", "Your project", "Review", "Checkout"] %}
<li class="{{ 'on' if loop.index == n else ('done' if loop.index < n else '') }}">{{ loop.index }}. {{ s }}</li>{% endfor %}</ol>{% endmacro %}"""

INDEX = """{% extends "base" %}{% from "steps" import steps %}{% block body %}
<p class="muted small" style="margin:0">Newton and Cambridge, Massachusetts</p>
<h1>Know what to ask before you design an ADU</h1>
<p class="lead">A property-specific research report on the public records and rules that may affect an accessory
dwelling unit on your lot: zoning, flood and historic mapping, the state and city requirements we have researched,
and a practical plan for your conversations with the city.</p>
<div class="grid2">
<div class="card soft"><div class="price">${{ price }}</div><p class="small muted" style="margin:0">One property, one report. {{ delivery }}</p></div>
<div class="card soft"><b>Markets</b><ul class="clean small">{% for m in markets %}<li><strong>{{ m.name }}</strong>:
{% if m.allowed %}taking orders{% elif test_mode %}not yet taking orders (test orders allowed){% else %}not yet taking orders{% endif %}</li>{% endfor %}</ul></div>
</div>

<h2 id="start">Start with your address</h2>
{{ steps(1) }}
{% if error %}<p class="err" role="alert">{{ error }}</p>{% endif %}
<form method="post" action="/start">
<label for="address">Street address <span class="hint">House number and street, e.g. 22 Lake Ave</span></label>
<input type="text" id="address" name="address" required maxlength="120" autocomplete="street-address" value="{{ f.address }}">
<label for="municipality">City</label>
<select id="municipality" name="municipality">{% for m in markets %}<option{% if f.municipality == m.name %} selected{% endif %}>{{ m.name }}</option>{% endfor %}
<option value="Other"{% if f.municipality == 'Other' %} selected{% endif %}>Somewhere else</option></select>
<p class="small muted" style="margin-top:.6rem">We look the address up in the state's address and parcel records before
asking anything else. If we cannot match it to exactly one property, we will tell you and nothing is saved.</p>
<button type="submit">Find my property</button></form>

<h2>Sample reports</h2>
<div class="grid3">{% for s, title, sub in samples %}<div class="sample"><b>{{ title }}</b><span>{{ sub }}</span><br><span class="small"><a href="/samples/{{ s }}.pdf">PDF</a> · <a href="/samples/{{ s }}.html">Web page</a></span></div>{% endfor %}</div>
<p class="small muted">Samples are generated from recorded public data and have not yet been professionally reviewed.</p>

<div class="grid2">
<div><h2>What you get</h2><ul class="clean check small">{% for i in includes %}<li>{{ i }}</li>{% endfor %}</ul></div>
<div><h2>What it is not</h2><ul class="clean cross small">{% for i in excludes %}<li>{{ i }}</li>{% endfor %}</ul></div>
</div>{% endblock %}"""

NOMATCH = """{% extends "base" %}{% from "steps" import steps %}{% block t %}: address not verified{% endblock %}{% block body %}
{{ steps(1) }}
<h1>{{ title }}</h1>
<div class="card {{ tone }}"><p>{{ message }}</p>
{% if suggestions %}<p style="margin-bottom:.2rem">The state's address records list these similar addresses. We do not substitute them automatically:</p>
<ul class="clean">{% for s in suggestions %}<li>{{ s }}</li>{% endfor %}</ul>{% endif %}
<p class="small" style="margin:0">Nothing was saved and nothing was charged.</p></div>
{% if reasons %}<div class="card soft small"><strong>Release checks not yet passed (shown in this local prototype only):</strong>
<ul class="clean">{% for r in reasons %}<li>{{ r }}</li>{% endfor %}</ul></div>{% endif %}
<a class="btn secondary" href="/#start">Try another address</a>{% endblock %}"""

DETAILS = """{% extends "base" %}{% from "steps" import steps %}{% block t %}: your project{% endblock %}{% block body %}
{{ steps(2) }}
<div class="card ok"><b>We found your property</b>
<dl class="kv small" style="margin-top:.4rem"><dt>Address</dt><dd>{{ i.matched_address }}</dd><dt>City</dt><dd>{{ i.municipality|title }}</dd>
{% if i.parcel_id %}<dt>Parcel</dt><dd>{{ i.parcel_id }}</dd>{% endif %}{% if facts.use %}<dt>Assessor use</dt><dd>{{ facts.use }}</dd>{% endif %}
{% if facts.year %}<dt>Year built</dt><dd>{{ facts.year }}</dd>{% endif %}</dl>
{% if i.unit %}<p class="small" style="margin:.5rem 0 0">You entered unit "{{ i.unit }}". ADU questions apply to the whole lot, so the report covers the parcel, not a single unit.</p>{% endif %}
<p class="small muted" style="margin:.5rem 0 0">Not your property? <a href="/#start">Enter a different address</a>.</p></div>

<h1>Tell us about your project</h1>
{% if error %}<p class="err" role="alert">{{ error }}</p>{% endif %}
<form method="post" action="/intake/{{ i.token }}/details">
<fieldset><legend>What kind of ADU are you considering?</legend>
{% for k, label, desc in project_choices %}<label class="choice"><input type="radio" name="project_type" value="{{ k }}" required{% if f.project_type == k %} checked{% endif %}><span><b>{{ label }}</b>{{ desc }}</span></label>{% endfor %}</fieldset>

<label for="proposed_sqft">Approximate ADU size, sq ft <span class="hint">An estimate is fine. We use it to show how your plan compares with the size limits we have verified.</span></label>
<input type="number" id="proposed_sqft" name="proposed_sqft" min="{{ bounds.proposed[0] }}" max="{{ bounds.proposed[1] }}" required value="{{ f.proposed_sqft }}">

<fieldset><legend>Main house floor area</legend>
<p class="small muted" style="margin:0 0 .4rem">ADU size limits are often a share of the main house's gross floor area, as the regulations measure it.
That figure is often not on public records, so you don't need to make one up: if you don't know it, the report explains what to measure and how the limit would work.</p>
<label class="choice"><input type="radio" name="gfa_known" value="no"{% if f.gfa_known != 'yes' %} checked{% endif %}><span><b>I don't know it yet</b>The report shows what you would need and how to get it.</span></label>
<label class="choice"><input type="radio" name="gfa_known" value="yes"{% if f.gfa_known == 'yes' %} checked{% endif %}><span><b>I have a figure</b>Enter it below and tell us where it comes from.</span></label>
<label for="principal_gfa_sqft">Main house gross floor area, sq ft <span class="hint">Only if you chose "I have a figure".</span></label>
<input type="number" id="principal_gfa_sqft" name="principal_gfa_sqft" min="{{ bounds.gfa[0] }}" max="{{ bounds.gfa[1] }}" value="{{ f.principal_gfa_sqft }}">
<label for="gfa_provenance">Where the figure comes from</label>
<select id="gfa_provenance" name="gfa_provenance"><option value="">Choose…</option>{% for k, label in gfa_sources %}<option value="{{ k }}"{% if f.gfa_provenance == k %} selected{% endif %}>{{ label }}</option>{% endfor %}</select>
<span class="hint">Assessor figures usually measure living area, not regulatory floor area, so they are shown as indicative only.</span></fieldset>

<label for="notes">Anything else we should know? <span class="hint">Optional, up to 500 characters. For example, an existing garage you might convert.</span></label>
<textarea id="notes" name="notes" maxlength="500">{{ f.notes }}</textarea>

<label for="email">Email for delivery <span class="hint">Used only to deliver this report and contact you about this order. In this prototype nothing is sent.</span></label>
<input type="email" id="email" name="email" required maxlength="254" autocomplete="email" value="{{ f.email }}">
<br><button type="submit">Review my order</button></form>{% endblock %}"""

REVIEW = """{% extends "base" %}{% from "steps" import steps %}{% block t %}: review{% endblock %}{% block body %}
{{ steps(3) }}
<h1>Review your order</h1>
{% if error %}<p class="err" role="alert">{{ error }}</p>{% endif %}
<div class="card"><dl class="kv">
<dt>Property</dt><dd>{{ i.matched_address }}, {{ i.municipality|title }}{% if i.parcel_id %} · parcel {{ i.parcel_id }}{% endif %}</dd>
<dt>ADU type</dt><dd>{{ project_label }}</dd>
<dt>Approximate size</dt><dd>{{ "{:,.0f}".format(i.proposed_sqft) }} sq ft</dd>
<dt>Main house floor area</dt><dd>{% if i.principal_gfa_sqft %}{{ "{:,.0f}".format(i.principal_gfa_sqft) }} sq ft ({{ gfa_label }}){% else %}Not provided: the report explains what to measure{% endif %}</dd>
{% if i.notes %}<dt>Notes</dt><dd>{{ i.notes }}</dd>{% endif %}
<dt>Delivery email</dt><dd>{{ i.email }}</dd></dl>
<a class="small" href="/intake/{{ i.token }}/details">Change project details</a></div>
{% if market_note %}<div class="card warn small">{{ market_note }}</div>{% endif %}
<div class="grid2">
<div><h2>Your report includes</h2><ul class="clean check small">{% for x in includes %}<li>{{ x }}</li>{% endfor %}</ul></div>
<div><h2>It does not include</h2><ul class="clean cross small">{% for x in excludes %}<li>{{ x }}</li>{% endfor %}</ul></div>
</div>
<div class="card soft"><b>Delivery and refunds</b><p class="small" style="margin:.3rem 0 0">{{ delivery }} See the <a href="/refund">refund policy</a>.</p></div>
<form method="post" action="/intake/{{ i.token }}/order">
<label class="choice"><input type="checkbox" name="accept" value="yes" required><span>I understand this report summarizes public records and researched rules, is not a determination that an ADU is allowed, and I accept the <a href="/terms">terms</a>, <a href="/refund">refund policy</a> and <a href="/privacy">privacy notice</a>.</span></label>
<div class="price" style="margin-top:1rem">${{ price }}</div>
<button type="submit">Continue to checkout (simulated)</button></form>{% endblock %}"""

ORDER = """{% extends "base" %}{% from "steps" import steps %}{% block t %}: order{% endblock %}{% block body %}
{{ steps(4 if o.status == 'awaiting_payment' else 5) }}
<h1>{% if o.status == 'awaiting_payment' %}Checkout{% else %}Order status{% endif %}</h1>
{% if o.test_mode %}<p class="err">Test order.</p>{% endif %}
<div class="card"><strong>Status:</strong> {{ status_text }}<br>
<span class="small muted">Order {{ o.id }} · {{ o.municipality|title }} · {{ o.project_type }} ADU{% if o.proposed_sqft %} · {{ "{:,.0f}".format(o.proposed_sqft) }} sq ft{% endif %}</span></div>
{% if o.status == 'awaiting_payment' %}
<div class="card soft"><p style="margin:0">Total: <span class="price">${{ price }}</span></p>
<p class="small muted">This prototype has no payment provider and no card field. The button below records a simulated payment only.</p>
<form method="post" action="/order/{{ o.id }}/pay"><input type="hidden" name="payment_key" value="{{ o.payment_key }}">
<button type="submit">Simulate payment (nothing is charged)</button></form></div>
{% else %}<div class="card soft small"><b>What happens next</b><ol class="clean"><li>We run the public-record research for your parcel.</li>
<li>A person reviews the draft against the sources.</li><li>We email the reviewed report. {{ delivery }}</li></ol></div>{% endif %}
<h2>History</h2><ul class="clean small">{% for e in events %}<li>{{ e.at }}: {{ e.status|replace('_',' ') }}{% if e.note %} ({{ e.note }}){% endif %}</li>{% endfor %}</ul>
<p class="small muted">Keep this page's link; in this prototype it is the only way to see the order.</p>{% endblock %}"""

DRAFT_NOTE = ("DRAFT for owner and legal review. Not in effect. BuildCheck is not yet selling reports; this text "
              "is a proposal and has not been reviewed by a lawyer.")

TERMS = """{% extends "base" %}{% block t %}: terms (draft){% endblock %}{% block body %}
<div class="draft">{{ draft }}</div><h1>Terms of service (draft)</h1>
<h3>What BuildCheck provides</h3><p>A research report summarizing public records (parcel, zoning, flood, historic
and water-supply mapping) and the state and city accessory dwelling unit rules BuildCheck has researched, for one
property you identify. Each report is reviewed by a person before delivery.</p>
<h3>What it is not</h3><p>The report is not a zoning determination, permit, legal opinion, survey, engineering or
architectural advice. Only the municipality and other authorities decide whether an ADU is allowed. Parcel lines
are approximate assessor mapping. Public data can be out of date or wrong; the report shows the source and
retrieval date of each item so you can check it.</p>
<h3>Your information</h3><p>You are responsible for the accuracy of the address and project details you provide.
Figures you supply, such as floor area, are used as given and are labelled with the source you name.</p>
<h3>Price and payment</h3><p>The price is shown before checkout. [Owner to confirm: price, taxes, payment
processor.]</p>
<h3>Delivery</h3><p>{{ delivery }} [Owner to confirm the delivery window and what happens if review takes
longer.]</p>
<h3>Refunds</h3><p>See the <a href="/refund">refund policy</a>.</p>
<h3>Liability</h3><p>[Owner and counsel to draft: limitation of liability, no warranty of fitness for a
particular purpose, governing law (Massachusetts), dispute resolution.]</p>
<h3>Changes</h3><p>[Owner to confirm how terms changes are communicated.] Version: {{ version }}.</p>{% endblock %}"""

REFUND = """{% extends "base" %}{% block t %}: refund policy (draft){% endblock %}{% block body %}
<div class="draft">{{ draft }}</div><h1>Refund policy (proposed)</h1>
<h3>Full refund if we cannot produce your report</h3><p>If BuildCheck cannot produce a reliable report for your
property, we refund the full price automatically, without you having to ask. This includes when:</p>
<ul class="clean"><li>the address cannot be matched to exactly one parcel after checkout, or the parcel turns out to
be outside a supported municipality;</li><li>a required public data source is unavailable or returns data we cannot
use, and we cannot complete the research within the delivery window;</li><li>the reviewer finds that the report
cannot be completed accurately (for example, conflicting records that cannot be reconciled from public
sources);</li><li>we do not deliver within the stated delivery window, unless you agree to wait.</li></ul>
<h3>Other refunds</h3><p>You can cancel for a full refund at any time before research starts. After delivery, if the
report contains a factual error about your property's public records that we cannot correct, we refund in full.
[Owner to decide: whether to offer a satisfaction refund for a limited period after delivery.]</p>
<h3>How refunds are paid</h3><p>Refunds go back to the original payment method. [Owner to confirm processing
time with the payment processor.]</p>
<p class="small muted">Version: {{ version }}.</p>{% endblock %}"""

PRIVACY = """{% extends "base" %}{% block t %}: privacy (draft){% endblock %}{% block body %}
<div class="draft">{{ draft }}</div><h1>Privacy notice (draft)</h1>
<h3>What we collect</h3><ul class="clean"><li>The property address and city you enter, and the matched parcel
identifier.</li><li>Your project details (ADU type, size, floor area and its source, optional notes).</li><li>Your
email address, used to deliver the report and contact you about the order.</li><li>Payment confirmation from the
payment processor. BuildCheck does not see or store card numbers. [Not active: payments are simulated.]</li></ul>
<h3>What we do not collect</h3><p>No analytics, advertising or tracking scripts. Property-owner names, mailing
addresses and valuations are not requested from public data sources and do not appear in reports.</p>
<h3>How we use it</h3><p>Only to research your property, review and deliver the report, handle refunds and answer
your questions. We do not sell or share your information. Address lookups are sent to the public MassGIS address and
parcel services and to the municipal and state map services listed in the report, as part of the research.</p>
<h3>Logs</h3><p>Server logs record the request method, page and status code only, not addresses, emails or order
identifiers.</p>
<h3>Retention</h3><p>Unfinished address checks are discarded after 24 hours. [Owner to decide: how long orders and
reports are kept, and how customers can ask for deletion.]</p>
<h3>Contact</h3><p>[Owner to add a contact address.]</p>
<p class="small muted">Version: {{ version }}.</p>{% endblock %}"""

ENV = Environment(loader=DictLoader({"base": BASE, "steps": STEPS, "index": INDEX, "nomatch": NOMATCH,
                                     "details": DETAILS, "review": REVIEW, "order": ORDER, "terms": TERMS,
                                     "refund": REFUND, "privacy": PRIVACY}),
                  autoescape=select_autoescape(default=True))


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def test_mode_enabled() -> bool:
    return os.environ.get("BUILDCHECK_STOREFRONT_TEST_MODE") == "1"


def default_fetcher() -> Fetcher:
    replay = os.environ.get("BUILDCHECK_STOREFRONT_REPLAY")
    return Fetcher(replay_dir=Path(replay)) if replay else Fetcher(retries=2, timeout=20)


class Store:
    def __init__(self, path: Path = DB_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        have = {r["name"] for r in self.db.execute("PRAGMA table_info(orders)")}
        with self.db:
            for col, typ in ORDER_COLUMNS.items():
                if col not in have:
                    self.db.execute(f"ALTER TABLE orders ADD COLUMN {col} {typ}")

    # intakes: a verified address waiting for project details; never an order until checkout
    def new_intake(self, entered, municipality, matched, parcel_id, loc_id, unit, use=None, year=None) -> str:
        tok = secrets.token_urlsafe(16)
        with self.db:
            self.db.execute("INSERT INTO intakes (token, created_at, entered_address, municipality, matched_address,"
                            " parcel_id, loc_id, unit, assessor_use, year_built) VALUES (?,?,?,?,?,?,?,?,?,?)",
                            (tok, now(), entered, municipality, matched, parcel_id, loc_id, unit, use, year))
        return tok

    def intake(self, tok):
        row = self.db.execute("SELECT * FROM intakes WHERE token=?", (tok,)).fetchone()
        if row is None or datetime.fromisoformat(row["created_at"]) < datetime.now(timezone.utc) - INTAKE_TTL:
            return None
        return row

    def update_intake(self, tok, **kw):
        cols = ", ".join(f"{k}=?" for k in kw)
        with self.db:
            self.db.execute(f"UPDATE intakes SET {cols} WHERE token=?", (*kw.values(), tok))

    def purge_intakes(self) -> int:
        cutoff = (datetime.now(timezone.utc) - INTAKE_TTL).isoformat(timespec="seconds")
        with self.db:
            return self.db.execute("DELETE FROM intakes WHERE created_at < ?", (cutoff,)).rowcount

    def create(self, address, municipality, project_type, proposed, gfa, prov, test_mode, parcel_id=None,
               loc_id=None, email=None, notes=None) -> str:
        oid = secrets.token_urlsafe(12)
        with self.db:
            self.db.execute("INSERT INTO orders (id, created_at, address, municipality, project_type, proposed_sqft,"
                            " principal_gfa_sqft, gfa_provenance, price_cents, status, payment_key, test_mode,"
                            " parcel_id, loc_id, email, notes, terms_version)"
                            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            (oid, now(), address, municipality, project_type, proposed, gfa, prov, PRICE_CENTS,
                             "awaiting_payment", secrets.token_urlsafe(16), int(test_mode), parcel_id, loc_id,
                             email, notes, TERMS_VERSION))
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
    return [{"name": key.title(), "allowed": gate.check_release(key).allowed} for key in SUPPORTED]


def _suggestions(res, muni) -> list[str]:
    out = []
    for c in res.candidates:
        if c.get("match_addr") and (c.get("city") or "").upper() == muni and c.get("type") in ("PointAddress",
                                                                                               "Subaddress"):
            s = re.sub(r",\s*MA.*$", "", c["match_addr"]).title()
            if s not in out:
                out.append(s)
    return out[:3]


def _nomatch_message(res, muni) -> tuple[str, str]:
    r = res.reason or ""
    town = muni.title()
    if res.status == "ambiguous":
        return ("We couldn't tie this address to a single property",
                "The state's records connect this address to more than one parcel, or the parcel's assessor address "
                "differs from what you entered. A report has to be tied to exactly one parcel, so we can't offer one "
                "for this address online. If you think this is a records error, the city assessor can confirm the "
                "parcel.")
    if "different municipality" in r:
        return ("This address appears to be in another municipality",
                f"The parcel at this address point is not in {town}. Check the city you selected.")
    if "inside a tax parcel" in r:
        return ("We couldn't find a parcel at this address",
                "The address exists in the state's address records but does not fall inside a tax parcel.")
    return ("We couldn't verify this address",
            f"We could not find this exact address in the state's address records for {town}. Check the house "
            "number, street spelling and suffix (for example Ave or St), and the city.")


class App:
    def __init__(self, store: Store | None = None, fetcher_factory=None):
        self.store = store or Store()
        self.fetcher_factory = fetcher_factory or default_fetcher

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
        return status, None, ENV.get_template(name).render(
            test_mode=test_mode_enabled(), price=PRICE_CENTS // 100, delivery=DELIVERY, includes=INCLUDES,
            excludes=EXCLUDES, draft=DRAFT_NOTE, version=TERMS_VERSION, **ctx).encode()

    def form(self, environ) -> dict:
        n = int(environ.get("CONTENT_LENGTH") or 0)
        raw = environ["wsgi.input"].read(min(n, 10_000)).decode("utf-8", "replace")
        return {k: v[0] for k, v in parse_qs(raw).items()}

    @staticmethod
    def redirect(loc):
        return "303 See Other", [("Location", loc), ("Content-Type", "text/plain")], b""

    def index(self, f=None, error=None, status="200 OK"):
        return self.render("index", status, markets=market_status(), samples=SAMPLES, f=f or {}, error=error)

    def route(self, method, path, environ):
        if method == "GET":
            if path == "/":
                return self.index()
            if path in ("/terms", "/refund", "/privacy"):
                return self.render(path[1:])
            if path.startswith("/samples/"):
                return self.sample(path[len("/samples/"):])
        if path == "/start" and method == "POST":
            return self.start(self.form(environ))
        m = re.fullmatch(r"/intake/([^/]+)/(details|review|order)", path)
        if m and TOKEN.match(m.group(1)):
            i = self.store.intake(m.group(1))
            if i is None:
                return self.render("nomatch", "404 Not Found", title="This order form has expired",
                                   message="Address checks are kept for 24 hours. Please start again.", tone="warn",
                                   suggestions=[], reasons=[])
            step = m.group(2)
            if step == "details":
                return self.details(i, self.form(environ) if method == "POST" else None)
            if step == "review" and method == "GET":
                return self.review(i)
            if step == "order" and method == "POST":
                return self.place(i, self.form(environ))
        m = re.fullmatch(r"/order/([^/]+)(/pay)?", path)
        if m and TOKEN.match(m.group(1)):
            oid = m.group(1)
            if m.group(2) and method == "POST":
                return self.pay(oid, self.form(environ).get("payment_key"))
            if not m.group(2) and method == "GET":
                return self.order(oid)
        return "404 Not Found", None, b"not found"

    def sample(self, name):
        stem, _, ext = name.rpartition(".")
        if stem not in {s for s, _, _ in SAMPLES} or ext not in ("html", "pdf"):
            return "404 Not Found", None, b"not found"
        p = SAMPLES_DIR / f"{stem}.{ext}"
        if not p.exists():
            return "404 Not Found", None, b"not found"
        ctype = "application/pdf" if ext == "pdf" else "text/html; charset=utf-8"
        return "200 OK", [("Content-Type", ctype)], p.read_bytes()

    # step 1: address -> exactly one parcel, then the release gate
    def start(self, f):
        address = re.sub(r"\s+", " ", f.get("address", "")).strip()
        if not address or len(address) > 120:
            return self.index(f, "Please enter a street address.", "400 Bad Request")
        try:
            muni, cfg = municipality_gate(f.get("municipality", ""))
        except AddressError as e:
            return self.render("nomatch", "403 Forbidden", title="BuildCheck does not cover this location yet",
                               message=f"{e}. BuildCheck currently researches properties in "
                                       f"{' and '.join(s.title() for s in SUPPORTED)}.",
                               tone="warn", suggestions=[], reasons=[])
        try:
            parsed = parse_address(address)
        except AddressError:
            return self.index(f, "Please enter the house number and street, for example 22 Lake Ave.",
                              "400 Bad Request")
        try:
            res = parcels.resolve(self.fetcher_factory(), address, muni, cfg["town_id"])
        except (SourceError, OSError):
            return self.render("nomatch", "503 Service Unavailable", title="We couldn't check your address right now",
                               message="The state's address and parcel service did not respond. Please try again "
                                       "later.", tone="warn", suggestions=[], reasons=[])
        if res.status != "resolved":
            title, msg = _nomatch_message(res, muni)
            return self.render("nomatch", "422 Unprocessable Entity", title=title, message=msg, tone="bad",
                               suggestions=_suggestions(res, muni) if res.status == "not_found" else [], reasons=[])
        rec = res.records[0]
        # The normalized address that matched both the state address point and the assessor record exactly.
        matched = parsed.line.title()
        g = gate.check_release(muni)
        if not g.allowed and not test_mode_enabled():
            return self.render("nomatch", "403 Forbidden", title=f"Address verified, but we're not taking orders "
                               f"for {muni.title()} yet", tone="warn", suggestions=[], reasons=g.reasons,
                               message=f"We matched {matched} to one parcel. BuildCheck reports for {muni.title()} "
                                       "are not yet available because launch checks are still open.")
        year = rec.get("YEAR_BUILT")
        tok = self.store.new_intake(address, muni, matched, rec.get("MAP_PAR_ID"), res.loc_id, parsed.unit,
                                    (rec.get("USE_DESC") or "").strip().title() or None,
                                    year if isinstance(year, int) and year > 1600 else None)
        return self.redirect(f"/intake/{tok}/details")

    @staticmethod
    def _facts(i):
        return {"use": i["assessor_use"], "year": i["year_built"]}

    # step 2: project details and email
    def details(self, i, f):
        ctx = dict(i=dict(i), facts=self._facts(i), project_choices=PROJECT_CHOICES, gfa_sources=GFA_SOURCES,
                   bounds=SIZE_BOUNDS)
        if f is None:
            prev = dict(i)
            f = {k: (prev.get(k) if prev.get(k) is not None else "") for k in
                 ("project_type", "notes", "email", "gfa_provenance")}
            for k in ("proposed_sqft", "principal_gfa_sqft"):
                f[k] = f"{prev[k]:.0f}" if prev.get(k) else ""
            f["gfa_known"] = "yes" if prev.get("principal_gfa_sqft") else "no"
            return self.render("details", f=f, error=None, **ctx)
        err = None
        try:
            ptype = f.get("project_type")
            if ptype not in PROJECT_TYPES:
                raise ValueError("choose the kind of ADU")
            proposed = _num(f.get("proposed_sqft"))
            lo, hi = SIZE_BOUNDS["proposed"]
            if proposed is None or not lo <= proposed <= hi:
                raise ValueError(f"enter an approximate ADU size between {lo:,} and {hi:,} sq ft")
            gfa = prov = None
            if f.get("gfa_known") == "yes":
                gfa, prov = _num(f.get("principal_gfa_sqft")), f.get("gfa_provenance") or None
                lo, hi = SIZE_BOUNDS["gfa"]
                if gfa is None or not lo <= gfa <= hi:
                    raise ValueError(f"enter the main house floor area between {lo:,} and {hi:,} sq ft, or choose "
                                     "\"I don't know it yet\"")
                if prov not in GFA_PROVENANCE:
                    raise ValueError("tell us where the floor area figure comes from")
            validate_inputs(ptype, proposed, gfa, prov)
            notes = re.sub(r"\s+", " ", f.get("notes", "")).strip()[:500] or None
            email = (f.get("email") or "").strip()
            if len(email) > 254 or not EMAIL.match(email):
                raise ValueError("enter a valid email address")
        except ValueError as e:
            err = f"Please check the form: {e}."
        if err:
            return self.render("details", "400 Bad Request", f=f, error=err, **ctx)
        self.store.update_intake(i["token"], project_type=ptype, proposed_sqft=proposed, principal_gfa_sqft=gfa,
                                 gfa_provenance=prov, notes=notes, email=email)
        return self.redirect(f"/intake/{i['token']}/review")

    def _ready(self, i):
        return i["project_type"] and i["proposed_sqft"] and i["email"]

    # step 3: review, includes/excludes, terms
    def review(self, i, error=None, status="200 OK"):
        if not self._ready(i):
            return self.redirect(f"/intake/{i['token']}/details")
        label = next(lb for k, lb, _ in PROJECT_CHOICES if k == i["project_type"])
        gfa_label = dict(GFA_SOURCES).get(i["gfa_provenance"], "")
        note = None
        if i["municipality"] == "CAMBRIDGE":
            note = ("Cambridge's local ADU provisions are not yet covered: your report will show the state rules, "
                    "your mapped zoning and overlays, and will clearly mark the local rules as still to confirm.")
        return self.render("review", status, i=dict(i), project_label=label, gfa_label=gfa_label,
                           market_note=note, error=error)

    # step 4: create the order (gate re-checked), then mock checkout
    def place(self, i, f):
        if not self._ready(i):
            return self.redirect(f"/intake/{i['token']}/details")
        if i["order_id"]:
            return self.redirect(f"/order/{i['order_id']}")
        if f.get("accept") != "yes":
            return self.review(i, "Please confirm that you have read and accept the terms to continue.",
                               "400 Bad Request")
        g = gate.check_release(i["municipality"])
        if not g.allowed and not test_mode_enabled():
            return self.render("nomatch", "403 Forbidden", title="Orders are paused for this market",
                               message="BuildCheck is not taking orders here right now.", tone="warn",
                               suggestions=[], reasons=g.reasons)
        oid = self.store.create(i["matched_address"], i["municipality"], i["project_type"], i["proposed_sqft"],
                                i["principal_gfa_sqft"], i["gfa_provenance"], test_mode_enabled(),
                                parcel_id=i["parcel_id"], loc_id=i["loc_id"], email=i["email"], notes=i["notes"])
        self.store.update_intake(i["token"], order_id=oid)
        return self.redirect(f"/order/{oid}")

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
            return self.render("nomatch", "403 Forbidden", title="Orders are paused for this market",
                               message="Nothing was charged.", tone="warn", suggestions=[],
                               reasons=gate.check_release(o["municipality"]).reasons)
        outcome, detail = self.store.mock_pay(oid, key)
        if outcome in ("paid", "duplicate"):
            return self.redirect(f"/order/{oid}")
        return "409 Conflict", None, f"payment not recorded: {escape(detail)}".encode()


class QuietHandler(WSGIRequestHandler):
    """Log method, route pattern and status only: never query strings, bodies, tokens or order ids."""

    def log_request(self, code="-", size="-"):
        path = self.path.split("?", 1)[0]
        path = re.sub(r"^/(order|intake)/[^/]+", r"/\1/<id>", path)
        sys.stderr.write(f"{self.command} {path} {code}\n")


def serve(host=HOST, port=PORT, replay=None):
    if host != HOST:
        raise SystemExit("refusing to bind to anything but 127.0.0.1: this prototype is local-only")
    factory = (lambda: Fetcher(replay_dir=Path(replay))) if replay else None
    with make_server(host, port, App(fetcher_factory=factory), handler_class=QuietHandler) as httpd:
        print(f"BuildCheck local prototype on http://{host}:{port} (mock payments; test mode "
              f"{'ON' if test_mode_enabled() else 'off'}; address lookups {'replayed' if replay else 'live'})")
        httpd.serve_forever()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="buildcheck.storefront")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--host", default=HOST)
    s.add_argument("--port", type=int, default=PORT)
    s.add_argument("--replay", help="serve address lookups from recorded responses in this directory")
    sub.add_parser("orders")
    sub.add_parser("purge-intakes")
    a = sub.add_parser("advance")
    a.add_argument("order_id")
    a.add_argument("status", choices=STATUSES)
    a.add_argument("--note")
    args = p.parse_args(argv)
    if args.cmd == "serve":
        serve(args.host, args.port, args.replay)
        return 0
    store = Store()
    if args.cmd == "orders":
        for o in store.db.execute("SELECT id, created_at, municipality, project_type, status, test_mode FROM orders"):
            print(f"{o['id']}  {o['created_at']}  {o['municipality']:10} {o['project_type']:9} {o['status']}"
                  f"{'  [test]' if o['test_mode'] else ''}")
        return 0
    if args.cmd == "purge-intakes":
        print(f"removed {store.purge_intakes()} expired address checks")
        return 0
    try:
        store.advance(args.order_id, args.status, args.note)
    except (KeyError, ValueError) as e:
        print(f"not changed: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
