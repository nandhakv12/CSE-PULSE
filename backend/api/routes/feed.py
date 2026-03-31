from fastapi import APIRouter, Query
from core.database import supabase_client

router = APIRouter()


@router.get("/feed")
def get_feed(
    category:    str = Query(None),
    faculty_id:  str = Query(None),
    source_type: str = Query(None),
    limit:       int = Query(50, le=100),
    offset:      int = Query(0),
):
    # Scholar articles: sort by publication year; others by collection date
    order_col = "original_published_at" if source_type == "scholar_scrape" else "collected_at"

    query = supabase_client()\
        .table("articles")\
        .select("*, article_faculty(faculty_id, faculty(name, area))")\
        .eq("is_duplicate", False)\
        .order(order_col, desc=True)\
        .limit(limit)\
        .offset(offset)

    if source_type:
        query = query.eq("source_type", source_type)

    if category:
        query = query.eq("ai_category", category)

    if faculty_id:
        # Filter by faculty via junction table
        linked = supabase_client()\
            .table("article_faculty")\
            .select("article_id")\
            .eq("faculty_id", faculty_id)\
            .execute()
        ids = [r["article_id"] for r in linked.data]
        if not ids:
            return {"items": [], "count": 0}
        query = query.in_("id", ids)

    result = query.execute()
    return {"items": result.data, "count": len(result.data)}
