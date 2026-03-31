import json
from openai import OpenAI
from config import AI_BASE_URL, AI_API_KEY, AI_MODEL, EMBED_MODEL

llm = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)


def ai_process_item(raw_item: dict, faculty_list: list) -> dict:
    """
    Send a raw collected item through the LLM.
    Returns: faculty_ids (real UUIDs), category, relevance, summary, linkedin draft.
    Faculty_list: list of dicts with keys id, name, area.
    """
    # Use numeric indices in the prompt — LLMs handle small integers more reliably
    # than UUIDs. Map back to real UUIDs after parsing.
    index_to_uuid = {str(i + 1): f["id"] for i, f in enumerate(faculty_list)}

    roster = "\n".join([
        f"- ID:{i + 1} | {f['name']} | {f.get('area', '')}"
        for i, f in enumerate(faculty_list)
    ])

    prompt = f"""You are an AI assistant for UB CSE Department communications.
Analyze the following collected item and return structured JSON.

FACULTY ROSTER:
{roster}

ITEM TO ANALYZE:
Title: {raw_item.get('title', '')}
Source: {raw_item.get('source_name', '')}
Content: {(raw_item.get('summary') or raw_item.get('full_text', ''))[:800]}

INSTRUCTIONS:
1. faculty_ids: List of numeric IDs from the roster above for faculty who are mentioned.
   Include indirect references (e.g. "UB researcher" if context matches).
   Return [] if none match.

2. category: Classify as exactly one of:
   publication | grant | talk | award | news | student | other

3. relevance: Integer 1-10 using this scale:
   9-10 = top conference paper or major award
   7-8  = grant award or keynote talk
   5-6  = local news mention or minor talk
   3-4  = loosely related to faculty
   1-2  = no clear faculty connection

4. summary: Exactly 2 sentences. Plain English. No jargon.

5. linkedin: If relevance >= 7, write a 3-sentence LinkedIn post.
   Start with "Congratulations" or "Excited to share".
   Return null if relevance < 7.

Respond ONLY with valid JSON. No markdown. No explanation.
{{
  "faculty_ids": [1, 3],
  "category": "publication",
  "relevance": 9,
  "summary": "Two sentences here.",
  "linkedin": "Post text or null"
}}"""

    response = llm.chat.completions.create(
        model=AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )

    raw = response.choices[0].message.content.strip()

    # Strip markdown code fences if model adds them
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        # Extract JSON object if model added surrounding text
        start = raw.find("{")
        end   = raw.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                result = json.loads(raw[start:end])
            except json.JSONDecodeError:
                result = None
        else:
            result = None

    if not result:
        return {
            "faculty_ids": [],
            "category":    "other",
            "relevance":   1,
            "summary":     raw_item.get("title", ""),
            "linkedin":    None,
        }

    # Map numeric indices back to real UUIDs
    result["faculty_ids"] = [
        index_to_uuid[str(fid)]
        for fid in result.get("faculty_ids", [])
        if str(fid) in index_to_uuid
    ]

    return result


def get_embedding(text: str) -> list:
    """Generate a 768-dim embedding using nomic-embed-text via Ollama."""
    response = llm.embeddings.create(
        model=EMBED_MODEL,
        input=text[:500],
    )
    return response.data[0].embedding
