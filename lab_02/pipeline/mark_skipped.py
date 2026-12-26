#!/usr/bin/env python3
"""Помечает невыполненный этап как skipped в allure-results
(требование 8): если этап свалился, последующие не запускаются, но
отчёт генерируется и невошедшие этапы видны как skipped."""

import json
import sys
import time
import uuid
from pathlib import Path

RESULTS = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/artifacts/allure-results")
stage = sys.argv[1]

RESULTS.mkdir(parents=True, exist_ok=True)
now = int(time.time() * 1000)
test_uuid = str(uuid.uuid4())
container_uuid = str(uuid.uuid4())

(Path(RESULTS) / f"{test_uuid}-result.json").write_text(json.dumps({
    "uuid": test_uuid,
    "historyId": f"stage-{stage}-skipped",
    "name": f"Этап '{stage}' не выполнялся",
    "fullName": f"pipeline.{stage}",
    "status": "skipped",
    "statusDetails": {
        "message": f"Этап '{stage}' пропущен: предыдущий этап завершился с ошибкой",
        "flaky": False,
    },
    "stage": "finished",
    "steps": [],
    "attachments": [],
    "parameters": [],
    "labels": [
        {"name": "suite", "value": "pipeline"},
        {"name": "subSuite", "value": stage},
    ],
    "start": now,
    "stop": now,
}, ensure_ascii=False))

(Path(RESULTS) / f"{container_uuid}-container.json").write_text(json.dumps({
    "uuid": container_uuid,
    "name": f"pipeline.{stage}",
    "children": [test_uuid],
    "befores": [],
    "afters": [],
    "start": now,
    "stop": now,
}))

print(f"marked stage '{stage}' as skipped in {RESULTS}")
