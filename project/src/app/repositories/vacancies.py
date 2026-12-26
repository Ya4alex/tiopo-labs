class VacancyRepository:
    def __init__(self, conn):
        self._conn = conn

    def list(self, city_id=None, skill_id=None, title=None,
             salary_min=None, salary_max=None, limit=50, offset=0):
        sql = """
            SELECT DISTINCT v.id, v.employer_id, v.city_id, v.title, v.description,
                   v.salary_from, v.salary_to, v.employment_type,
                   v.experience_required, v.published_at
            FROM vacancies v
            LEFT JOIN vacancy_skills vs ON vs.vacancy_id = v.id
            WHERE (%(city)s::BIGINT IS NULL OR v.city_id = %(city)s)
              AND (%(skill)s::BIGINT IS NULL OR vs.skill_id = %(skill)s)
              AND (%(title)s::VARCHAR IS NULL OR v.title ILIKE '%%' || %(title)s || '%%')
              AND (%(smin)s::INTEGER IS NULL OR v.salary_to >= %(smin)s)
              AND (%(smax)s::INTEGER IS NULL OR v.salary_from <= %(smax)s)
            ORDER BY v.published_at DESC
            LIMIT %(limit)s OFFSET %(offset)s
        """
        with self._conn.cursor() as cur:
            cur.execute(
                sql,
                {"city": city_id, "skill": skill_id, "title": title,
                 "smin": salary_min, "smax": salary_max,
                 "limit": limit, "offset": offset},
            )
            return cur.fetchall()

    def get(self, vacancy_id: int):
        with self._conn.cursor() as cur:
            cur.execute("SELECT * FROM vacancies WHERE id = %s", (vacancy_id,))
            row = cur.fetchone()
        if row is None:
            return None
        with self._conn.cursor() as cur:
            cur.execute(
                "SELECT skill_id FROM vacancy_skills WHERE vacancy_id = %s",
                (vacancy_id,),
            )
            row["skill_ids"] = [r["skill_id"] for r in cur.fetchall()]
        return row

    def create(self, employer_id, city_id, title, description, salary_from,
               salary_to, employment_type, experience_required) -> int:
        with self._conn.cursor() as cur:
            cur.execute(
                """INSERT INTO vacancies
                       (employer_id, city_id, title, description, salary_from, salary_to,
                        employment_type, experience_required)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
                (employer_id, city_id, title, description,
                 salary_from, salary_to, employment_type, experience_required),
            )
            return cur.fetchone()["id"]

    def add_skill(self, vacancy_id: int, skill_id: int) -> None:
        with self._conn.cursor() as cur:
            cur.execute(
                "INSERT INTO vacancy_skills (vacancy_id, skill_id) VALUES (%s, %s)",
                (vacancy_id, skill_id),
            )

    def delete(self, vacancy_id: int, employer_id=None) -> int:
        with self._conn.cursor() as cur:
            if employer_id is None:
                cur.execute("DELETE FROM vacancies WHERE id = %s", (vacancy_id,))
            else:
                cur.execute(
                    "DELETE FROM vacancies WHERE id = %s AND employer_id = %s",
                    (vacancy_id, employer_id),
                )
            return cur.rowcount
