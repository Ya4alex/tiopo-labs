#!/usr/bin/env bash
# ЛР1: прогон unit-тестов + покрытие (строки и ветви) + отчёт allure.
# Использование: ./run_all.sh   (из любой директории; всё офлайн)
set -euo pipefail
cd "$(dirname "$0")"

PY=.venv/bin/python
if [ ! -x "$PY" ]; then
    uv venv .venv
    uv pip install -p "$PY" -r requirements-dev.txt
fi

APP_DIR="$(cd ../project/src/app && pwd)"

rm -rf allure-results allure-report htmlcov .coverage

"$PY" -m pytest \
    --cov="$APP_DIR" \
    --cov-branch \
    --cov-report=term-missing \
    --cov-report=html:htmlcov \
    --alluredir=allure-results \
    "$@"

allure generate allure-results -o allure-report --clean

echo
echo "Coverage HTML:  lab_01/htmlcov/index.html"
echo "Allure report:  lab_01/allure-report/index.html"
