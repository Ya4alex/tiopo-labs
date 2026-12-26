class ResponseRepository:
    def __init__(self, conn):
        self._conn = conn

    def list_for_candidate(self, user_id, vacancy_id=None):
        with self._conn.cursor() as cur:
            cur.execute(
                """SELECT r.* FROM responses r
                   JOIN resumes res ON res.id = r.resume_id
                   JOIN candidates c ON c.id = res.candidate_id
                   WHERE c.user_id = %s AND (%s::BIGINT IS NULL OR r.vacancy_id = %s)
                   ORDER BY r.responded_at DESC""",
                (user_id, vacancy_id, vacancy_id),
            )
            return cur.fetchall()

    def list_all(self, vacancy_id=None, limit=500):
        with self._conn.cursor() as cur:
            cur.execute(
                """SELECT r.* FROM responses r
                   WHERE (%s::BIGINT IS NULL OR r.vacancy_id = %s)
                   ORDER BY r.responded_at DESC LIMIT %s""",
                (vacancy_id, vacancy_id, limit),
            )
            return cur.fetchall()

    def create(self, vacancy_id: int, resume_id: int) -> int:
        with self._conn.cursor() as cur:
            cur.execute(
                "INSERT INTO responses (vacancy_id, resume_id) VALUES (%s, %s) RETURNING id",
                (vacancy_id, resume_id),
            )
            return cur.fetchone()["id"]

    def update_status(self, response_id: int, status: str) -> int:
        with self._conn.cursor() as cur:
            cur.execute(
                "UPDATE responses SET status = %s WHERE id = %s",
                (status, response_id),
            )
            return cur.rowcount
