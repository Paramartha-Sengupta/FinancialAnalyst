import json
import anthropic
from scrapers.base import ScrapedItem

client = anthropic.Anthropic()


async def normalize_grocery_list(raw_input: str) -> list[str]:
    """Convert free-text grocery list into clean search queries."""
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        messages=[{
            "role": "user",
            "content": (
                f"Convert this grocery list into clean search queries for Indian grocery apps.\n"
                f"Return a JSON array of strings. Each string should be a concise search query.\n"
                f"Preserve quantities if mentioned. Keep brand names if specified.\n\n"
                f"Input: {raw_input}\n\n"
                f"Return only valid JSON array, no explanation."
            )
        }]
    )
    text = message.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


def pick_best_match(query: str, candidates: list[ScrapedItem]) -> ScrapedItem | None:
    """Pick the most relevant scraped item for a search query using fuzzy + LLM."""
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]

    # Fast path: use fuzzy matching for obvious matches
    from thefuzz import process
    names = [c.name for c in candidates]
    best_name, score = process.extractOne(query, names)
    if score >= 85:
        return next(c for c in candidates if c.name == best_name)

    # Slow path: ask Claude to pick the best match
    candidate_list = "\n".join(
        f"{i+1}. {c.name} ({c.unit}) — ₹{c.price}" for i, c in enumerate(candidates)
    )
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=64,
        messages=[{
            "role": "user",
            "content": (
                f"User searched for: '{query}'\n"
                f"Which product best matches? Reply with just the number.\n\n"
                f"{candidate_list}"
            )
        }]
    )
    try:
        idx = int(message.content[0].text.strip()) - 1
        return candidates[idx]
    except (ValueError, IndexError):
        return candidates[0]


def build_price_matrix(
    queries: list[str],
    all_results: dict[str, list],
) -> dict[str, dict[str, ScrapedItem | None]]:
    """
    Returns: { query: { platform: best_matching_ScrapedItem | None } }
    """
    platforms = list(all_results.keys())
    matrix: dict[str, dict[str, ScrapedItem | None]] = {}

    for query in queries:
        matrix[query] = {}
        for platform in platforms:
            platform_results = all_results[platform]
            candidates = [
                item
                for result in platform_results
                if result.query == query
                for item in result.items
            ]
            matrix[query][platform] = pick_best_match(query, candidates)

    return matrix
