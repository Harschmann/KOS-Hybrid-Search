import sqlite3

def init_db(db_p: str):
    conn = sqlite3.connect(db_p)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY,
            q TEXT,
            k INTEGER,
            alpha REAL,
            lat_ms REAL,
            res_cnt INTEGER,
            err TEXT,
            ts DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print(f"Database initialized at {db_p}")

if __name__ == "__main__":
    init_db("data/metrics/search_logs.db")
