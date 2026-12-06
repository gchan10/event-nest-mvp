# 05 Storefront prototype review

`buildcheck/storefront.py` (source in `06_ENGINEERING/source/`) is a **local-only prototype**. It has never been
deployed, has no payment provider and cannot charge anyone. The screenshots were taken on {{GENERATED}} from two
throwaway local servers on 127.0.0.1, each with a temporary database:

- one with the **release gate enforced** (the real configuration);
- one in **TEST MODE** (gate bypassed, every page labelled), used only to show checkout and order status, because the real gate refuses every order.

## Screens (desktop 1280 px and mobile iPhone 13 emulation)

| # | Screen | Mode | Files |
|---|---|---|---|
| 01 | Landing page: value proposition, $79 price, market status, sample report links, intake form | gate | `desktop_01_*`, `mobile_01_*` |
| 02 | Address and project intake, filled in | gate | `*_02_intake_filled.png` |
| 03 | Supported market, release gate closed: Newton | gate | `*_03_release_gate_blocked_newton.png` |
| 04 | Supported market, release gate closed: Cambridge | gate | `*_04_release_gate_blocked_cambridge.png` |
| 05 | Unsupported market ("Somewhere else") | gate | `*_05_unsupported_market.png` |
| 06 | Input validation error (GFA without provenance) | gate | `*_06_input_validation_error.png` |
| 07 | Sample report preview (first screen of the 22 Lake Ave HTML sample) | gate | `*_07_sample_report_preview_first_screen.png` |
| 08 | Landing in TEST MODE | test | `*_08_test_mode_landing.png` |
| 09 | Mock checkout (awaiting payment) | test | `*_09_mock_checkout_awaiting_payment.png` |
| 10 | Order confirmation and status after simulated payment | test | `*_10_order_confirmation_status_paid.png` |

`STOREFRONT_COPY.md` holds the exact visible text of every screen. `server_request_log.txt` shows what the
server logs: method, route pattern and status only, with no addresses or order IDs.

## Simulated, incomplete or not production-ready

| Area | Current state | Needed for production |
|---|---|---|
| Payment | **Simulated.** "Simulate payment" button; idempotency key per order; no card entry; no provider | Stripe Checkout (test mode first), verified webhook, refunds |
| Hosting | Python stdlib `wsgiref` on 127.0.0.1; refuses other hosts | Real WSGI server, TLS, domain, hosting decision (owner approval required) |
| Address check before payment | **Not done.** Intake validates the form and market only. Parcel resolution runs later (CLI), so a customer could pay for an address that resolves "not found" or "ambiguous" | Run parcel resolution at intake (cheap: 2 requests, about 1 s) and refuse unresolved addresses before payment |
| Fulfilment link | **None.** A paid order does not trigger research. The operator runs the CLI and advances status manually (`python -m buildcheck.storefront advance`) | Queue or manual runbook; report storage; delivery |
| Delivery | None. No email is sent (by design: no email without approval) | Manual email by the operator at first |
| Customer contact | **No email field is collected**, so delivery is impossible without adding one | Email capture plus consent copy |
| Order access | Unguessable order URL only; no account | Acceptable for a pilot |
| Legal pages | **No terms of sale, refund policy or privacy policy** | Required before taking money |
| Security | Autoescaping, CSP, no-store, no third-party scripts, POST for addresses. **No CSRF token, no rate limiting** | Add before public exposure |
| Storage | Local SQLite in `out/` (gitignored) | Managed storage and backups |
| Analytics | None (by design) | Privacy-safe funnel counts (visits, checkout starts, paid) per the handoff, without addresses |
| Market list | Newton, Cambridge, "Somewhere else". Boston cannot be selected in the UI (blocked server-side as excluded) | As is |
| Copy | Says "a reviewed report"; reports are reviewed only once the workflow is used. Shows "Release checks not yet passed" with internal reasons (the copy notes it appears in this local prototype only) | Customer-safe wording; hide internal reasons |
| Samples | Linked samples are unreviewed drafts with the DRAFT banner | Use approved samples once reviewed |
| Pricing | Fixed $79 constant (`PRICE_CENTS`) | $79-129 test plan per the handoff |
