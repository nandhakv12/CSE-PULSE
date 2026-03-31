import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import datetime
import uuid
import time
import hashlib
import requests
from core.dedup    import url_hash, is_url_duplicate
from core.database import (
    get_active_faculty, save_article, start_run, finish_run,
    get_article_id_by_hash, add_faculty_link,
)

SOURCE_NAME = "Semantic Scholar"
SOURCE_TYPE = "scholar_scrape"

S2_API     = "https://api.semanticscholar.org/graph/v1"
HEADERS    = {"User-Agent": "CSE-Pulse-Bot/1.0"}
PAPER_FIELDS = "title,year,abstract,authors,externalIds,openAccessPdf,publicationDate"


def clean_name(name: str) -> str:
    """
    Normalize a faculty name for Semantic Scholar search.
    - Strip parenthetical nicknames: "Lukasz (Luke) Ziarek" -> "Lukasz Ziarek"
    - Strip parenthetical suffixes: "Jaroslaw (Jaric) Zola" -> "Jaroslaw Zola"
    - Normalize accented/special chars: "A. Erdem Sariyuce" stays as-is (S2 handles it)
    """
    import re
    return re.sub(r'\s*\([^)]*\)', '', name).strip()


def search_author_id(name: str) -> str | None:
    """Search Semantic Scholar for an author by name, return their S2 authorId."""
    cleaned = clean_name(name)
    for query in [cleaned, name]:
        try:
            r = requests.get(
                f"{S2_API}/author/search",
                params={"query": query, "fields": "authorId,name", "limit": 1},
                headers=HEADERS,
                timeout=10,
            )
            if r.status_code == 429:
                print(f"    Rate limited by Semantic Scholar (429) — sleeping 30s")
                time.sleep(30)
                continue
            if r.status_code != 200:
                print(f"    API error {r.status_code} for query: {query}")
                continue
            results = r.json().get("data", [])
            if results:
                return results[0]["authorId"]
        except Exception as e:
            print(f"    Exception during author search: {e}")
    return None


def get_recent_papers(s2_author_id: str, cutoff_year: int) -> list:
    """Fetch papers for an author published in cutoff_year or later."""
    try:
        r = requests.get(
            f"{S2_API}/author/{s2_author_id}/papers",
            params={
                "fields": PAPER_FIELDS,
                "limit":  50,
                "sort":   "publicationDate:desc",
            },
            headers=HEADERS,
            timeout=15,
        )
        papers = r.json().get("data", [])
        return [p for p in papers if (p.get("year") or 0) >= cutoff_year]
    except Exception:
        return []


def collect():
    run_id = (
        f"scholar_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        f"_{uuid.uuid4().hex[:6]}"
    )
    start_run(run_id, SOURCE_NAME)

    counts       = {"found": 0, "new": 0, "duplicate": 0, "skipped": 0}
    faculty_list = get_active_faculty()
    current_year = datetime.datetime.utcnow().year
    cutoff_year  = current_year - 1  # current year + previous year

    try:
        for faculty_member in faculty_list:
            name = faculty_member.get("name", "")
            print(f"  Fetching papers for: {name}")

            s2_id = search_author_id(name)
            if not s2_id:
                print(f"    Author not found on Semantic Scholar")
                time.sleep(1)
                continue

            papers = get_recent_papers(s2_id, cutoff_year)
            print(f"    Found {len(papers)} recent papers (>= {cutoff_year})")

            for paper in papers:
                counts["found"] += 1

                title = paper.get("title", "")
                if not title:
                    continue

                # Build URL — prefer DOI, then S2 page
                ext_ids = paper.get("externalIds") or {}
                doi     = ext_ids.get("DOI")
                pub_url = (
                    f"https://doi.org/{doi}" if doi
                    else f"https://www.semanticscholar.org/paper/{paper.get('paperId', '')}"
                )

                hash_val = url_hash(pub_url)
                if is_url_duplicate(hash_val):
                    # Paper already saved — link this co-author faculty to it
                    existing_id = get_article_id_by_hash(hash_val)
                    if existing_id:
                        add_faculty_link(existing_id, faculty_member["id"], "coauthor")
                    counts["duplicate"] += 1
                    continue

                # Abstract: prefer full abstract, fall back to empty
                abstract = paper.get("abstract") or ""

                # Authors as comma-separated string
                authors = ", ".join(
                    a.get("name", "") for a in (paper.get("authors") or [])
                )

                pub_year = paper.get("year") or ""

                raw_item = {
                    "title":                 title,
                    "summary":               abstract,
                    "source_name":           SOURCE_NAME,
                    "source_type":           SOURCE_TYPE,
                    "source_url":            pub_url,
                    "source_domain":         "semanticscholar.org",
                    "source_favicon_url":    "https://www.semanticscholar.org/favicon.ico",
                    "original_author":       authors,
                    "original_published_at": str(pub_year),
                    "url_hash":              hash_val,
                }

                # Skip AI entirely — we know who owns this paper and it's always relevant
                ai = {
                    "faculty_ids":  [faculty_member["id"]],
                    "match_method": "direct",
                    "category":     "publication",
                    "relevance":    8,
                    "summary":      abstract,
                    "linkedin":     None,
                }

                save_article(raw_item, ai, run_id, embedding=None)
                counts["new"] += 1

            time.sleep(5)  # polite rate limit between authors

        finish_run(run_id, counts)

    except Exception as e:
        finish_run(run_id, counts, error=str(e))
        raise

    return counts


if __name__ == "__main__":
    result = collect()
    print(f"Semantic Scholar collection complete: {result}")
