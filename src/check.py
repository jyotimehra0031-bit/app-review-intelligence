import sqlite3

conn = sqlite3.connect("data/reviews.db")

print("Sentiment counts:")
for row in conn.execute("SELECT sentiment, COUNT(*) FROM analysis GROUP BY sentiment"):
    print("  ", row)

negative = conn.execute(
    "SELECT COUNT(*) FROM analysis WHERE sentiment = 'negative'"
).fetchone()[0]
with_theme = conn.execute(
    "SELECT COUNT(*) FROM analysis WHERE sentiment = 'negative' AND themes != ''"
).fetchone()[0]

print(f"{with_theme} of {negative} negative reviews have at least one theme")