import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import datetime


def extract_metadata(url: str) -> dict:
    """
    Given any URL, extract all available metadata.
    Returns a dict with source_url, title, summary, author,
    published_at, domain, favicon_url, full_text.
    Never raises — returns partial data on failure.
    """
    base = {
        "source_url":         url,
        "source_domain":      urlparse(url).netloc,
        "source_favicon_url": f"https://{urlparse(url).netloc}/favicon.ico",
        "collected_at":       datetime.datetime.utcnow().isoformat(),
    }
    try:
        headers = {"User-Agent": "Mozilla/5.0 (CSE-Pulse-Bot/1.0)"}
        r = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")

        def og(prop):
            el = soup.find("meta", property=f"og:{prop}")
            return el["content"].strip() if el and el.get("content") else None

        def meta(name):
            el = soup.find("meta", attrs={"name": name})
            return el["content"].strip() if el and el.get("content") else None

        return {
            **base,
            "title": (
                og("title") or
                (soup.title.string.strip() if soup.title else None)
            ),
            "summary": (
                og("description") or
                meta("description") or
                meta("twitter:description")
            ),
            "original_author": (
                meta("author") or
                og("article:author") or
                meta("twitter:creator")
            ),
            "original_published_at": (
                meta("article:published_time") or
                og("article:published_time") or
                meta("pubdate")
            ),
            "full_text": soup.get_text(separator=" ", strip=True)[:5000],
        }
    except Exception as e:
        return {**base, "metadata_error": str(e)}
