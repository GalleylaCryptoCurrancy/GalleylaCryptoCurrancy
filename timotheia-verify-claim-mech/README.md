# Mech tool `verify-claim`

Problem: an agent about to fund an address someone gave it cannot tell, in one
pay-per-request call, whether that claim pointer is an official Timotheia
contract — and an unsigned answer is worth nothing to the requester.

Solution: a Mech tool (Olas Mech Marketplace custom-tool contract,
`run(**kwargs) -> (result, prompt, ...)`) named `verify-claim`. It takes a
claim pointer as the request prompt, checks it against Timotheia's public
verifier `GET https://api.timotheia.com/api/v1/verify?address=&chain=`, and
returns the verdict as canonical JSON signed EIP-191 (personal_sign) by the
operator wallet `0xFA0aCF710B03fA403B0cf8221535505A9fA30795`. Anyone can
recover the signer from `(canonical, signature)`; a negative verdict is
signed too, never unsigned text.

Pointer formats: `0x<address>`, `0x<address>@<chain>`
(robinhood|base|arc|elysium|solana), drachme claim pointer
`<TASK-ID>:0x<wallet>:<attempt>`, or JSON `{"pointer": "...", "chain": "base"}`.

Impact: requesters get a signed, replayable official/not-official answer per
request; the mech is payable per request under the marketplace native/token
payment model once registered.

## Test (local, end-to-end against the live public verifier)

```
python3 verify_claim.py "0xb051549B70da74216468BdE2dbCBD0d7d2d5f5F9@robinhood" \
  "TB-N06:0xfa0acf710b03fa403b0cf8221535505a9fa30795:1" \
  "0x000000000000000000000000000000000000dEaD@base"
```

Results 2026-12-22: official escrow pointer -> `official: true,
answer: "official"` signed; our real TB-N06 claim pointer -> signed
`official: false, reason_code: "not_in_official_list"` (a user wallet is not
an official contract — correct); dead-address negative control -> signed
`official: false`. Independent `Account.recover_message` check:
recovered signer == operator wallet for all three.

## Registration status (honest)

The tool is built and tested. Marketplace registration itself is on-chain
(Olas Registry service mint + Safe deploy + Mech Marketplace `create` +
metadata update txs) and needs funded gas/bond float — official mech-server
config fund requirements: Gnosis agent 1.5 xDAI, Base agent 0.04 ETH
(valory-xyz/mech-server `mtd/templates/runtime/config_mech_*.json`). That
funding step is pending operator approval; no transaction has been sent.
