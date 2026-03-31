# CSE Pulse — Changes Log

## Session Summary

---

## 1. `backend/scripts/load_faculty.py` — Full Rewrite

**Problem:** Original scraper used generic CSS selectors that didn't match the real UB CSE faculty directory page. Also required Supabase credentials even when just scraping.

**Changes:**
- Rewrote `scrape_faculty_page()` with two-pass logic:
  - Pass 1: Directory listing → name, email, profile_url
  - Pass 2: Each individual profile page → title, office, research area, scholar_id, website
- Moved `from core.database import supabase_client` inside `insert_faculty()` so scraping works without a `.env` file
- Updated `load_from_csv()` to support both roster column names (`Name`, `Title`, `Research Topics`, `Personal Website`, `Google Scholar User ID`) and script-generated column names
- Added `save_csv()` function
- Added `--save-csv PATH` CLI flag to scrape and save CSV without loading to Supabase
- CSV columns: `name, email, scholar_id, area, title, office, profile_url, website`

---

## 2. `backend/collectors/ubnow_rss.py` — RSS URL Fix

**Problem:** Original URL `https://www.buffalo.edu/ubnow/rss.xml` returns 404.

**Change:**
```python
# Before
UB_NOW_RSS_URL = "https://www.buffalo.edu/ubnow/rss.xml"

# After
UB_NOW_RSS_URL = "http://www.buffalo.edu/news/rss/technology.rss"
```

---

## 3. `backend/collectors/google_scholar.py` — Full Rewrite

**Problem:** `scholarly` library scrapes Google Scholar directly and gets blocked with "Cannot Fetch from Google Scholar" for all faculty.

**Solution:** Replaced `scholarly` with **Semantic Scholar public API** (free, no API key needed).

**Key changes:**
- Dropped `scholarly` dependency entirely
- Uses `requests` to call `https://api.semanticscholar.org/graph/v1`
- `search_author_id(name)` — searches author by name, returns S2 authorId
- `clean_name(name)` — strips parenthetical nicknames before searching:
  - `"Lukasz (Luke) Ziarek"` → `"Lukasz Ziarek"`
  - `"Jaroslaw (Jaric) Zola"` → `"Jaroslaw Zola"`
- `get_recent_papers(s2_author_id, cutoff_year)` — fetches papers from cutoff_year onwards, sorted by date descending
- `cutoff_year = current_year - 1` → collects papers from previous year + current year (e.g. 2025 + 2026)
- SOURCE_NAME changed from "Google Scholar" to "Semantic Scholar"
- Uses DOI links where available (`https://doi.org/{doi}`), falls back to S2 paper page

---

## 4. `backend/core/ai_processor.py` — Faculty ID Fix

**Problem:** Prompt used actual Supabase UUIDs as faculty IDs in the roster. LLM followed the example `"faculty_ids": [1, 3]` and returned integers, causing `invalid input syntax for type uuid: "5"` error in Supabase.

**Fix:** Use numeric indices (1, 2, 3...) in the roster sent to the LLM, then map back to real UUIDs after parsing the response.

```python
# Build index → UUID mapping
index_to_uuid = {str(i + 1): f["id"] for i, f in enumerate(faculty_list)}

# Roster uses numeric IDs
roster = "\n".join([
    f"- ID:{i + 1} | {f['name']} | {f.get('area', '')}"
    for i, f in enumerate(faculty_list)
])

# After parsing LLM response, map back to UUIDs
result["faculty_ids"] = [
    index_to_uuid[str(fid)]
    for fid in result.get("faculty_ids", [])
    if str(fid) in index_to_uuid
]
```

---

## 5. `backend/api/routes/articles.py` — UUID Type Fix

**Problem:** `article_id: int` but Supabase IDs are UUIDs (strings).

```python
# Before
def get_article(article_id: int):

# After
def get_article(article_id: str):
```

---

## 6. `backend/api/routes/faculty.py` — UUID Type Fix

**Problem:** `faculty_id: int` in update and delete routes but Supabase IDs are UUIDs.

```python
# Before
def update_faculty(faculty_id: int, ...):
def deactivate_faculty(faculty_id: int):

# After
def update_faculty(faculty_id: str, ...):
def deactivate_faculty(faculty_id: str):
```

---

## 7. `backend/api/routes/feed.py` — Source Filter + Year Sort

**Problem:** No way to filter by source type; Scholar articles were sorted by collection date instead of publication year.

**Changes:**
- Added `source_type: str = Query(None)` parameter
- Added `faculty_id` type fix: `int` → `str`
- When `source_type == "scholar_scrape"`, sorts by `original_published_at` (publication year) instead of `collected_at`

---

## 8. `frontend/src/index.js` — Created (was missing)

React entry point was missing entirely, causing `npm start` to fail.

```js
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
```

---

## 9. `frontend/src/pages/Dashboard.jsx` — Source Toggle + Year Grouping

**Changes:**
- Added source toggle buttons: **All Sources / UB Now / Scholar**
- When Scholar is selected, articles are grouped by publication year with headers (e.g. `2026 (8)`, `2025 (12)`)
- `groupByYear()` helper function groups items by `original_published_at` year
- Category filter still works alongside source filter

---

## 10. `frontend/src/pages/Dashboard.css` — Year Group Styles

Added styles for:
- `.filter-bar-secondary` — smaller secondary filter row
- `.filter-btn-sm` — smaller filter buttons
- `.year-group` / `.year-group-header` / `.year-group-count` — Scholar year grouping

---

## Supabase SQL Run

```sql
-- Enable pgvector
CREATE EXTENSION IF NOT EXISTS vector;

-- Add is_active to faculty table
ALTER TABLE faculty ADD COLUMN IF NOT EXISTS is_active boolean DEFAULT true;

-- Articles table
CREATE TABLE IF NOT EXISTS articles ( ... );

-- Article-faculty join table
CREATE TABLE IF NOT EXISTS article_faculty ( ... );

-- Collection runs log
CREATE TABLE IF NOT EXISTS collection_runs ( ... );

-- Semantic similarity function
CREATE OR REPLACE FUNCTION match_articles(
    query_embedding vector,
    match_threshold float,
    match_count int
)
RETURNS TABLE(id uuid, similarity float)
LANGUAGE sql STABLE
AS $func$
    SELECT id, 1 - (embedding <=> query_embedding) AS similarity
    FROM articles
    WHERE embedding IS NOT NULL
      AND 1 - (embedding <=> query_embedding) > match_threshold
    ORDER BY similarity DESC
    LIMIT match_count;
$func$;
```

---

## How to Run

```powershell
# Backend
cd E:\CSE Pulse\backend
uvicorn api.main:app --reload --port 8000

# Frontend (new terminal)
cd E:\CSE Pulse\frontend
npm start

# Collectors (manual run)
python collectors/ubnow_rss.py
python collectors/google_scholar.py

# Load faculty from CSV
python scripts/load_faculty.py --csv data/faculty_roster.csv
```

---

## GitHub Actions Secrets Required

| Secret | Value |
|--------|-------|
| `SUPABASE_URL` | your Supabase project URL |
| `SUPABASE_KEY` | your anon key |
| `AI_BASE_URL` | `https://api.groq.com/openai/v1` |
| `AI_API_KEY` | your Groq API key |
| `AI_MODEL` | `llama-3.1-8b-instant` |
| `EMBED_MODEL` | `nomic-embed-text` |
