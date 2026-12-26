#!/usr/bin/env bash
# Прогон пайплайна ЛР2 — локально и из CI (.github/workflows/lab2.yml).
#   ./run.sh          весь цикл: unit → integration → e2e → отчёт
#   ./run.sh <этап>   unit|integration|e2e|report|reset-db
#   ./run.sh --down   погасить стенд
set -uo pipefail
cd "$(dirname "$0")"
C="docker compose -f compose.lab2.yml -p lab2-${LAB2_RUN_ID:-local}"

if [ "${1:-all}" = "--down" ]; then
    $C down --volumes --remove-orphans
else
    # run сам поднимает postgres/redis/app по depends_on и ждёт healthcheck.
    $C run --rm -T --build tests "${1:-all}"
fi
