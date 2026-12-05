# App Review Intelligence

A pipeline that turns public Google Play reviews into a short report: what users complain about, and which real reviews show it.

**[Live report](https://jyotimehra0031-bit.github.io/app-review-intelligence/)**

## What it does

1. **Collects** recent public Play Store reviews (India, English) for Swiggy, Blinkit and Zepto into SQLite. Re-runs are incremental, so only new reviews are added. Reviewer names are not stored.
2. **Analyses** every review: sentiment from a multilingual Hugging Face model, and complaint themes from keyword rules (a review can have several themes, including some Hinglish words).
3. **Reports** per app: share of negative reviews, top complaint themes, and example reviews.

About 3,000 reviews were analysed, [3-5 Dec ,2026].

## How reliable is it?

I labelled 100 reviews by hand (45 negative) and compared them with the pipeline (`src/evaluate.py`):

| Check | Result |
|---|---|
| Sentiment: model vs my labels | 75% |
| Sentiment: star rating alone vs my labels | 81% |
| Complaint theme found by the rules (negative reviews only) | 80% (64% before I improved the keywords) |

What I learned:
- The off-the-shelf model did not beat star ratings on this data. It often calls Hinglish complaints "neutral".
- The keyword rules were tuned on the same 100 reviews, so 80% is probably optimistic. The score checks that my theme was found, not that no extra themes were added.
- With only 45 negative reviews, one review moves the theme score by about 2 points.

## Run it yourself

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python src/collect.py     # download reviews
    python src/analyze.py     # sentiment + themes (first run downloads ~1 GB model)
    python src/report.py      # writes docs/index.html

Settings (apps, days back, review cap) are in `src/config.py`.

## Files

| File | Purpose |
|---|---|
| `src/collect.py` | Download reviews into SQLite |
| `src/db.py` | Database and tables |
| `src/analyze.py` | Sentiment and theme tagging |
| `src/themes.py` | Keyword rules for complaint themes |
| `src/report.py` | Builds the HTML report |
| `src/sample_labels.py`, `src/evaluate.py` | Hand-labelled test set and scoring |

## Limitations

- Themes come from keyword rules, so unusual wording and mixed-language text can be missed.
- Play Store reviews skew toward people with strong opinions, and the scraper is unofficial, so it may break if Google changes its pages.
- Only public review text is used.

## Tech

Python, SQLite, pandas, Hugging Face Transformers, scikit-learn.
