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
