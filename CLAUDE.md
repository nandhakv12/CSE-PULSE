# CLAUDE.md — CSE Pulse
**Faculty Activity Monitoring & Digest System**
University at Buffalo — Department of Computer Science & Engineering

---

## BEFORE YOU WRITE ANY CODE

Read this file top to bottom. For detailed specs, read the files in `docs/`:
- `docs/ARCHITECTURE.md` — folder structure, tech stack, environment variables
- `docs/DATABASE.md` — full Supabase SQL schema, all tables and functions
- `docs/IMPLEMENTATION.md` — all Python module code (collectors, core, API)
- `docs/FRONTEND.md` — React pages specification
- `docs/WORKFLOWS.md` — GitHub Actions, setup steps, team division

---

## 1. WHAT WE ARE BUILDING

CSE Pulse is an AI-powered faculty activity monitoring platform for UB CSE. It:
1. Automatically collects mentions of faculty/staff/students from online sources
2. Uses a local LLM (Ollama) to enrich content — name matching, summarization, relevance scoring, LinkedIn post drafting
3. Deduplicates using SHA-256 URL hash + semantic embedding similarity
4. Stores everything with full source metadata + collection audit trail in Supabase
5. Displays a live filterable web dashboard with faculty profiles, digest review, source health

---

## 2. THE PROBLEM

The CSE department has no systematic way to track public faculty activity. Good stories — publications, grants, talks, student wins — go unnoticed because:
- Faculty are too busy to self-report
- No tool monitors all relevant sources
- When the dedicated comms person left, the process collapsed
- There is no audit trail of what was collected, when, and from where

---

## 3. PHASE 1 SCOPE (BUILD THIS NOW)

**Sources:**
- UB Now RSS Feed: `https://www.buffalo.edu/news/news-releases/news-by-topic/science-and-technology.html`
- Google Scholar: via `scholarly` Python library, one profile per faculty

**Do NOT build Phase 2 sources yet:** arXiv, IEEE, ACM, NSF API, NIH API, LinkedIn, local news, DBLP, USENIX. They are documented in `docs/ARCHITECTURE.md` for future reference only.

---

## 4. TECH STACK (FINAL — DO NOT CHANGE)

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| API | FastAPI + Uvicorn |
| RSS | feedparser |
| Scraping | BeautifulSoup4 + requests |
| Scholar | scholarly |
| Scheduler | APScheduler 3.x |
| LLM dev | Ollama — llama3.1:8b (free, local) |
| Embeddings | Ollama — nomic-embed-text |
| LLM prod | Groq API — llama3.1-8b (free tier, swap via .env) |
| LLM client | openai SDK (OpenAI-compatible, works with both) |
| Database | Supabase (hosted PostgreSQL + pgvector) |
| Frontend | React.js + axios + react-router-dom |
| Hosting frontend | Vercel (free) |
| Hosting backend | GitHub Actions cron (free, serverless) |
| Scheduling prod | GitHub Actions (replaces APScheduler in production) |

---

## 5. KEY ARCHITECTURAL DECISIONS

1. **Ollama locally → Groq in production.** Swap by changing 3 lines in `.env`. Code never changes.
2. **Two dedup layers.** SHA-256 URL hash (fast, exact) + semantic embedding cosine similarity (smart, catches same story from different sources). Threshold: 0.92.
3. **Full metadata on every article.** source_url, source_domain, favicon_url, original_author, original_published_at, collected_at, run_id, collector_version.
4. **Every item goes through AI.** Name matching, category tag, relevance score 1–10, 2-sentence summary, LinkedIn draft if score ≥ 7.
5. **Min relevance = 3.** Items scored below 3 are discarded before storage.
6. **Faculty managed via UI.** Add button in dashboard → POST /api/faculty. No CSV editing after initial load.
7. **Collection runs are logged.** Every scheduled or manual run creates a `collection_runs` record with item counts and status.
8. **Supabase keep-alive.** GitHub Actions pings Supabase every 3 days to prevent free tier 7-day pause.

---

## 6. FOLDER STRUCTURE

```
cse-pulse/
├── CLAUDE.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── IMPLEMENTATION.md
│   ├── FRONTEND.md
│   └── WORKFLOWS.md
├── backend/
│   ├── requirements.txt
│   ├── config.py
│   ├── collectors/
│   │   ├── __init__.py
│   │   ├── ubnow_rss.py
│   │   └── google_scholar.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── metadata.py
│   │   ├── ai_processor.py
│   │   ├── dedup.py
│   │   ├── database.py
│   │   └── scheduler.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── routes/
│   │       ├── feed.py
│   │       ├── faculty.py
│   │       ├── articles.py
│   │       ├── runs.py
│   │       └── stats.py
│   ├── scripts/
│   │   └── load_faculty.py
│   └── data/
│       └── faculty_roster.csv
├── frontend/
│   ├── package.json
│   └── src/
│       ├── App.jsx
│       ├── api/client.js
│       ├── pages/
│       │   ├── Dashboard.jsx
│       │   ├── Faculty.jsx
│       │   ├── ArticleDetail.jsx
│       │   ├── DigestReview.jsx
│       │   └── Sources.jsx
│       └── components/
│           ├── Navbar.jsx
│           ├── FeedItem.jsx
│           ├── StatCard.jsx
│           ├── FacultyCard.jsx
│           └── SourceCard.jsx
└── .github/
    └── workflows/
        ├── collect.yml
        └── keep_alive.yml
```

