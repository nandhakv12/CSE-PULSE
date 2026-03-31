import os
from pathlib import Path
from dotenv import load_dotenv

# Walk up from this file's location to find .env
_root = Path(__file__).parent
for _ in range(3):
    if (_root / ".env").exists():
        load_dotenv(_root / ".env")
        break
    _root = _root.parent
else:
    load_dotenv()  # fallback: search cwd

# Supabase
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]

# AI / LLM — swap dev/prod by changing .env only
AI_BASE_URL  = os.getenv("AI_BASE_URL", "http://localhost:11434/v1")
AI_API_KEY   = os.getenv("AI_API_KEY",  "ollama")
AI_MODEL     = os.getenv("AI_MODEL",    "llama3.1:8b")
EMBED_MODEL  = os.getenv("EMBED_MODEL", "nomic-embed-text")

# Scheduler
RSS_INTERVAL_HOURS     = int(os.getenv("RSS_INTERVAL_HOURS", 6))
SCHOLAR_INTERVAL_HOURS = int(os.getenv("SCHOLAR_INTERVAL_HOURS", 24))
MIN_RELEVANCE_TO_STORE = int(os.getenv("MIN_RELEVANCE_TO_STORE", 3))

# App
ENVIRONMENT  = os.getenv("ENVIRONMENT", "development")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
