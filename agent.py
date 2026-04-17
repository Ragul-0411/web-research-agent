"""
Web Research & Report Generator Agent
Uses:
- Google GenAI SDK for Gemini
- DuckDuckGo HTML search scraping
"""

import os
import re
from datetime import datetime
from urllib.parse import quote
from urllib.request import Request, urlopen

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from google import genai
except ImportError:
    raise ImportError(
        "google-genai is not installed.\n"
        "Run: pip install google-genai python-dotenv"
    )


# ── CONFIG ─────────────────────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found.\n"
        "Set it in your environment or .env file."
    )

# Current official examples use Gemini 3 family models.
MODEL_NAME = "gemini-3-flash-preview"

client = genai.Client(api_key=GEMINI_API_KEY)


# ── TOOL 1: DuckDuckGo Search ─────────────────────────────────────────────────
def web_search(query: str, max_results: int = 5) -> list[dict]:
    encoded = quote(query)
    url = f"https://html.duckduckgo.com/html/?q={encoded}"

    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})

    try:
        with urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        links = re.findall(
            r'<a rel="nofollow" class="result__a" href="(.*?)".*?>(.*?)</a>',
            html,
            re.DOTALL,
        )

        snippets = re.findall(
            r'<a class="result__snippet".*?>(.*?)</a>',
            html,
            re.DOTALL,
        )

        results = []
        for i, (link, title) in enumerate(links[:max_results]):
            clean_title = re.sub(r"<.*?>", "", title).strip()
            snippet = (
                re.sub(r"<.*?>", "", snippets[i]).strip()
                if i < len(snippets)
                else ""
            )

            results.append(
                {
                    "title": clean_title,
                    "url": link,
                    "snippet": snippet,
                }
            )

        return results

    except Exception as e:
        return [{"title": "Search error", "url": "", "snippet": str(e)}]


# ── TOOL 2: Fetch page content ────────────────────────────────────────────────
def fetch_page(url: str, max_chars: int = 2000) -> str:
    if not url:
        return ""

    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(req, timeout=8) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        text = re.sub(r"<script.*?</script>", " ", html, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r"<style.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).strip()

        return text[:max_chars]

    except Exception:
        return ""


# ── TOOL 3: Gemini via official SDK ───────────────────────────────────────────
def ask_gemini(prompt: str) -> str:
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

        text = getattr(response, "text", None)
        if text:
            return text.strip()

        return f"[Gemini error: Empty response object: {response}]"

    except Exception as e:
        return f"[Gemini error: {e}]"


# ── AGENT LOOP ────────────────────────────────────────────────────────────────
def research_agent(topic: str) -> str:
    print(f"\n🔎 Researching: '{topic}'\n")

    print("📝 Step 1/3 — Planning search queries...")

    plan_prompt = f"""
Generate 4 search queries for this topic:
{topic}

Return exactly one query per line.
Cover:
1. overview
2. latest news
3. advantages and disadvantages
4. future trends
"""

    queries_raw = ask_gemini(plan_prompt)

    if "Gemini error" in queries_raw:
        print("⚠️ Gemini failed → using fallback queries")
        queries = [
            topic,
            f"{topic} latest news",
            f"{topic} advantages and disadvantages",
            f"{topic} future trends",
        ]
    else:
        queries = [q.strip("-• \t") for q in queries_raw.splitlines() if q.strip()][:4]

    print(f"   Queries: {queries}\n")

    print("🌐 Step 2/3 — Searching & fetching...")

    all_context = []

    for q in queries:
        print(f"   Searching: {q}")
        results = web_search(q, max_results=3)

        for r in results:
            snippet = r["snippet"]

            if r["url"] and len(snippet) < 300:
                extra = fetch_page(r["url"], max_chars=800)
                if extra:
                    snippet += " " + extra[:500]

            all_context.append(
                f"[{r['title']}]\n{snippet}\nSource: {r['url']}"
            )

    context_block = "\n\n---\n\n".join(all_context[:12])

    print("\n✍️ Step 3/3 — Generating report...")

    report_prompt = f"""
Write a detailed research report on: "{topic}"

Use the context below as primary information.

Format exactly like this:

# {topic} — Research Report
*Generated: {datetime.now().strftime('%B %d, %Y')}*

## Executive Summary
## Key Findings
## Detailed Analysis
## Pros & Cons
## Future Outlook
## Sources

CONTEXT:
{context_block}
"""

    report = ask_gemini(report_prompt)
    return report


# ── SAVE REPORT ────────────────────────────────────────────────────────────────
def save_report(topic: str, report: str) -> str:
    safe_name = re.sub(r"[^a-zA-Z0-9_]+", "_", topic.lower()).strip("_")[:40]
    filename = f"report_{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    filepath = os.path.join(os.path.dirname(__file__), filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report)

    return filepath


# ── MAIN ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 55)
    print("🤖 Web Research Agent")
    print("=" * 55)

    topic = input("\nEnter research topic: ").strip()

    if not topic:
        topic = "Artificial Intelligence in Healthcare 2026"

    report = research_agent(topic)
    path = save_report(topic, report)

    print("\n" + "=" * 55)
    print("✅ REPORT GENERATED!")
    print("=" * 55)

    print(report[:1000] + "\n...\n[Full report saved]")
    print(f"\n📄 Saved to: {path}")