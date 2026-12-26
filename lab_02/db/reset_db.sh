#!/usr/bin/env bash
# Откат хранилища на состояние до прогона (требование 10): пересоздаёт
# схему и заново применяет init-скрипты + seed. Гранты ролей не нужны —
# стенд работает под postgres-superuser.
# Подключение через PG*-переменные: в tests PGHOST=postgres,
# в контейнере postgres — локальный сокет.
set -euo pipefail

SCHEMA_DIR="${DB_SCHEMA_DIR:-/docker-entrypoint-initdb.d}"
LAB2_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DB="${PGDATABASE:-${POSTGRES_DB:?}}"
USR="${PGUSER:-${POSTGRES_USER:-postgres}}"

psql_args=(-v ON_ERROR_STOP=1 -d "$DB" -U "$USR")

echo "reset_db: terminate leftover sessions" >&2
# Требование 12: после аварийного завершения не должно остаться
# активных сессий к хранилищу.
psql "${psql_args[@]}" <<'SQL'
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = current_database() AND pid <> pg_backend_pid();
SQL

echo "reset_db: drop + recreate schema" >&2
psql "${psql_args[@]}" <<'SQL'
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
GRANT ALL ON SCHEMA public TO public;
SQL

for f in 01_schema.sql 02_function.sql 03_trigger.sql; do
    echo "reset_db: apply $f" >&2
    psql "${psql_args[@]}" -f "$SCHEMA_DIR/$f"
done

echo "reset_db: re-apply seed" >&2
psql "${psql_args[@]}" -f "$LAB2_DIR/05_seed.sql"

echo "reset_db: storage restored to initial seeded state" >&2
