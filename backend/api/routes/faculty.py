from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from core.database import supabase_client

router = APIRouter()


class FacultyCreate(BaseModel):
    name:        str
    email:       Optional[str] = None
    scholar_id:  Optional[str] = None
    area:        Optional[str] = None
    profile_url: Optional[str] = None


@router.get("/faculty/{faculty_id}")
def get_faculty_by_id(faculty_id: str):
    result = supabase_client()\
        .table("faculty")\
        .select("*")\
        .eq("id", faculty_id)\
        .execute()
    if not result.data:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Faculty not found")
    return result.data[0]


@router.get("/faculty")
def get_faculty():
    result = supabase_client()\
        .table("faculty")\
        .select("*")\
        .eq("is_active", True)\
        .order("name")\
        .execute()
    return result.data


@router.post("/faculty")
def add_faculty(body: FacultyCreate):
    result = supabase_client()\
        .table("faculty")\
        .insert({**body.dict(), "added_by": "manual"})\
        .execute()
    return result.data[0]


@router.put("/faculty/{faculty_id}")
def update_faculty(faculty_id: str, body: FacultyCreate):
    result = supabase_client()\
        .table("faculty")\
        .update(body.dict(exclude_none=True))\
        .eq("id", faculty_id)\
        .execute()
    return result.data[0]


@router.delete("/faculty/{faculty_id}")
def deactivate_faculty(faculty_id: str):
    supabase_client()\
        .table("faculty")\
        .update({"is_active": False})\
        .eq("id", faculty_id)\
        .execute()
    return {"success": True}
