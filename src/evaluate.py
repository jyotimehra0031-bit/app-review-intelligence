import json
from pathlib import Path

import pandas as pd

from analyze import rating_sentiment
from db import get_conn

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "data" / "labeling_sample.csv"
DOCS_DIR = ROOT / "docs"


def main():
    hand = pd.read_csv(LABELS, encoding="utf-8-sig")
    hand = hand[hand["hand_sentiment"].notna()].copy()
    hand["hand_sentiment"] = hand["hand_sentiment"].astype(str).str.strip().str.lower()
    hand["hand_theme"] = hand["hand_theme"].fillna("other").astype(str).str.strip().str.lower()

    conn = get_conn()
    pred = pd.read_sql_query(
        "SELECT a.review_id, a.sentiment, a.themes, r.rating "
        "FROM analysis a JOIN reviews r ON r.review_id = a.review_id",
        conn,
    )
    df = hand.merge(pred, on="review_id", how="inner")
    df["themes_list"] = df["themes"].fillna("").apply(
        lambda s: [t.lower() for t in s.split("|") if t]
    )

    # 1) sentiment: model vs your labels, and stars vs your labels
    sent_acc = (df["hand_sentiment"] == df["sentiment"]).mean()
    stars = df["rating"].apply(
        lambda r: rating_sentiment(None if pd.isna(r) else int(r))[0]
    )
    stars_acc = (df["hand_sentiment"] == stars).mean()

    # 2) themes: did the rules find your theme?
    def theme_ok(row):
        if row["hand_theme"] == "other":
            return len(row["themes_list"]) == 0
        return row["hand_theme"] in row["themes_list"]

    neg = df[df["hand_sentiment"] == "negative"]
    theme_acc = neg.apply(theme_ok, axis=1).mean()

    result = {
        "n_labelled": int(len(df)),
        "n_negative": int(len(neg)),
        "sentiment_accuracy": round(float(sent_acc), 3),
        "sentiment_accuracy_stars_baseline": round(float(stars_acc), 3),
        "theme_hit_rate": round(float(theme_acc), 3),
    }    
    
    DOCS_DIR.mkdir(exist_ok=True)
    (DOCS_DIR / "evaluation.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))

    print("\nSentiment mistakes (you vs model):")
    wrong = df[df["hand_sentiment"] != df["sentiment"]].head(8)
    for _, r in wrong.iterrows():
        print(f"- you: {r['hand_sentiment']} | model: {r['sentiment']} | {str(r['text'])[:100]}")

    print("\nTheme mistakes (you vs rules):")
    bad = neg[~neg.apply(theme_ok, axis=1)].head(40)
    for _, r in bad.iterrows():
        print(f"- you: {r['hand_theme']} | rules: {r['themes_list']} | {str(r['text'])[:100]}")


if __name__ == "__main__":
    main()