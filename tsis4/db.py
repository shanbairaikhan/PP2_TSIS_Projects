import psycopg2

DB_CONFIG = {
    "dbname": "snake_game",
    "user": "postgres",
    "password": "12345",
    "host": "localhost",
    "port": 5432
}


class Database:
    def __init__(self):
        self.conn = psycopg2.connect(**DB_CONFIG)
        self.cur = self.conn.cursor()

    # ---------- PLAYER ----------
    def get_or_create_player(self, username):
        self.cur.execute(
            "SELECT id FROM players WHERE username = %s",
            (username,)
        )
        player = self.cur.fetchone()

        if player:
            return player[0]

        self.cur.execute(
            "INSERT INTO players (username) VALUES (%s) RETURNING id",
            (username,)
        )
        return self.cur.fetchone()[0]

    # ---------- SAVE GAME ----------
    def save_game(self, player_id, score, level):
        self.cur.execute(
            """
            INSERT INTO game_sessions (player_id, score, level_reached)
            VALUES (%s, %s, %s)
            """,
            (player_id, score, level)
        )

    # ---------- LEADERBOARD ----------
    def get_top_scores(self):
        self.cur.execute(
            """
            SELECT p.username, g.score, g.level_reached, g.played_at
            FROM game_sessions g
            JOIN players p ON p.id = g.player_id
            ORDER BY g.score DESC
            LIMIT 10
            """
        )
        return self.cur.fetchall()

    # ---------- PERSONAL BEST ----------
    def get_personal_best(self, player_id):
        self.cur.execute(
            """
            SELECT MAX(score)
            FROM game_sessions
            WHERE player_id = %s
            """,
            (player_id,)
        )
        result = self.cur.fetchone()[0]
        return result if result else 0

    def close(self):
        self.cur.close()
        self.conn.close()