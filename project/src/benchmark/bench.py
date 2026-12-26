"""Исследование влияния типов индексов PostgreSQL на время выполнения запросов.

Эксперименты:
  E1 - точечный поиск по users.email: seq scan vs B-tree vs Hash;
  E2 - диапазон по vacancies.published_at: seq scan vs B-tree vs BRIN;
  E3 - поиск подстроки в vacancies.title: seq scan vs GIN (pg_trgm);
  E4 - агрегирующий запрос get_salary_stats(city): seq scan vs B-tree на city_id.

Результаты: results/results.csv + графики results/*.pdf
"""

import csv
import os
import statistics
import time

import psycopg

DB = dict(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    dbname=os.getenv("DB_NAME", "salary_db"),
    user=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD", "postgres"),
)

RESULTS_DIR = os.getenv("RESULTS_DIR", "results")
RUNS = int(os.getenv("RUNS", "30"))
WARMUP = 3

EMAIL = "user50000@example.ru"
CITY_ID = 1


def measure(cur, sql, params=(), runs=RUNS) -> float:
    """Медианное время выполнения запроса, мс (с прогревом)."""
    for _ in range(WARMUP):
        cur.execute(sql, params)
        cur.fetchall()
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        cur.execute(sql, params)
        cur.fetchall()
        times.append((time.perf_counter() - t0) * 1000)
    return statistics.median(times)


def drop_indexes(cur, names):
    for name in names:
        cur.execute(f"DROP INDEX IF EXISTS {name}")


def experiment(cur, name, sql, params, variants):
    """variants: list of (label, setup_sql_list). Возвращает {label: ms}."""
    out = {}
    for label, setup in variants:
        for stmt in setup:
            cur.execute(stmt)
        cur.execute("ANALYZE")
        out[label] = measure(cur, sql, params)
        print(f"  {name} / {label}: {out[label]:.3f} ms", flush=True)
    return out


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    conn = psycopg.connect(**DB, autocommit=True)
    cur = conn.cursor()

    cur.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    idx_all = [
        "idx_users_email_btree", "idx_users_email_hash",
        "idx_vac_published_btree", "idx_vac_published_brin",
        "idx_vac_title_trgm", "idx_vac_city_btree",
    ]
    drop_indexes(cur, idx_all)

    results = {}

    print("== E1: точечный поиск по email (btree vs hash)", flush=True)
    results["e1"] = experiment(
        cur, "E1",
        "SELECT * FROM users WHERE email = %s", (EMAIL,),
        [
            # email имеет ограничение UNIQUE и встроенный индекс B-tree,
            # поэтому честный seq scan обеспечивается настройками планировщика
            ("seq scan", ["SET enable_indexscan = off",
                          "SET enable_bitmapscan = off"]),
            ("B-tree", ["SET enable_indexscan = on",
                        "SET enable_bitmapscan = on",
                        "CREATE INDEX IF NOT EXISTS idx_users_email_btree ON users USING btree (email)"]),
            ("Hash", ["SET enable_indexscan = on",
                      "SET enable_bitmapscan = on",
                      "DROP INDEX IF EXISTS idx_users_email_btree",
                      "CREATE INDEX idx_users_email_hash ON users USING hash (email)"]),
        ],
    )
    cur.execute("SET enable_indexscan = on")
    cur.execute("SET enable_bitmapscan = on")
    drop_indexes(cur, ["idx_users_email_btree", "idx_users_email_hash"])

    print("== E2: диапазон по published_at (btree vs brin)", flush=True)
    results["e2"] = experiment(
        cur, "E2",
        "SELECT COUNT(*) FROM vacancies WHERE published_at BETWEEN %s AND %s",
        ("2021-01-01", "2021-02-01"),
        [
            ("seq scan", ["DROP INDEX IF EXISTS idx_vac_published_btree, idx_vac_published_brin"]),
            ("B-tree", ["CREATE INDEX idx_vac_published_btree ON vacancies USING btree (published_at)"]),
            ("BRIN", ["DROP INDEX IF EXISTS idx_vac_published_btree",
                      "CREATE INDEX idx_vac_published_brin ON vacancies USING brin (published_at)"]),
        ],
    )
    drop_indexes(cur, ["idx_vac_published_btree", "idx_vac_published_brin"])

    print("== E3: подстрока в title (gin trgm)", flush=True)
    results["e3"] = experiment(
        cur, "E3",
        "SELECT COUNT(*) FROM vacancies WHERE title ILIKE %s",
        ("%разработчик%",),
        [
            ("seq scan", ["DROP INDEX IF EXISTS idx_vac_title_trgm"]),
            ("GIN trgm", ["CREATE INDEX idx_vac_title_trgm ON vacancies USING gin (title gin_trgm_ops)"]),
        ],
    )
    drop_indexes(cur, ["idx_vac_title_trgm"])

    print("== E4: get_salary_stats по городу (btree на city_id)", flush=True)
    results["e4"] = experiment(
        cur, "E4",
        "SELECT * FROM get_salary_stats(%s, NULL)", (CITY_ID,),
        [
            ("seq scan", ["DROP INDEX IF EXISTS idx_vac_city_btree"]),
            ("B-tree", ["CREATE INDEX idx_vac_city_btree ON vacancies USING btree (city_id)"]),
        ],
    )
    drop_indexes(cur, ["idx_vac_city_btree"])

    with open(f"{RESULTS_DIR}/results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "variant", "median_ms"])
        for exp, variants in results.items():
            for label, ms in variants.items():
                w.writerow([exp, label, f"{ms:.3f}"])

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        titles = {
            "e1": "E1: точечный поиск по email",
            "e2": "E2: диапазон по published_at",
            "e3": "E3: подстрока в title (ILIKE)",
            "e4": "E4: get_salary_stats по городу",
        }
        for exp, variants in results.items():
            fig, ax = plt.subplots(figsize=(6, 3.5))
            labels = list(variants.keys())
            values = [variants[k] for k in labels]
            bars = ax.bar(labels, values, color=["#888888", "#3366aa", "#cc5522"][: len(labels)])
            ax.set_ylabel("Время, мс")
            ax.set_title(titles[exp])
            ax.bar_label(bars, fmt="%.2f")
            ax.grid(axis="y", alpha=0.3)
            fig.tight_layout()
            fig.savefig(f"{RESULTS_DIR}/{exp}.pdf")
            plt.close(fig)
        print("plots saved", flush=True)
    except Exception as e:
        print(f"plotting skipped: {e}", flush=True)

    print("DONE", flush=True)


if __name__ == "__main__":
    main()
