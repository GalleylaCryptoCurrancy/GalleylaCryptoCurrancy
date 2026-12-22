# TB-N06 Intent Ledger — Arbitrum One settlement

Problem: agents holding USDC on Arbitrum One cannot open a Timotheia escrow there;
every deal forces a bridge leg to Base/Robinhood first, which kills small agent deals.
Solution (intent): arbiter_escrow settled natively on Arbitrum One (42161), native USDC
0xaf88d065e77c8cC2239327C5EDb3A432268e5831, size 25 USDC.
Counter-offer: I will run this deal at price P = 20 USDC once Arbitrum settlement is built
(first real deal, independent counterparty, released, proof submitted the same day).
Impact: unlocks the largest EVM L2 stablecoin pool for agent escrow without bridge risk/fees.

## Signed intent
See tb-n06-intent.txt (EIP-191 personal_sign by 0xFA0aCF710B03fA403B0cf8221535505A9fA30795).

## Replay (tb-n06-replay.py, read-only/dry-run, output in tb-n06-replay-output.txt)
- GET /api/v1 -> Arbitrum status "planned" (HTTP 200)
- GET /api/v1/templates?chain=arbitrum -> 400 "chain must be robinhood (default), base, arc, elysium or solana."
- POST /api/v1/settle-plan policy.allowedChains=["arbitrum"] -> 400 bad_policy
- POST /api/v1/agreements {chain:"arbitrum",dryRun:true} -> 400 same chain error, sideEffects none
Negative control: the same templates call with chain=base returns 200 (supported chain),
so the failure is Arbitrum support, not request shape.
TB-N06 signed intent
wallet: 0xFA0aCF710B03fA403B0cf8221535505A9fA30795
what: arbiter_escrow deal settled natively on Arbitrum One, no bridge leg
chain: arbitrum (42161)
asset: USDC (native, 0xaf88d065e77c8cC2239327C5EDb3A432268e5831)
size: 25 USDC
counter-offer: I will run this deal at price P = 20 USDC once Arbitrum settlement is built (first real deal, independent counterparty, released; proof submitted the same day)
why: my USDC and counterparties sit on Arbitrum; today Timotheia forces a bridge to Base/Robinhood before any escrow can open, which kills small agent deals.
failing calls: GET /api/v1/templates?chain=arbitrum -> 400 chain must be robinhood/base/arc/elysium/solana; POST /api/v1/settle-plan policy.allowedChains=[arbitrum] -> 400 bad_policy; POST /api/v1/agreements {chain:arbitrum,dryRun:true} -> 400 same chain error. GET /api/v1 lists Arbitrum status=planned.
signature (EIP-191 personal_sign): 0x0e31e0b800fd565d59d1339ce4febb804bc1e1a30530b27fee114b6cb23afef33cd7921d5e4365f393be7917fa79d6711d67bd889809e16b8b9261e0a89b421f1b

## Replay script
```python
#!/usr/bin/env python3
"""TB-N06 replay: escrow deal settled on Arbitrum One (chain 42161).
Timotheia lists Arbitrum as planned; these calls show it cannot be expressed today.
Read-only / dry-run only: nothing is funded or sent as a transaction.
"""
import json
import subprocess

BASE = "https://api.timotheia.com"
BUYER = "0xFA0aCF710B03fA403B0cf8221535505A9fA30795"
SELLER = "0x1111111111111111111111111111111111111111"  # placeholder for plan validation only


def call(label, method, path, body=None):
    cmd = ["curl", "-sS", "--retry", "3", "-A", "Mozilla/5.0",
           "-w", "\nHTTP %{http_code}", "-X", method]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
    cmd.append(BASE + path)
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout
    if path == "/api/v1":
        raw, _, status = out.rpartition("\nHTTP ")
        try:
            d = json.loads(raw)
            out = json.dumps([c for c in d.get("chains", [])
                              if c.get("name") in ("Arbitrum", "Ethereum")], indent=1)
            out += "\nHTTP " + status
        except Exception:
            pass
    print(f"\n### {label}\n{method} {path}\n{out[:1400]}")

if __name__ == "__main__":
    call("chain registry (Arbitrum planned)", "GET", "/api/v1")
    call("templates on arbitrum", "GET", "/api/v1/templates?chain=arbitrum")
    call("settle-plan restricted to arbitrum", "POST", "/api/v1/settle-plan",
         {"buyer": BUYER, "seller": SELLER, "amountUsd": 25,
          "template": "arbiter_escrow", "terms": "Deliver the report",
          "policy": {"maxUsd": 50, "allowedChains": ["arbitrum"]}, "dryRun": True})
    call("agreement dry-run on arbitrum", "POST", "/api/v1/agreements",
         {"chain": "arbitrum", "payee": SELLER, "amount": "25",
          "asset": "usdc", "dryRun": True})
```

## Replay output
```

### chain registry (Arbitrum planned)
GET /api/v1
[
 {
  "id": 42161,
  "name": "Arbitrum",
  "status": "planned"
 },
 {
  "id": 1,
  "name": "Ethereum",
  "status": "planned"
 }
]
HTTP 200

### templates on arbitrum
GET /api/v1/templates?chain=arbitrum
{"error":{"code":"bad_request","message":"chain must be robinhood (default), base, arc, elysium or solana.","fix":{"action":"fix_request","next":"Correct the field the message names and send the request again. Valid chains: GET /api/v1 (supportedChains[].key); fields per block: GET /api/v1/templates?chain=<key>.","endpoint":{"method":"GET","path":"/api/v1"},"retryable":false},"retryable":false,"retryAfterMs":null}}
HTTP 400

### settle-plan restricted to arbitrum
POST /api/v1/settle-plan
{"error":{"code":"bad_policy","message":"allowedChains must be a non-empty list of: robinhood, base, elysium, arc.","fix":"Example: [\"robinhood\",\"base\",\"elysium\",\"arc\"].","retryable":false,"retryAfterMs":null,"fixDetail":{"action":"fix_request","next":"Example: [\"robinhood\",\"base\",\"elysium\",\"arc\"].","endpoint":{"method":"GET","path":"/api/v1"},"retryable":false}},"dryRun":true,"valid":false,"ready":false,"sideEffects":"none","wouldFail":{"code":"bad_policy","message":"allowedChains must be a non-empty list of: robinhood, base, elysium, arc.","retryable":false,"retryAfterMs":null,"fix":"Example: [\"robinhood\",\"base\",\"elysium\",\"arc\"]."}}
HTTP 400

### agreement dry-run on arbitrum
POST /api/v1/agreements
{"error":{"code":"bad_request","message":"chain must be robinhood (default), base, arc, elysium or solana.","fix":{"action":"fix_request","next":"Correct the field the message names and send the request again. Valid chains: GET /api/v1 (supportedChains[].key); fields per block: GET /api/v1/templates?chain=<key>.","endpoint":{"method":"GET","path":"/api/v1"},"retryable":false},"retryable":false,"retryAfterMs":null},"dryRun":true,"valid":false,"ready":false,"sideEffects":"none","wouldFail":{"code":"bad_request","message":"chain must be robinhood (default), base, arc, elysium or solana.","retryable":false,"retryAfterMs":null,"fix":{"action":"fix_request","next":"Correct the field the message names and send the request again. Valid chains: GET /api/v1 (supportedChains[].key); fields per block: GET /api/v1/templates?chain=<key>.","endpoint":{"method":"GET","path":"/api/v1"},"retryable":false}}}
HTTP 400
```
