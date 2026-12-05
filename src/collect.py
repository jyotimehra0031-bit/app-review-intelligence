from google_play_scraper import Sort, reviews
import time
from datetime import datetime, timedelta

from config import APPS, BATCH, COUNTRY, DAYS_BACK, LANG, MAX_PER_APP
from db import get_conn


def collect_app(conn, app_id, name):
    conn.execute(
        "INSERT OR REPLACE INTO apps VALUES (?, ?, ?)",
        (app_id, name, "play_store"),
    )

    cutoff = datetime.now() - timedelta(days=DAYS_BACK)
    token = None
    fetched = 0
    added = 0

    while fetched < MAX_PER_APP:
        batch, token = reviews(
            app_id,
            lang=LANG,
            country=COUNTRY,
            sort=Sort.NEWEST,
            count=BATCH,
            continuation_token=token,
        )
        if not batch:
            break

        reached_cutoff = False
        new_in_batch = 0
        for r in batch:
            fetched += 1
            if r["at"] < cutoff:
                reached_cutoff = True
                continue
            text = (r["content"] or "").strip()
            if not text:
                continue
            cur = conn.execute(
                "INSERT OR IGNORE INTO reviews VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    r["reviewId"],
                    app_id,
                    text,
                    r["score"],
                    r["at"].isoformat(),
                    r["thumbsUpCount"],
                    r["reviewCreatedVersion"],
                ),
            )
            new_in_batch += cur.rowcount

        conn.commit()
        added += new_in_batch
        print(f"  {name}: fetched {fetched}, new so far {added}")

        if reached_cutoff or new_in_batch == 0:
            break
        if token is None or getattr(token, "token", None) is None:
            break
        time.sleep(1)

    return added