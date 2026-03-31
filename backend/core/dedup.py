import hashlib
from core.ai_processor import get_embedding
from core.database import supabase_client


def url_hash(url: str) -> str:
    """SHA-256 hash of a URL for fast exact deduplication."""
    return hashlib.sha256(url.encode()).hexdigest()


def is_url_duplicate(hash_val: str) -> bool:
    """Check if URL hash already exists in articles table."""
    result = supabase_client()\
        .table("articles")\
        .select("id")\
        .eq("url_hash", hash_val)\
        .execute()
    return len(result.data) > 0


def is_semantic_duplicate(title: str, threshold: float = 0.92) -> tuple:
    """
    Check if a semantically similar article already exists.
    Returns (is_duplicate: bool, duplicate_of_id: int | None)
    """
    try:
        embedding = get_embedding(title)
        result = supabase_client().rpc("match_articles", {
            "query_embedding": embedding,
            "match_threshold":  threshold,
            "match_count":      1,
        }).execute()
        if result.data:
            return True, result.data[0]["id"]
    except Exception:
        # If embedding fails, skip semantic check — URL hash still protects us
        pass
    return False, None
