#!/usr/bin/env bash
set -uo pipefail

BASE_URL="${BASE_URL:-https://demo-api.kalshi.co/trade-api/v2}"
LIMIT="${LIMIT:-3}"
YES_PRICE="${YES_PRICE:-10}"
COUNT="${COUNT:-1}"

if [[ -z "${KALSHI_KEY_ID:-}" || -z "${KALSHI_KEY_FILE:-}" ]]; then
  echo "error: KALSHI_KEY_ID and KALSHI_KEY_FILE must be set" >&2
  exit 1
fi

if [[ ! -f "$KALSHI_KEY_FILE" ]]; then
  echo "error: KALSHI_KEY_FILE does not exist: $KALSHI_KEY_FILE" >&2
  exit 1
fi

TS="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="logs/api_matrix_${TS}.txt"
mkdir -p logs

sign_triplet() {
  local method="$1"
  local path="$2"
  python3 - "$method" "$path" <<'PY'
import os, sys
from kalshi_demo.auth import load_private_key, generate_auth_headers
method, path = sys.argv[1], sys.argv[2]
pk = load_private_key(os.environ["KALSHI_KEY_FILE"])
h = generate_auth_headers(os.environ["KALSHI_KEY_ID"], pk, method, path)
print(h["KALSHI-ACCESS-KEY"])
print(h["KALSHI-ACCESS-SIGNATURE"])
print(h["KALSHI-ACCESS-TIMESTAMP"])
PY
}

extract_triplet() {
  local raw="$1"
  AUTH_KEY="$(printf '%s\n' "$raw" | sed -n '1p')"
  AUTH_SIG="$(printf '%s\n' "$raw" | sed -n '2p')"
  AUTH_TS="$(printf '%s\n' "$raw" | sed -n '3p')"
}

print_case() {
  local name="$1"
  local status="$2"
  local tsec="$3"
  echo "${name}\tstatus=${status}\ttime_total_s=${tsec}" | tee -a "$OUT"
}

run_public() {
  local name="$1"
  local url="$2"
  local resp
  resp="$(curl -sS -w '\nHTTP %{http_code} time_total=%{time_total}s\n' "$url")"
  echo "===== $name =====" >> "$OUT"
  printf '%s\n\n' "$resp" >> "$OUT"
  local line
  line="$(printf '%s\n' "$resp" | tail -n1)"
  local status tsec
  status="$(printf '%s\n' "$line" | sed -E 's/.*HTTP ([0-9]+).*/\1/')"
  tsec="$(printf '%s\n' "$line" | sed -E 's/.*time_total=([0-9.]+)s.*/\1/')"
  print_case "$name" "$status" "$tsec"
}

run_auth() {
  local name="$1"
  local method="$2"
  local sign_path="$3"
  local url="$4"
  local data="${5:-}"
  local raw resp line status tsec
  raw="$(sign_triplet "$method" "$sign_path")"
  extract_triplet "$raw"
  if [[ -n "$data" ]]; then
    resp="$(curl -sS -X "$method" "$url" \
      -H "Content-Type: application/json" \
      -H "KALSHI-ACCESS-KEY: $AUTH_KEY" \
      -H "KALSHI-ACCESS-SIGNATURE: $AUTH_SIG" \
      -H "KALSHI-ACCESS-TIMESTAMP: $AUTH_TS" \
      --data "$data" \
      -w '\nHTTP %{http_code} time_total=%{time_total}s\n')"
  else
    resp="$(curl -sS -X "$method" "$url" \
      -H "KALSHI-ACCESS-KEY: $AUTH_KEY" \
      -H "KALSHI-ACCESS-SIGNATURE: $AUTH_SIG" \
      -H "KALSHI-ACCESS-TIMESTAMP: $AUTH_TS" \
      -w '\nHTTP %{http_code} time_total=%{time_total}s\n')"
  fi
  LAST_RESP="$resp"
  echo "===== $name =====" >> "$OUT"
  printf '%s\n\n' "$resp" >> "$OUT"
  line="$(printf '%s\n' "$resp" | tail -n1)"
  status="$(printf '%s\n' "$line" | sed -E 's/.*HTTP ([0-9]+).*/\1/')"
  tsec="$(printf '%s\n' "$line" | sed -E 's/.*time_total=([0-9.]+)s.*/\1/')"
  print_case "$name" "$status" "$tsec"
}

