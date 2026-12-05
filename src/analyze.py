from config import SENTIMENT_MODE, SENTIMENT_MODEL
from db import get_conn
from themes import tag_themes

LABEL_MAP = {
    "label_0": "negative", "label_1": "neutral", "label_2": "positive",
    "negative": "negative", "neutral": "neutral", "positive": "positive",
}
CHUNK = 256


def rating_sentiment(rating):
    if rating is None:
        return "neutral", 0.0
    if rating <= 2:
        return "negative", 1.0
    if rating == 3:
        return "neutral", 1.0
    return "positive", 1.0


def load_model():
    from transformers import pipeline
    print("Loading model (the first run downloads about 1 GB)...")
    return pipeline(
        "text-classification", model=SENTIMENT_MODEL, truncation=True, max_length=128
    )


def main():
    conn = get_conn()
    rows = conn.execute(
        "SELECT r.review_id, r.text, r.rating FROM reviews r "
        "LEFT JOIN analysis a ON a.review_id = r.review_id "
        "WHERE a.review_id IS NULL"
    ).fetchall()

    if not rows:
        print("Nothing new to analyse.")
        return

    print(f"Analysing {len(rows)} reviews (sentiment mode: {SENTIMENT_MODE})")
    clf = load_model() if SENTIMENT_MODE == "model" else None

    for i in range(0, len(rows), CHUNK):
        chunk = rows[i:i + CHUNK]
        if clf is not None:
            preds = clf([r[1][:500] for r in chunk], batch_size=32)
            sentiments = [
                (LABEL_MAP.get(p["label"].lower(), "neutral"), float(p["score"]))
                for p in preds
            ]
        else:
            sentiments = [rating_sentiment(r[2]) for r in chunk]

        conn.executemany(
            "INSERT OR REPLACE INTO analysis VALUES (?, ?, ?, ?)",
            [
                (r[0], s[0], s[1], "|".join(tag_themes(r[1])))
                for r, s in zip(chunk, sentiments)
            ],
        )
        conn.commit()
        print(f"  analysed {min(i + CHUNK, len(rows))} / {len(rows)}")


if __name__ == "__main__":
    main()