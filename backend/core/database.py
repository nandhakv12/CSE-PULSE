import datetime
from functools import lru_cache
from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY


@lru_cache(maxsize=1)
def supabase_client() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def get_active_faculty() -> list:
    result = supabase_client()\
        .table("faculty")\
        .select("id, name, email, area, scholar_id, profile_url")\
        .eq("is_active", True)\
        .execute()
    return result.data


def save_article(item: dict, ai: dict, run_id: str, embedding: list = None) -> int:
    """
    Insert a fully enriched article into Supabase.
    Returns the new article ID.
    """
    payload = {
        # Content
        "title":                 item.get("title"),
        "summary":               item.get("summary"),
        "full_text":             item.get("full_text"),

        # Source metadata
        "source_name":           item.get("source_name"),
        "source_type":           item.get("source_type"),
        "source_url":            item.get("source_url"),
        "source_domain":         item.get("source_domain"),
        "source_favicon_url":    item.get("source_favicon_url"),
        "original_author":       item.get("original_author"),
        "original_published_at": item.get("original_published_at"),

        # Collection metadata
        "run_id":                run_id,
        "collector_version":     "1.0.0",

        # AI enrichment
        "ai_summary":            ai.get("summary"),
        "ai_category":           ai.get("category"),
        "ai_relevance":          ai.get("relevance"),
        "ai_linkedin_draft":     ai.get("linkedin"),
        "ai_processed_at":       datetime.datetime.utcnow().isoformat(),

        # Dedup
        "url_hash":              item["url_hash"],
        "is_duplicate":          item.get("is_duplicate", False),
        "duplicate_of_id":       item.get("duplicate_of_id"),
    }

    if embedding:
        payload["embedding"] = embedding

    result = supabase_client().table("articles").insert(payload).execute()
    article_id = result.data[0]["id"]

    # Save faculty links
    match_method = ai.get("match_method", "ai_semantic")
    for fid in ai.get("faculty_ids", []):
        supabase_client().table("article_faculty").insert({
            "article_id":   article_id,
            "faculty_id":   fid,
            "match_method": match_method,
            "confidence":   90,
        }).execute()

    return article_id


def get_article_id_by_hash(hash_val: str) -> str | None:
    """Find an existing article's ID by its URL hash."""
    result = supabase_client()\
        .table("articles")\
        .select("id")\
        .eq("url_hash", hash_val)\
        .execute()
    return result.data[0]["id"] if result.data else None


def add_faculty_link(article_id: str, faculty_id: str, match_method: str = "coauthor") -> None:
    """Link a faculty member to an existing article, skipping if already linked."""
    existing = supabase_client()\
        .table("article_faculty")\
        .select("id")\
        .eq("article_id", article_id)\
        .eq("faculty_id", faculty_id)\
        .execute()
    if not existing.data:
        supabase_client().table("article_faculty").insert({
            "article_id":   article_id,
            "faculty_id":   faculty_id,
            "match_method": match_method,
            "confidence":   95,
        }).execute()


def get_article_by_id(article_id: str) -> dict | None:
    result = supabase_client()\
        .table("articles")\
        .select("*, article_faculty(faculty_id, faculty(name, area))")\
        .eq("id", article_id)\
        .execute()
    return result.data[0] if result.data else None


def start_run(run_id: str, source: str) -> None:
    supabase_client().table("collection_runs").insert({
        "run_id":     run_id,
        "source":     source,
        "started_at": datetime.datetime.utcnow().isoformat(),
        "status":     "running",
    }).execute()


def finish_run(run_id: str, counts: dict, error: str = None) -> None:
    supabase_client().table("collection_runs").update({
        "finished_at":     datetime.datetime.utcnow().isoformat(),
        "status":          "error" if error else "success",
        "error_message":   error,
        "items_found":     counts.get("found", 0),
        "items_new":       counts.get("new", 0),
        "items_duplicate": counts.get("duplicate", 0),
        "items_skipped":   counts.get("skipped", 0),
    }).eq("run_id", run_id).execute()
