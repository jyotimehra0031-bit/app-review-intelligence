import sqlite3

def get_conn():
    conn = sqlite3.connect("data/reviews.db")
    conn.execute("""CREATE TABLE IF NOT EXISTS apps (
        app_id TEXT PRIMARY KEY,
        name TEXT,
        source TEXT
    )""")

    
    conn.execute("""CREATE TABLE IF NOT EXISTS reviews (
            review_id TEXT PRIMARY KEY,
            app_id ,
            text TEXT,
            rating INTEGER,
            date TEXT,
            thumbs_up INTEGER,
            app_version TEXT
        )""")

    conn.execute("""CREATE TABLE IF NOT EXISTS analysis (
            review_id TEXT PRIMARY KEY,
            sentiment TEXT,
            score REAL,
            themes TEXT
        )""")

    conn.commit()
    return conn

if __name__ == "__main__":
    conn=get_conn()
    print("Database tables created successfully!")
    conn.close()









