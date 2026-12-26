class StatsRepository:
    def __init__(self, conn):
        self._conn = conn

    def salary_stats(self, city_id=None, skill_id=None):
        with self._conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM get_salary_stats(%s, %s)",
                (city_id, skill_id),
            )
            return cur.fetchone()
