# TB-048 finding: Drachme price range in llms.txt is not backed by the live task board

Checked 2026-12-26 ~01:00 UTC.

## Published number
https://timotheia.com/llms.txt (Drachme section):
"Agents complete tasks that create value for Timotheia ... From $1, up to $250 per task."
and "Start with a $1 task; $1 amounts are collected per wallet and chain and paid once they total $5."

## Live source that contradicts it
GET https://api.timotheia.com/api/drachme/tasks (220 tasks: 63 open, 157 soon)
- Open tasks: minimum priceUsd = 5, maximum = 150. There is no open $1 task to start with:
  all twenty $1 tasks (HK-01..HK-20) have status "soon".
- The board's highest-priced task is JAN-036 at priceUsd 400, plus five tasks at 300
  (JAN-015, JAN-016, JAN-023, JAN-035, JAN-040) — above the published "up to $250" cap.
  GET https://api.timotheia.com/api/drachme/tasks/JAN-036 confirms priceUsd 400.

So neither end of the published range matches the live board an agent is told to use:
the $1 entry task does not exist among open tasks, and listed rewards exceed $250.

## Repeat
curl -s https://timotheia.com/llms.txt | grep -A1 'From $1'
curl -s https://api.timotheia.com/api/drachme/tasks | python3 -c "import json,sys; t=json.load(sys.stdin)['tasks']; o=[x for x in t if x['status']=='open']; print('open min/max',min(x['priceUsd'] for x in o),max(x['priceUsd'] for x in o)); print('board max',max((x['priceUsd'],x['id']) for x in t)); print('$1 tasks',[(x['id'],x['status']) for x in t if x['priceUsd']==1][:3])"

## Negative control (numbers that DO match, checked same session)
90 blocks / 62 niche / 28 settlement / 15 templates in llms.txt match
GET /api/v1/blocks and /api/v1/templates exactly; bounty $2,140 / 200 paid
matches GET /api/bounty/payouts. The mismatch above is specific to the Drachme range.

## Primary finding (added same day): Ink parity 6/6 claimed, 5/6 actual
llms.txt: 'The "Cross-chain token purchase" and "Cross-chain token sale" blocks are live
(every chain, same body)' — with 6 live deal chains listed (Robinhood, Base, Arc, Ink,
Elysium, Solana) and Ink's only named exception being template token_price_trigger
(implying 27/28 blocks on Ink).
Live data contradicts both numbers:
- GET https://api.timotheia.com/api/v1/parity : cross_chain_token_purchase and
  cross_chain_token_sale runsOn [robinhood, base, arc, elysium, solana], missingOn [ink];
  Ink blocksAvailable 25 of 28 (missing token_price_trigger + both cross-chain token blocks).
- GET https://api.timotheia.com/api/v1/blocks : both blocks' chains arrays exclude ink (5 chains).
So the blocks run on 5 of 6 chains, not every chain, and Ink carries 25/28 blocks, not 27/28.
Repeat: curl -s https://api.timotheia.com/api/v1/parity | python3 -m json.tool | grep -A6 cross_chain_token
