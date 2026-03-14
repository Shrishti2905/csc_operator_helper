import sqlite3

conn = sqlite3.connect("edge_cache.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS logs(
id INTEGER PRIMARY KEY AUTOINCREMENT,
command TEXT,
document TEXT,
synced INTEGER DEFAULT 0
)
""")

conn.commit()

def save_log(command,document):

    cursor.execute(
        "INSERT INTO logs(command,document) VALUES(?,?)",
        (command,document)
    )

    conn.commit()


def get_unsynced():

    cursor.execute(
        "SELECT * FROM logs WHERE synced=0"
    )

    return cursor.fetchall()


def mark_synced(id):

    cursor.execute(
        "UPDATE logs SET synced=1 WHERE id=?",
        (id,)
    )

    conn.commit()