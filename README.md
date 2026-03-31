# CSE Pulse

**AI-powered faculty activity monitoring for UB CSE Department**

Automatically collects mentions of faculty from UB Now RSS and Google Scholar, enriches them with Ollama LLM (name matching, categorization, relevance scoring, LinkedIn drafts), deduplicates via SHA-256 + semantic embeddings, and displays everything on a live React dashboard.

---

## Quick Start

### 1. Install Ollama + pull models (for local dev)
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.1:8b
ollama pull nomic-embed-text
ollama serve
```

### 2. Set up Supabase
1. Go to [supabase.com](https://supabase.com) → New project → name it `cse-pulse`
2. In SQL Editor, run all SQL from `CLAUDE.md` Section 6 (in order: vector extension, faculty, collection_runs, articles, article_faculty, indexes, match_articles function)
3. Copy your Project URL and anon key

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env — fill in SUPABASE_URL and SUPABASE_KEY
```

### 4. Install backend + load faculty
```bash
cd backend
pip install -r requirements.txt

# Load faculty from UB CSE page
python scripts/load_faculty.py --url "https://engineering.buffalo.edu/computer-science-engineering/people/faculty.html"

# Or load from CSV
python scripts/load_faculty.py --csv data/faculty_roster.csv
```

### 5. Run collectors manually
```bash
python collectors/ubnow_rss.py
python collectors/google_scholar.py
```

### 6. Start backend
```bash
uvicorn api.main:app --reload --port 8000
```

### 7. Start frontend
```bash
cd ../frontend
npm install
npm start   # opens http://localhost:3000
```

---

## Production (Groq + GitHub Actions)

1. Swap 3 lines in `.env` to use Groq instead of Ollama:
```env
AI_BASE_URL=https://api.groq.com/openai/v1
AI_API_KEY=gsk_your_groq_key_here
AI_MODEL=llama-3.1-8b-instant
```

2. Add GitHub repo secrets: `SUPABASE_URL`, `SUPABASE_KEY`, `AI_BASE_URL`, `AI_API_KEY`, `AI_MODEL`, `EMBED_MODEL`

3. Push to GitHub — collectors run on schedule via `.github/workflows/collect.yml`

4. Deploy frontend to Vercel — connect GitHub repo, set `REACT_APP_API_URL` env var to your backend URL

---

## Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11 + FastAPI |
| LLM (dev) | Ollama — llama3.1:8b |
| LLM (prod) | Groq API — llama-3.1-8b-instant |
| Embeddings | nomic-embed-text (768 dims) |
| Database | Supabase (PostgreSQL + pgvector) |
| Frontend | React.js + react-router-dom + axios |
| Scheduling | APScheduler (dev) / GitHub Actions (prod) |
| Hosting | Vercel (frontend) + GitHub Actions (backend) |
