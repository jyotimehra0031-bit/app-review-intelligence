import pandas as pd

from db import get_conn

conn = get_conn()
df = pd.read_sql_query(
    "SELECT r.review_id, ap.name AS app, r.text "
    "FROM reviews r JOIN apps ap ON ap.app_id = r.app_id "
    "WHERE LENGTH(r.text) >= 15",
    conn,
)
sample = df.sample(n=100, random_state=42)
sample["hand_sentiment"] = ""
sample["hand_theme"] = ""
sample.to_csv("data/labeling_sample.csv", index=False)
print("Saved", len(sample), "reviews to data/labeling_sample.csv")