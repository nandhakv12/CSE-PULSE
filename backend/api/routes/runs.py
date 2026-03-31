from fastapi import APIRouter, BackgroundTasks
from core.database import supabase_client

router = APIRouter()


@router.get("/runs")
def get_runs(limit: int = 20):
    result = supabase_client()\
        .table("collection_runs")\
        .select("*")\
        .order("started_at", desc=True)\
        .limit(limit)\
        .execute()
    return result.data


@router.post("/runs/trigger")
def trigger_run(source: str, background_tasks: BackgroundTasks):
    """Manually trigger a collector outside the schedule."""
    if source == "ubnow_rss":
        from collectors.ubnow_rss import collect
        background_tasks.add_task(collect)
    elif source == "google_scholar":
        from collectors.google_scholar import collect
        background_tasks.add_task(collect)
    else:
        return {"error": f"Unknown source: {source}"}
    return {"message": f"Triggered {source} collection"}
