class DirectoryRepository:
    def __init__(self, conn):
        self._conn = conn

    def list_cities(self, query=None, limit=100):
        with self._conn.cursor() as cur:
            if query:
                cur.execute(
                    "SELECT id, name, region, population FROM cities "
                    "WHERE name ILIKE %s ORDER BY name LIMIT %s",
                    (f"%{query}%", limit),
                )
            else:
                cur.execute(
                    "SELECT id, name, region, population FROM cities "
                    "ORDER BY name LIMIT %s",
                    (limit,),
                )
            return cur.fetchall()

    def list_skills(self, query=None, limit=100):
        with self._conn.cursor() as cur:
            if query:
                cur.execute(
                    "SELECT id, name FROM skills WHERE name ILIKE %s "
                    "ORDER BY name LIMIT %s",
                    (f"%{query}%", limit),
                )
            else:
                cur.execute(
                    "SELECT id, name FROM skills ORDER BY name LIMIT %s",
                    (limit,),
                )
            return cur.fetchall()