---

## 7. ENVIRONMENT VARIABLES

### `.env.example`
```env
# Supabase
SUPABASE_URL=https://xxxxxxxxxxxx.supabase.co
SUPABASE_KEY=your-anon-key-here

# Ollama — development (local, free)
AI_BASE_URL=http://localhost:11434/v1
AI_API_KEY=ollama
AI_MODEL=llama3.1:8b
EMBED_MODEL=nomic-embed-text

# Groq — production swap (change these 3 lines only)
# AI_BASE_URL=https://api.groq.com/openai/v1
# AI_API_KEY=gsk_your_groq_key_here
# AI_MODEL=llama-3.1-8b-instant

# App
ENVIRONMENT=development
API_PORT=8000
FRONTEND_URL=http://localhost:3000
RSS_INTERVAL_HOURS=6
SCHOLAR_INTERVAL_HOURS=24
MIN_RELEVANCE_TO_STORE=3
```

### `config.py`
```python
import os
from dotenv import load_dotenv
load_dotenv()

SUPABASE_URL           = os.environ["SUPABASE_URL"]
SUPABASE_KEY           = os.environ["SUPABASE_KEY"]
AI_BASE_URL            = os.getenv("AI_BASE_URL",  "http://localhost:11434/v1")
AI_API_KEY             = os.getenv("AI_API_KEY",   "ollama")
AI_MODEL               = os.getenv("AI_MODEL",     "llama3.1:8b")
EMBED_MODEL            = os.getenv("EMBED_MODEL",  "nomic-embed-text")
ENVIRONMENT            = os.getenv("ENVIRONMENT",  "development")
FRONTEND_URL           = os.getenv("FRONTEND_URL", "http://localhost:3000")
RSS_INTERVAL_HOURS     = int(os.getenv("RSS_INTERVAL_HOURS",     6))
SCHOLAR_INTERVAL_HOURS = int(os.getenv("SCHOLAR_INTERVAL_HOURS", 24))
MIN_RELEVANCE_TO_STORE = int(os.getenv("MIN_RELEVANCE_TO_STORE", 3))
```

---

## 8. WORK DIVISION — 4 PEOPLE

| Person | Owns | Week 1 | Week 2 | Week 3 | Week 4 |
|--------|------|--------|--------|--------|--------|
| P1 | `collectors/ubnow_rss.py` + `scripts/load_faculty.py` | Scrape faculty page → CSV | RSS collector working | Test + fix name matching | Integration |
| P2 | `core/database.py` + `core/dedup.py` + all API routes | Supabase schema + DB module | Dedup + FastAPI routes | API endpoints tested | Integration |
| P3 | All `frontend/` | React shell + routing | Dashboard + Faculty pages | Digest + Sources pages | Polish + demo |
| P4 | `collectors/google_scholar.py` + `core/scheduler.py` + GitHub Actions | Scholar collector | Scheduler wired up | GitHub Actions deployed | Integration |

**Shared by all (build in Week 1 together):**
- `core/metadata.py`
- `core/ai_processor.py`
- `config.py` and `.env.example`

---

## 9. HOW TO START

```bash
# 1. Install Ollama and pull models
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.1:8b
ollama pull nomic-embed-text
ollama serve

# 2. Set up Supabase
# Go to supabase.com → new project → run SQL from docs/DATABASE.md

# 3. Clone and configure
git clone https://github.com/nandhakv12/cse-pulse
cd cse-pulse
cp .env.example .env   # fill in SUPABASE_URL and SUPABASE_KEY

# 4. Install backend dependencies
cd backend && pip install -r requirements.txt

# 5. Load faculty roster (provide your CSE faculty page URL)
python scripts/load_faculty.py

# 6. Run first collection manually
python collectors/ubnow_rss.py
python collectors/google_scholar.py

# 7. Start backend
uvicorn api.main:app --reload --port 8000

# 8. Start frontend
cd ../frontend && npm install && npm start
```

---

## 10. IMPORTANT RULES FOR CLAUDE CODE

- Always read `docs/` files for full implementation details before writing code
- Never hardcode URLs, model names, or credentials — always use `config.py`
- Never commit `.env` — only `.env.example` goes to git
- All DB operations go through `core/database.py` — never call supabase directly from routes
- The AI processor JSON fallback handler must never be removed
- Add `time.sleep(2)` between Google Scholar author fetches to avoid rate limiting
- Never store `full_text` for Scholar items — abstract only (Supabase 500MB limit)
- When adding Phase 2 sources, use `collectors/ubnow_rss.py` as the template
- Test each collector standalone: `python collectors/ubnow_rss.py`
- Google Scholar `scholarly` calls fail intermittently — always wrap per-faculty in try/except
