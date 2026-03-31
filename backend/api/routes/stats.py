from fastapi import APIRouter
from core.database import supabase_client
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/stats")
def get_stats():
    db = supabase_client()

    week_ago = (datetime.utcnow() - timedelta(days=7)).isoformat()

    # Items collected this week (non-duplicate)
    weekly = db.table("articles")\
        .select("id", count="exact")\
        .gte("collected_at", week_ago)\
        .eq("is_duplicate", False)\
        .execute()

    # Pending review (relevance >= 7 with a LinkedIn draft)
    pending = db.table("articles")\
        .select("id", count="exact")\
        .gte("ai_relevance", 7)\
        .not_.is_("ai_linkedin_draft", "null")\
        .execute()

    # Active sources (distinct sources with at least one successful run)
    runs = db.table("collection_runs")\
        .select("source")\
        .eq("status", "success")\
        .execute()
    active_sources = len(set(r["source"] for r in runs.data))

    # Unique faculty mentioned across all articles
    faculty_mentioned = db.table("article_faculty")\
        .select("faculty_id")\
        .execute()
    unique_faculty = len(set(r["faculty_id"] for r in faculty_mentioned.data))

    return {
        "items_this_week":   weekly.count or 0,
        "faculty_mentioned": unique_faculty,
        "sources_active":    active_sources,
        "pending_review":    pending.count or 0,
    }
