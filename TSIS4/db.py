"""Small PostgreSQL persistence layer. All failures are reported to the caller."""
try:
    import psycopg2
except ImportError:  # Keep the game playable when the optional driver is absent.
    psycopg2 = None

from config import DB_CONFIG


class Database:
    def __init__(self):
        self.available = psycopg2 is not None
        self.error = "" if self.available else "psycopg2 is not installed"

    def _connect(self):
        if not self.available:
            raise RuntimeError(self.error)
        return psycopg2.connect(**DB_CONFIG)

    def initialize(self):
        """Create required tables when the database is reachable."""
        statements = (
            "CREATE TABLE IF NOT EXISTS players (id SERIAL PRIMARY KEY, username VARCHAR(50) UNIQUE NOT NULL)",
            "CREATE TABLE IF NOT EXISTS game_sessions (id SERIAL PRIMARY KEY, player_id INTEGER NOT NULL REFERENCES players(id), score INTEGER NOT NULL, level_reached INTEGER NOT NULL, played_at TIMESTAMP NOT NULL DEFAULT NOW())",
            "CREATE INDEX IF NOT EXISTS game_sessions_score_idx ON game_sessions (score DESC, played_at ASC)",
        )
        try:
            with self._connect() as connection:
                with connection.cursor() as cursor:
                    for statement in statements:
                        cursor.execute(statement)
            self.error = ""
            return True
        except Exception as exc:
            self.error = str(exc)
            return False

    def personal_best(self, username):
        try:
            with self._connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT COALESCE(MAX(s.score), 0) FROM game_sessions s "
                        "JOIN players p ON p.id = s.player_id WHERE p.username = %s",
                        (username,),
                    )
                    return int(cursor.fetchone()[0])
        except Exception as exc:
            self.error = str(exc)
            return None

    def save_result(self, username, score, level):
        try:
            with self._connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO players (username) VALUES (%s) "
                        "ON CONFLICT (username) DO UPDATE SET username = EXCLUDED.username "
                        "RETURNING id",
                        (username,),
                    )
                    player_id = cursor.fetchone()[0]
                    cursor.execute(
                        "INSERT INTO game_sessions (player_id, score, level_reached) "
                        "VALUES (%s, %s, %s)",
                        (player_id, score, level),
                    )
            self.error = ""
            return True
        except Exception as exc:
            self.error = str(exc)
            return False

    def top_scores(self, limit=10):
        try:
            with self._connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT p.username, s.score, s.level_reached, s.played_at "
                        "FROM game_sessions s JOIN players p ON p.id = s.player_id "
                        "ORDER BY s.score DESC, s.played_at ASC LIMIT %s",
                        (limit,),
                    )
                    return cursor.fetchall()
        except Exception as exc:
            self.error = str(exc)
            return None
