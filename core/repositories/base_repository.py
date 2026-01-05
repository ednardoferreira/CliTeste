# core/repositories/base_repository.py

class BaseRepository:

    def __init__(self, conn):
        self.conn = conn

    def fetch_one(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            if not row:
                return None

            colnames = [desc[0] for desc in cur.description]
            return dict(zip(colnames, row))

    def fetch_all(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
            return [dict(zip(colnames, r)) for r in rows]
