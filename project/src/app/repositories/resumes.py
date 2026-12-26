class ResumeRepository:
    def __init__(self, conn):
        self._conn = conn

    def list(self, city_id=None, skill_id=None, salary_min=None,
             salary_max=None, limit=50, offset=0):
        sql = """
            SELECT DISTINCT r.id, r.candidate_id, r.city_id, r.title,
                   r.desired_salary, r.experience_years, r.published_at
            FROM resumes r
            LEFT JOIN resume_skills rs ON rs.resume_id = r.id
            WHERE (%(city)s::BIGINT IS NULL OR r.city_id = %(city)s)
              AND (%(skill)s::BIGINT IS NULL OR rs.skill_id = %(skill)s)
              AND (%(smin)s::INTEGER IS NULL OR r.desired_salary >= %(smin)s)
              AND (%(smax)s::INTEGER IS NULL OR r.desired_salary <= %(smax)s)
            ORDER BY r.published_at DESC
            LIMIT %(limit)s OFFSET %(offset)s
        """
        with self._conn.cursor() as cur:
            cur.execute(
                sql,
                {"city": city_id, "skill": skill_id,
                 "smin": salary_min, "smax": salary_max,
                 "limit": limit, "offset": offset},
            )
            return cur.fetchall()

    def create(self, candidate_id, city_id, title, desired_salary,
               experience_years) -> int:
        with self._conn.cursor() as cur:
            cur.execute(
                """INSERT INTO resumes (candidate_id, city_id, title, desired_salary, experience_years)
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (candidate_id, city_id, title, desired_salary, experience_years),
            )
            return cur.fetchone()["id"]

    def add_skill(self, resume_id: int, skill_id: int) -> None:
        with self._conn.cursor() as cur:
            cur.execute(
                "INSERT INTO resume_skills (resume_id, skill_id) VALUES (%s, %s)",
                (resume_id, skill_id),
            )

    def is_owned_by(self, resume_id: int, candidate_id) -> bool:
        with self._conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM resumes WHERE id = %s AND candidate_id = %s",
                (resume_id, candidate_id),
            )
            return cur.fetchone() is not None

    def delete(self, resume_id: int, candidate_id=None) -> int:
        with self._conn.cursor() as cur:
            if candidate_id is None:
                cur.execute("DELETE FROM resumes WHERE id = %s", (resume_id,))
            else:
                cur.execute(
                    "DELETE FROM resumes WHERE id = %s AND candidate_id = %s",
                    (resume_id, candidate_id),
                )
            return cur.rowcount
