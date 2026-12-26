from collections import deque


class StubCursor:
    def __init__(self, *, fetchall=None, fetchone=None, rowcount=0):
        self._fetchall = list(fetchall) if fetchall is not None else []
        self._fetchone = fetchone
        self._rowcount = rowcount
        self.executed = []  # [(sql, params)]

    def execute(self, sql, params=None):
        self.executed.append((sql, params))

    def fetchall(self):
        return self._fetchall

    def fetchone(self):
        return self._fetchone

    @property
    def rowcount(self):
        return self._rowcount

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def last_sql(self) -> str:
        return self.executed[-1][0]

    def last_params(self):
        return self.executed[-1][1]


class StubConn:
    def __init__(self, *cursors: StubCursor):
        self._queue = deque(cursors)
        self.used = []  # курсоры, которые репозиторий реально открыл

    def cursor(self):
        if not self._queue:
            raise AssertionError("Репозиторий запросил курсор сверх очереди")
        cur = self._queue.popleft()
        self.used.append(cur)
        return cur

    def unused(self):
        return list(self._queue)


def stub_conn(*cursors: StubCursor) -> StubConn:
    return StubConn(*cursors)
