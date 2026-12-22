# TB-095 readiness — reputation-gate PR draft (22 Dec 2026)

Task (L3, $30, 3 slots): merged PR in a third-party repo with 100+ stars and
3+ outside contributors, reading Timotheia trust/receipts to gate access;
PR unreverted for 60 days. Rules: opens after one paid Level 2 item; wallet
lifetime limit $150 (Levels 1–3). We have no paid L1 yet, so L3 is locked —
this is a prepared artefact, not a submission.

## Draft middleware (framework-agnostic sketch)

```ts
// gate.ts — require settlement standing before accepting work.
// Reads only public agreement state; no keys, no custody.
export async function requireStanding(address: string, minReleased = 1) {
  const res = await fetch(
    `${PROVIDER_READ_BASE}/identity/${address}/receipts`); // placeholder base; wire to the provider's public read API at PR time
  if (!res.ok) return { ok: false, reason: "standing lookup failed" };
  const { releasedDeals, disputedDeals } = await res.json();
  const ok = releasedDeals >= minReleased && disputedDeals === 0;
  return { ok, reason: ok ? "standing ok" : "insufficient released deals" };
}

// usage in a job-acceptance handler:
// const gate = await requireStanding(workerAddress);
// if (!gate.ok) return reply(403, gate.reason);
```

Design notes for a maintainer-facing PR: opt-in flag (default off), fail
closed only when the flag is on, cached lookup (5 min), tests with recorded
fixtures, no new runtime dependency beyond `fetch`.

## Candidate-repo criteria (not yet selected — deliberately)

- 100+ stars, 3+ outside contributors (task rule), active maintainers.
- A real access decision to gate (job acceptance, listing, rate tier) —
  a gate with no decision behind it will be rejected as dead code, rightly.
- Existing auth/identity hook where the check composes instead of forking
  the request path.

## Verdict

Prepared, not submitted: L3 locked until one paid L2 (which needs one paid
L1), and no candidate repo has been approached. Trigger: L2 paid + a repo
where the gate solves a maintainer's stated problem. Sending this PR cold
to a random 100-star repo today would be spam, not a deliverable.
