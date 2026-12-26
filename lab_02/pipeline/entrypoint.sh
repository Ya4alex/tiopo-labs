#!/usr/bin/env bash
# Entrypoint тестового контейнера ЛР2.
# Использование: entrypoint.sh <команда>
#   unit         — unit-тесты ЛР1            (pytest lab_01/tests)
#   integration  — интеграционные на стенде   (pytest lab_02/tests)
#   e2e          — сквозной сценарий          (pytest lab_02/e2e)
#   report       — allure generate + history (тренды между прогонами)
#   reset-db     — принудительный откат хранилища (требование 10)
#   all          — unit → integration → e2e → report со стоп-логикой
#                  и skipped-маркировкой (требования 5, 8, 10)
set -uo pipefail
cd /workspace

ART="${ARTIFACTS_DIR:-/artifacts}"
RESULTS="$ART/allure-results"
mkdir -p "$RESULTS" "$ART/junit"

PSQL="psql -h ${DB_HOST:-postgres} -U ${DB_USER:-postgres} -d ${DB_NAME:-salary_lab2}"
export PGPASSWORD="${DB_PASSWORD:-postgres}"

run_pytest() {  # $1 — путь, $2 — имя junit-файла
    python -m pytest "$1" \
        --alluredir="$RESULTS" \
        --junitxml="$ART/junit/$2.xml" \
        -ra
}

cmd_unit() {
    run_pytest lab_01/tests unit
}

cmd_integration() {
    run_pytest lab_02/tests integration
}

cmd_e2e() {
    # E2E зависит от seed-данных (работодатель + вакансия) — seed
    # идемпотентен, применяем перед каждым прогоном: этап повторяем.
    $PSQL -v ON_ERROR_STOP=1 -f lab_02/db/05_seed.sql
    E2E_API_URL="${E2E_API_URL:-http://app:8000}" \
        run_pytest lab_02/e2e e2e
}

cmd_report() {
    # Тренды (требование 9): переносим history из прошлого прогона
    # в результаты — allure строит график Trend.
    if [ -d "$ART/history" ] && [ -n "$(ls -A "$ART/history" 2>/dev/null)" ]; then
        mkdir -p "$RESULTS/history"
        cp "$ART/history"/*.json "$RESULTS/history/" 2>/dev/null || true
    fi
    rm -rf "$ART/allure-report"
    allure generate "$RESULTS" -o "$ART/allure-report"
    # Сохраняем history для следующего прогона
    rm -rf "$ART/history"
    cp -r "$ART/allure-report/history" "$ART/history"
}

cmd_reset() {
    DB_SCHEMA_DIR=/workspace/project/src/db PGDATABASE="${DB_NAME:-salary_lab2}" \
        bash lab_02/db/reset_db.sh
}

case "${1:-all}" in
    unit)        cmd_unit ;;
    integration) cmd_integration ;;
    e2e)         cmd_e2e ;;
    report)      cmd_report ;;
    reset-db)    cmd_reset ;;
    all)
        # Порядок unit → integration → e2e (требование 5); при падении —
        # последующие skipped, отчёт всё равно генерируется (требование 8),
        # при падении integration/e2e — принудительный откат хранилища
        # (требование 10).
        status=0
        if ! cmd_unit; then
            python lab_02/pipeline/mark_skipped.py integration "$RESULTS"
            python lab_02/pipeline/mark_skipped.py e2e "$RESULTS"
            status=1
        elif ! cmd_integration; then
            python lab_02/pipeline/mark_skipped.py e2e "$RESULTS"
            cmd_reset || true
            status=1
        elif ! cmd_e2e; then
            cmd_reset || true
            status=1
        fi
        cmd_report
        exit $status
        ;;
    *) echo "usage: unit|integration|e2e|report|reset-db|all" >&2; exit 2 ;;
esac
