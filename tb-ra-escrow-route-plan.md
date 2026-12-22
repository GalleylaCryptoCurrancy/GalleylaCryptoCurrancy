# TB-RA readiness — escrow-option x402 route (honest gap, 22 Dec 2026)

Task: live paid API route with Timotheia escrow option for orders of $5+,
listed in a public agent marketplace / x402 discovery catalog, 99% uptime
over 30 days, 20 paid calls from 6+ payers outside us (each with 10+ prior
public x402 payments), escrow used. Reward $60, 2 slots.

## What we actually have today (verified 22 Dec 2026, unpaid GET → HTTP 402)

| Route | Price | Scheme | Catalog |
|---|---|---|---|
| https://freeday-x402.onecorporation8888.workers.dev/api/base/address-risk | $0.005 USDC Base | exact | Bazaar-active (settlement 21 Dec) |
| https://freeday-x402.onecorporation8888.workers.dev/api/base/token-risk | $0.01 USDC Base | exact | Bazaar-active (settlement 21 Dec) |

Paid calls so far: 2 self-pays ($0.015 total, returned) — invalid for this
task ("calls from your own wallets"). External buyers: 0.

## Gap vs the task, quantified

1. **Order size:** escrow option must cover orders of $5+. Our routes are
   $0.005/$0.01 — 1,000×/500× below the threshold. A $5+ product does not
   exist yet (candidate: bundled deep-risk report, 500–1,000 calls' worth of
   analysis in one deliverable).
2. **Escrow option:** not implemented. Routes advertise `exact` only; no
   agreement URI, no escrow verification leg.
3. **30 days / 99% uptime:** routes live since ~21 Dec 2026 (≈1 day). The
   30-day clock for an escrow route has not started; earliest completion is
   30 days after such a route actually ships.
4. **20 paid calls / 6+ experienced payers:** 0 external paid calls today.
   Each payer also needs 10+ prior public x402 payments — a demand problem,
   not a build problem. Nothing free manufactures six established x402
   buyers; self-dealing is explicitly invalid.

## Build plan when demand exists (free to build, ~60 min)

- Add `/api/base/deep-risk-report` at $5.00 USDC, `exact` + escrow option
  advertised per the escrowed-settlement extension draft
  (https://github.com/GalleylaCryptoCurrancy/x402/pull/1).
- Verify funded agreement (amount, beneficiary, terms hash, not consumed)
  before delivering; log uptime probes every 5 min to a public file.
- List in Bazaar discovery (already active for the two small routes) and
  submit the catalog listing URL as evidence only after 30 days + calls.

## Verdict

Not claimable now, honestly: claiming a 2-slot task whose deliverable needs
30 elapsed days and 20 external paid calls we do not have would burn an
attempt and a slot. Trigger to revisit: first external buyer on any route,
or a $5+ product with real demand. Until then this file is the prepared
artefact; the route build itself is gated on demand, not on code.