TICKER="$(curl -sS "$BASE_URL/markets?status=open&limit=1" | python3 -c 'import json,sys; obj=json.load(sys.stdin); print((obj.get("markets") or [{}])[0].get("ticker", ""))')"
if [[ -z "$TICKER" ]]; then
  echo "error: unable to discover open ticker" >&2
  exit 1
fi

echo "using_ticker=$TICKER" | tee -a "$OUT"

run_public "public.exchange.status" "$BASE_URL/exchange/status"
run_public "public.markets.open" "$BASE_URL/markets?status=open&limit=$LIMIT"
run_public "public.market.by_ticker" "$BASE_URL/markets/$TICKER"
run_public "public.orderbook" "$BASE_URL/markets/$TICKER/orderbook"

run_auth "auth.balance" "GET" "/trade-api/v2/portfolio/balance" "$BASE_URL/portfolio/balance"
run_auth "auth.account.limits" "GET" "/trade-api/v2/account/limits" "$BASE_URL/account/limits"
run_auth "auth.orders.list" "GET" "/trade-api/v2/portfolio/orders" "$BASE_URL/portfolio/orders?limit=5"

BAD_RAW="$(sign_triplet "GET" "/trade-api/v2/portfolio/orders")"
extract_triplet "$BAD_RAW"
BAD_RESP="$(curl -sS -X GET "$BASE_URL/portfolio/balance" \
  -H "KALSHI-ACCESS-KEY: $AUTH_KEY" \
  -H "KALSHI-ACCESS-SIGNATURE: $AUTH_SIG" \
  -H "KALSHI-ACCESS-TIMESTAMP: $AUTH_TS" \
  -w '\nHTTP %{http_code} time_total=%{time_total}s\n')"
echo "===== auth.negative.bad_signature =====" >> "$OUT"
printf '%s\n\n' "$BAD_RESP" >> "$OUT"
line="$(printf '%s\n' "$BAD_RESP" | tail -n1)"
print_case "auth.negative.bad_signature" "$(printf '%s\n' "$line" | sed -E 's/.*HTTP ([0-9]+).*/\1/')" "$(printf '%s\n' "$line" | sed -E 's/.*time_total=([0-9.]+)s.*/\1/')"

CID="api-matrix-${TS}"
ORDER_PAYLOAD="$(python3 - <<PY
import json
print(json.dumps({
  "ticker": "$TICKER",
  "action": "buy",
  "side": "yes",
  "count": int("$COUNT"),
  "yes_price": int("$YES_PRICE"),
  "client_order_id": "$CID"
}))
PY
)"
run_auth "auth.order.create" "POST" "/trade-api/v2/portfolio/orders" "$BASE_URL/portfolio/orders" "$ORDER_PAYLOAD"

ORDER_ID="$(python3 - "$LAST_RESP" <<'PY'
import json,sys
text=sys.argv[1].strip().split("\nHTTP ",1)[0]
try:
    obj=json.loads(text)
except Exception:
    print("")
    raise SystemExit
print((obj.get("order") or {}).get("order_id",""))
PY
)"

if [[ -n "$ORDER_ID" ]]; then
  run_auth "auth.order.get" "GET" "/trade-api/v2/portfolio/orders/$ORDER_ID" "$BASE_URL/portfolio/orders/$ORDER_ID"
  run_auth "auth.order.cancel" "DELETE" "/trade-api/v2/portfolio/orders/$ORDER_ID" "$BASE_URL/portfolio/orders/$ORDER_ID"
fi

BAD_TICKER_PAYLOAD='{"ticker":"REAL_TICKER","action":"buy","side":"yes","count":1,"yes_price":10,"client_order_id":"bad-ticker-'"$TS"'"}'
run_auth "auth.negative.market_not_found" "POST" "/trade-api/v2/portfolio/orders" "$BASE_URL/portfolio/orders" "$BAD_TICKER_PAYLOAD"

BAD_PRICE_PAYLOAD='{"ticker":"'"$TICKER"'","action":"buy","side":"yes","count":1,"yes_price":0,"client_order_id":"bad-price-'"$TS"'"}'
run_auth "auth.negative.invalid_price" "POST" "/trade-api/v2/portfolio/orders" "$BASE_URL/portfolio/orders" "$BAD_PRICE_PAYLOAD"

echo "result_file=$OUT"
