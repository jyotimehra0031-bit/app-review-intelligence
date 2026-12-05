import html
from datetime import datetime
from pathlib import Path

import pandas as pd

from db import get_conn
from themes import THEMES

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"


def load():
    conn = get_conn()
    df = pd.read_sql_query(
        "SELECT r.review_id, ap.name AS app, r.text, r.rating, r.date, "
        "r.thumbs_up, a.sentiment, a.themes "
        "FROM reviews r "
        "JOIN analysis a ON a.review_id = r.review_id "
        "JOIN apps ap ON ap.app_id = r.app_id",
        conn,
    )
    df["themes"] = df["themes"].fillna("").apply(
        lambda s: [t for t in s.split("|") if t]
    )
    return df


def app_section(df, app):
    d = df[df["app"] == app]
    neg = d[d["sentiment"] == "negative"]

    shares = {}
    for theme in THEMES:
        count = sum(theme in ts for ts in neg["themes"])
        shares[theme] = count / len(neg) * 100 if len(neg) else 0
    ranked = sorted(shares, key=shares.get, reverse=True)[:5]

    rows = ""
    for theme in ranked:
        rows += f"<tr><td>{html.escape(theme)}</td><td>{shares[theme]:.0f}%</td></tr>"

    quotes = ""
    top_theme = ranked[0]
    pool = neg[
        neg["themes"].apply(lambda ts: top_theme in ts)
        & neg["text"].str.len().between(40, 300)
    ]
    for _, r in pool.sort_values("thumbs_up", ascending=False).head(3).iterrows():
        quotes += f"<blockquote>“{html.escape(r['text'])}” <small>{r['rating']}★</small></blockquote>"

    pct_neg = len(neg) / len(d) * 100
    return f"""
<section>
  <h2>{html.escape(app)}</h2>
  <p>{len(d):,} reviews · {pct_neg:.0f}% negative · average rating {d['rating'].mean():.2f}</p>
  <table>
    <tr><th>Top complaint themes</th><th>Share of negative reviews</th></tr>
    {rows}
  </table>
  <h3>Example reviews: {html.escape(top_theme)}</h3>
  {quotes}
</section>"""


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>App review report</title>
<style>
body {{ font-family: system-ui, sans-serif; max-width: 800px; margin: 0 auto; padding: 24px; background: #f7f7f5; color: #1d1d1b; }}
section {{ background: #fff; border: 1px solid #e2e2dc; border-radius: 12px; padding: 18px; margin: 16px 0; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ text-align: left; padding: 6px 8px; border-bottom: 1px solid #e2e2dc; }}
blockquote {{ margin: 8px 0; padding: 6px 12px; border-left: 3px solid #ccc; }}
</style></head><body>
<h1>App review report</h1>
<p>Generated {generated} from public Play Store reviews.</p>
{sections}
</body></html>"""


def main():
    df = load()
    apps = sorted(df["app"].unique())
    sections = "".join(app_section(df, a) for a in apps)
    DOCS_DIR.mkdir(exist_ok=True)
    page = PAGE.format(generated=f"{datetime.now():%d %b %Y}", sections=sections)
    (DOCS_DIR / "index.html").write_text(page, encoding="utf-8")
    print("Wrote", DOCS_DIR / "index.html")


if __name__ == "__main__":
    main()