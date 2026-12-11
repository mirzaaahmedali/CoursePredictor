"""
Step: load the course catalog and chunk it (one course = one record).

Works with:
  - a local JSON/CSV sample file (use this first), or
  - the Udemy Business API (swap in later).

No external deps except `requests` (only needed for the API path).
"""
import csv
import html
import json
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path


# ---------- 1. Load ----------

def load_from_json(path: str) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_from_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_from_udemy_api(subdomain: str, org_id: str, client_id: str,
                        client_secret: str, max_pages: int = 50) -> list[dict]:
    """Page through the Udemy Business courses endpoint.
    Check your account's API docs for the exact URL and field names."""
    import requests

    url = f"https://{subdomain}.udemy.com/api-2.0/organizations/{org_id}/courses/list/"
    params = {"page_size": 100}
    courses, pages = [], 0
    while url and pages < max_pages:
        r = requests.get(url, params=params, auth=(client_id, client_secret), timeout=30)
        r.raise_for_status()
        data = r.json()
        courses.extend(data.get("results", []))
        url = data.get("next")   # full URL for the next page
        params = None            # already encoded in `next`
        pages += 1
    return courses


# ---------- 2. Clean + chunk ----------

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def clean(text: str | None) -> str:
    if not text:
        return ""
    text = html.unescape(TAG_RE.sub(" ", text))
    return WS_RE.sub(" ", text).strip()


@dataclass
class CourseChunk:
    id: str
    text: str                      # what gets embedded
    metadata: dict = field(default_factory=dict)  # what you filter/display on


def to_chunk(c: dict) -> CourseChunk | None:
    title = clean(c.get("title"))
    if not title:
        return None

    headline = clean(c.get("headline"))
    desc = clean(c.get("description"))[:1500]   # cap very long descriptions
    category = clean((c.get("primary_category") or {}).get("title")
                     if isinstance(c.get("primary_category"), dict) else c.get("category"))
    subcat = clean((c.get("primary_subcategory") or {}).get("title")
                   if isinstance(c.get("primary_subcategory"), dict) else c.get("subcategory"))
    level = clean(c.get("instructional_level") or c.get("level"))

    # Put the signal-rich fields first; the embedding model weights early text well.
    parts = [
        f"Title: {title}",
        f"Summary: {headline}" if headline else "",
        f"Topic: {category} / {subcat}" if category or subcat else "",
        f"Level: {level}" if level else "",
        f"Description: {desc}" if desc else "",
    ]
    text = "\n".join(p for p in parts if p)

    return CourseChunk(
        id=str(c.get("id") or c.get("course_id") or title),
        text=text,
        metadata={
            "title": title,
            "url": c.get("url", ""),
            "category": category,
            "subcategory": subcat,
            "level": level,
            "duration": c.get("estimated_content_length") or c.get("duration"),
            "language": c.get("locale") or c.get("language"),
        },
    )


def build_chunks(courses: list[dict]) -> list[CourseChunk]:
    seen = set()
    chunks = []
    for c in courses:
        chunk = to_chunk(c)
        if chunk and chunk.id not in seen:      # de-dupe by course id
            seen.add(chunk.id)
            chunks.append(chunk)
    return chunks


if __name__ == "__main__":
    courses = load_from_json("C:\\Learn_Python\\Chuking\\sample_courses.json")   # or load_from_csv / load_from_udemy_api
    chunks = build_chunks(courses)
    print(f"{len(courses)} courses -> {len(chunks)} chunks")
    if chunks:
        print(chunks[0].text)
    Path("C:\\Learn_Python\\Chuking\\chunks.json").write_text(
        json.dumps([asdict(c) for c in chunks], indent=2), encoding="utf-8"
    )