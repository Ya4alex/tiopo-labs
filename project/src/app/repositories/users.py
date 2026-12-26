class UserRepository:
    def __init__(self, conn):
        self._conn = conn

    def find_by_email(self, email: str):
        with self._conn.cursor() as cur:
            cur.execute(
                "SELECT id, password_hash, role FROM users WHERE email = %s",
                (email,),
            )
            return cur.fetchone()

    def create(self, email: str, password_hash: str, full_name: str, role: str) -> int:
        with self._conn.cursor() as cur:
            cur.execute(
                """INSERT INTO users (email, password_hash, full_name, role)
                   VALUES (%s, %s, %s, %s) RETURNING id""",
                (email, password_hash, full_name, role),
            )
            return cur.fetchone()["id"]


class CandidateRepository:
    def __init__(self, conn):
        self._conn = conn

    def find_by_user(self, user_id):
        with self._conn.cursor() as cur:
            cur.execute("SELECT id FROM candidates WHERE user_id = %s", (user_id,))
            return cur.fetchone()

    def create(self, user_id, birth_date, gender) -> None:
        with self._conn.cursor() as cur:
            cur.execute(
                "INSERT INTO candidates (user_id, birth_date, gender) VALUES (%s, %s, %s)",
                (user_id, birth_date, gender),
            )


class EmployerRepository:
    def __init__(self, conn):
        self._conn = conn

    def find_by_user(self, user_id):
        with self._conn.cursor() as cur:
            cur.execute("SELECT id FROM employers WHERE user_id = %s", (user_id,))
            return cur.fetchone()

    def create(self, user_id, name: str, city_id: int) -> None:
        with self._conn.cursor() as cur:
            cur.execute(
                "INSERT INTO employers (user_id, name, city_id) VALUES (%s, %s, %s)",
                (user_id, name, city_id),
            )
