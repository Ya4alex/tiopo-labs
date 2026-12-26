#!/bin/sh
# Повтор шагов E2E-сценария «средством отправки запросов» (задание 5) —
# обычные curl-запросы к API стенда. Те же вызовы, что в
# e2e/test_e2e.py — лог захвата сопоставим с тестом.
set -eu

API="${API_URL:-http://app:8000}"
SUF="$(date +%s)"
CAND="cand-replay-$SUF@e2e.io"
ANALYST="analyst-replay-$SUF@e2e.io"

post() { # path token json
    curl -sS -X POST -H "Content-Type: application/json" \
         ${2:+-H "Authorization: Bearer $2"} -d "$3" "$API$1"
    echo
}
patch() {
    curl -sS -X PATCH -H "Content-Type: application/json" \
         -H "Authorization: Bearer $2" -d "$3" "$API$1"
    echo
}
get() {
    curl -sS ${2:+-H "Authorization: Bearer $2"} "$API$1"
    echo
}

echo "== 1. health =="
get /health

echo "== 2. register candidate =="
CAND_JSON=$(post /auth/register "" \
    "{\"email\":\"$CAND\",\"password\":\"candidate123\",\"full_name\":\"Replay Кандидат\",\"role\":\"candidate\",\"birth_date\":\"1998-04-12\",\"gender\":\"male\"}")
echo "$CAND_JSON"
CTOK=$(echo "$CAND_JSON" | jq -r .access_token)

echo "== 3. create resume =="
RJSON=$(post /resumes "$CTOK" \
    '{"city_id":900001,"title":"Replay Резюме","desired_salary":180000,"experience_years":3,"skill_ids":[900001]}')
echo "$RJSON"
RID=$(echo "$RJSON" | jq -r .id)

echo "== 4. create response =="
RESP_JSON=$(post /responses "$CTOK" \
    "{\"vacancy_id\":900001,\"resume_id\":$RID}")
echo "$RESP_JSON"
RESPID=$(echo "$RESP_JSON" | jq -r .id)

echo "== 5. employer login =="
EJSON=$(post /auth/login "" \
    '{"email":"e2e-employer@lab2.io","password":"employer12345"}')
echo "$EJSON"
ETOK=$(echo "$EJSON" | jq -r .access_token)

echo "== 6. employer lists responses =="
get "/responses?vacancy_id=900001" "$ETOK"

echo "== 7. employer marks viewed =="
patch "/responses/$RESPID" "$ETOK" '{"status":"viewed"}'

echo "== 8. analyst registers and reads stats =="
AJ=$(post /auth/register "" \
    "{\"email\":\"$ANALYST\",\"password\":\"analyst123\",\"full_name\":\"Replay Аналитик\",\"role\":\"analyst\"}")
echo "$AJ"
ATOK=$(echo "$AJ" | jq -r .access_token)
get /stats/salary "$ATOK"
