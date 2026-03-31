import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import feedparser
import datetime
import uuid
from core.metadata     import extract_metadata
from core.ai_processor import ai_process_item, get_embedding
from core.dedup        import url_hash, is_url_duplicate, is_semantic_duplicate
from core.database     import (
    get_active_faculty, save_article, start_run, finish_run
)
from config import MIN_RELEVANCE_TO_STORE

UB_NOW_RSS_URL = "http://www.buffalo.edu/news/rss/technology.rss"
SOURCE_NAME    = "UB Now"
SOURCE_TYPE    = "rss_feed"


def collect():
    run_id = (
        f"ubnow_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        f"_{uuid.uuid4().hex[:6]}"
    )
    start_run(run_id, SOURCE_NAME)

    counts = {"found": 0, "new": 0, "duplicate": 0, "skipped": 0}

    try:
        faculty = get_active_faculty()
        feed    = feedparser.parse(UB_NOW_RSS_URL)

        for entry in feed.entries:
            counts["found"] += 1
            url  = entry.get("link", "")
            hash_val = url_hash(url)

            # Fast dedup: URL hash
            if is_url_duplicate(hash_val):
                counts["duplicate"] += 1
                continue

            # Extract full page metadata
            meta = extract_metadata(url)

            raw_item = {
                "title":       entry.get("title", ""),
                "summary":     entry.get("summary", ""),
                "source_name": SOURCE_NAME,
                "source_type": SOURCE_TYPE,
                "source_url":  url,
                "url_hash":    hash_val,
                "original_published_at": entry.get("published"),
                **{k: v for k, v in meta.items()
                   if k not in ("title", "summary", "source_url")},
            }

            # AI processing
            ai = ai_process_item(raw_item, faculty)

            # Skip low-relevance items
            if ai.get("relevance", 0) < MIN_RELEVANCE_TO_STORE:
                counts["skipped"] += 1
                continue

            # Semantic dedup check
            is_dup, dup_id = is_semantic_duplicate(raw_item["title"])
            if is_dup:
                raw_item["is_duplicate"]    = True
                raw_item["duplicate_of_id"] = dup_id
                counts["duplicate"] += 1
                continue

            # Get embedding and save
            embedding = get_embedding(raw_item["title"])
            save_article(raw_item, ai, run_id, embedding)
            counts["new"] += 1

        finish_run(run_id, counts)

    except Exception as e:
        finish_run(run_id, counts, error=str(e))
        raise

    return counts


if __name__ == "__main__":
    result = collect()
    print(f"UB Now collection complete: {result}")
