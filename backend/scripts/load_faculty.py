"""
One-time script to scrape the UB CSE faculty directory and load faculty into Supabase.

Usage:
    # Scrape directory + all profile pages → save CSV (~1 min for ~50 faculty)
    python scripts/load_faculty.py \\
      --url "https://engineering.buffalo.edu/computer-science-engineering/people/faculty-directory.html" \\
      --save-csv data/faculty_roster.csv

    # Load saved CSV into Supabase
    python scripts/load_faculty.py --csv data/faculty_roster.csv
"""
import argparse
import csv
import os
import re
import sys
import time

import requests
from bs4 import BeautifulSoup

# Allow running from the backend/ directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_URL = "https://engineering.buffalo.edu"
SKIP_DOMAINS = ["scholar.google.com", "buffalo.edu", "linkedin.com"]


def scrape_faculty_page(url: str) -> list:
    """
    Two-pass scraper for the UB CSE faculty directory.
    Pass 1: Directory listing page → name, email, profile_url
    Pass 2: Each individual profile page → title, office, area, scholar_id, website
    """
    headers = {"User-Agent": "Mozilla/5.0 (CSE-Pulse-Bot/1.0)"}
    r = requests.get(url, headers=headers, timeout=15)
    soup = BeautifulSoup(r.text, "html.parser")

    faculty = []

    # --- PASS 1: Directory listing ---
    for item in soup.select("ul#ubcms-gen-52412937 li"):
        strong = item.select_one("a > strong")
        if not strong:
            continue
        name = strong.get_text(strip=True).rstrip(",").strip()
        if not name:
            continue

        email_el = item.select_one("a[href^='mailto:']")
        email = email_el["href"].replace("mailto:", "").strip() if email_el else None

        profile_el = item.select_one("a[href]")
        profile_url = None
        if profile_el:
            href = profile_el["href"]
            profile_url = href if href.startswith("http") else f"{BASE_URL}{href}"

        faculty.append({
            "name":        name,
            "email":       email,
            "profile_url": profile_url,
            "scholar_id":  None,
            "area":        None,
            "title":       None,
            "office":      None,
            "website":     None,
        })

    print(f"Pass 1 complete: found {len(faculty)} faculty members")

    # --- PASS 2: Individual profile pages ---
    for i, f in enumerate(faculty):
        if not f["profile_url"]:
            continue
        print(f"  [{i+1}/{len(faculty)}] Fetching profile: {f['name']}")
        try:
            pr = requests.get(f["profile_url"], headers=headers, timeout=10)
            psoup = BeautifulSoup(pr.text, "html.parser")

            # Title/Position
            pos_div = psoup.select_one("div.profile-position")
            if pos_div:
                p = pos_div.select_one("p")
                if p:
                    f["title"] = p.get_text(strip=True)

            # Office/Room
            contact_div = psoup.select_one("div#profileinfo-contact")
            if contact_div:
                loc_a = contact_div.select_one("p a")
                if loc_a:
                    f["office"] = loc_a.get_text(strip=True)

            # Research Interests
            research_div = psoup.select_one("div.research-topics")
            if research_div:
                rp = research_div.select_one("p")
                if rp:
                    f["area"] = rp.get_text(strip=True)

            # Google Scholar ID + Personal Website (from Related Links section)
            links_div = psoup.select_one("div#profileinfo-links")
            if links_div:
                for a in links_div.select("a[href]"):
                    href = a["href"]

                    # Scholar ID
                    if "scholar.google.com" in href and not f["scholar_id"]:
                        match = re.search(r"user=([^&]+)", href)
                        if match:
                            f["scholar_id"] = match.group(1)

                    # Personal website — external, non-UB, non-Scholar, non-CV
                    elif (
                        href.startswith("http")
                        and not any(d in href for d in SKIP_DOMAINS)
                        and not href.lower().endswith(".pdf")
                        and not f["website"]
                    ):
                        f["website"] = href

        except Exception as e:
            print(f"    Warning: could not fetch profile for {f['name']}: {e}")

        time.sleep(1)  # polite rate limit between profile requests

    print(f"Pass 2 complete: enriched {len(faculty)} faculty profiles")
    return faculty


def save_csv(faculty_list: list, csv_path: str) -> None:
    """Save faculty list to CSV with all columns."""
    fieldnames = ["name", "email", "scholar_id", "area", "title", "office", "profile_url", "website"]
    os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(faculty_list)
    print(f"Saved {len(faculty_list)} faculty to {csv_path}")


def load_from_csv(csv_path: str) -> list:
    """
    Load faculty from CSV. Supports two column formats:
    - Script-generated: name, email, scholar_id, area, title, office, profile_url, website
    - Roster format:    Name, Title, Research Topics, Personal Website, Google Scholar User ID
    """
    faculty = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Normalize: try roster column names first, fall back to script column names
            name = (row.get("Name") or row.get("name") or "").strip()
            if not name:
                continue
            faculty.append({
                "name":        name,
                "email":       (row.get("email") or "").strip() or None,
                "scholar_id":  (row.get("Google Scholar User ID") or row.get("scholar_id") or "").strip() or None,
                "area":        (row.get("Research Topics") or row.get("area") or "").strip() or None,
                "title":       (row.get("Title") or row.get("title") or "").strip() or None,
                "office":      (row.get("office") or "").strip() or None,
                "profile_url": (row.get("profile_url") or "").strip() or None,
                "website":     (row.get("Personal Website") or row.get("website") or "").strip() or None,
                "added_by":    "csv_import",
            })
    print(f"Loaded {len(faculty)} faculty members from {csv_path}")
    return faculty


def insert_faculty(faculty_list: list) -> None:
    """Insert faculty into Supabase, skipping duplicates by name."""
    from core.database import supabase_client
    db = supabase_client()

    existing = db.table("faculty").select("name").execute()
    existing_names = {r["name"].lower() for r in existing.data}

    new_count = 0
    skip_count = 0

    for f in faculty_list:
        if not f["name"]:
            continue
        if f["name"].lower() in existing_names:
            skip_count += 1
            continue

        db.table("faculty").insert(f).execute()
        existing_names.add(f["name"].lower())
        new_count += 1
        print(f"  Added: {f['name']}")

    print(f"\nDone. {new_count} added, {skip_count} skipped (already exist).")


def main():
    parser = argparse.ArgumentParser(description="Load UB CSE faculty into Supabase")
    parser.add_argument("--url", help="URL of CSE faculty directory page to scrape")
    parser.add_argument("--csv", help="Path to faculty_roster.csv to load into Supabase")
    parser.add_argument("--save-csv", metavar="PATH", help="After scraping --url, save results to this CSV path")
    args = parser.parse_args()

    if not args.url and not args.csv:
        print("Error: provide --url or --csv")
        print('Example: python scripts/load_faculty.py --url "https://engineering.buffalo.edu/..." --save-csv data/faculty_roster.csv')
        sys.exit(1)

    if args.csv:
        faculty = load_from_csv(args.csv)
    else:
        faculty = scrape_faculty_page(args.url)
        if args.save_csv:
            save_csv(faculty, args.save_csv)
            print(f"\nCSV saved. Review {args.save_csv}, then run:")
            print(f"  python scripts/load_faculty.py --csv {args.save_csv}")
            return

    if not faculty:
        print("No faculty found. Check the URL or CSV path.")
        sys.exit(1)

    insert_faculty(faculty)


if __name__ == "__main__":
    main()
