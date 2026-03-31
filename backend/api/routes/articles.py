from fastapi import APIRouter, HTTPException
from core.database import get_article_by_id

router = APIRouter()


@router.get("/articles/{article_id}")
def get_article(article_id: str):
    article = get_article_by_id(article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article
