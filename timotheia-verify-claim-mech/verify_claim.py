#!/usr/bin/env python3
"""Mech tool 'verify-claim': check a claim pointer against Timotheia's public
verifier and return an EIP-191 signed result.

Pointer formats accepted (the mech request `prompt`):
  - "0x<address>"                 -> checked on chain=base (default)
  - "0x<address>@<chain>"         -> chain key: robinhood|base|arc|elysium|solana
  - "<TASK-ID>:0x<wallet>:<n>"    -> drachme claim pointer; the wallet part is
                                     checked against the verifier, task/attempt
                                     are echoed into the signed payload
  - JSON: {"pointer": "...", "chain": "base"}

Verifier: GET https://api.timotheia.com/api/v1/verify?address=&chain=
(public, no auth; see https://api.timotheia.com/llms.txt "Official Timotheia,
machine-verifiable").

The result payload is canonical JSON, signed EIP-191 (personal_sign) by the
operator wallet. Anyone can recover the signer from (payload, signature).
No on-chain transaction is ever sent by this tool; signing is local only.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional, Tuple

ALLOWED_TOOLS = ["verify-claim"]

VERIFIER = "https://api.timotheia.com/api/v1/verify"
ADDR_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
CLAIM_RE = re.compile(r"^([A-Z]{2,4}-[A-Z0-9]+):(0x[0-9a-fA-F]{40}):(\d+)$")

MechResponse = Tuple[str, Optional[str], Optional[Dict[str, Any]], Any, Any]


def parse_pointer(prompt: str) -> Dict[str, Any]:
    prompt = (prompt or "").strip()
    chain = "base"
    if prompt.startswith("{"):
        obj = json.loads(prompt)
        prompt = str(obj.get("pointer", "")).strip()
        chain = str(obj.get("chain", chain)).strip() or chain
    m = CLAIM_RE.match(prompt)
    if m:
        return {"kind": "drachme_claim", "task": m.group(1),
                "address": m.group(2), "attempt": int(m.group(3)),
                "chain": chain, "pointer": prompt}
    if "@" in prompt:
        addr, _, ch = prompt.partition("@")
        if ch.strip():
            chain = ch.strip()
        prompt = addr.strip()
    if ADDR_RE.match(prompt):
        return {"kind": "address", "address": prompt, "chain": chain,
                "pointer": prompt}
    raise ValueError(f"unrecognized claim pointer: {prompt!r}")


def check_verifier(address: str, chain: str) -> Dict[str, Any]:
    qs = urllib.parse.urlencode({"address": address, "chain": chain})
    req = urllib.request.Request(f"{VERIFIER}?{qs}",
                                 headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def _signer():
    from eth_account import Account
    key = os.environ.get("VERIFY_CLAIM_PRIVATE_KEY")
    if not key:
        path = os.environ.get("VERIFY_CLAIM_WALLET_FILE",
                              "/home/hatch/workspace/eoa-testnet/wallet.json")
        key = json.load(open(path))["private_key"]
    return Account.from_key(key)


def verify_claim(prompt: str) -> Dict[str, Any]:
    from eth_account.messages import encode_defunct
    parsed = parse_pointer(prompt)
    verdict = check_verifier(parsed["address"], parsed["chain"])
    payload = {
        "tool": "verify-claim",
        "pointer": parsed["pointer"],
        "kind": parsed["kind"],
        "address": parsed["address"],
        "chain": parsed["chain"],
        "verifier": VERIFIER,
        "official": bool(verdict.get("official")),
        "answer": verdict.get("answer"),
        "reason_code": (verdict.get("reason") or {}).get("code"),
        "checked_at_unix": int(time.time()),
    }
    if parsed["kind"] == "drachme_claim":
        payload["task"] = parsed["task"]
        payload["attempt"] = parsed["attempt"]
    acct = _signer()
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    sig = acct.sign_message(encode_defunct(text=canonical)).signature.hex()
    if not sig.startswith("0x"):
        sig = "0x" + sig
    return {"payload": payload, "canonical": canonical,
            "signer": acct.address, "signature": sig,
            "signature_scheme": "EIP-191 personal_sign over canonical JSON"}


def run(**kwargs: Any) -> MechResponse:
    """Mech tool entry point (mech-server custom tool contract)."""
    prompt = kwargs.get("prompt")
    if prompt is None:
        return "No prompt has been given.", None, None, None, None
    try:
        result = verify_claim(str(prompt))
    except Exception as e:  # signed negative is for bad pointers; errors unsigned
        return json.dumps({"tool": "verify-claim", "error": str(e)}), prompt, None, None, None
    return json.dumps(result, sort_keys=True), prompt, None, None, None


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        print(json.dumps(verify_claim(p), indent=1, sort_keys=True))
