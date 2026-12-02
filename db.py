import sqlite3
from config import DB_PATH

def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")   # lets dashboard read while ingestors write
    conn.execute("""CREATE TABLE IF NOT EXISTS ticks (
        ts INTEGER, symbol TEXT, price REAL, qty REAL)""")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_sym_ts ON ticks(symbol, ts)")
    return conn
