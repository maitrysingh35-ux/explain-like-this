# web_search.py
import requests


def fetch_recent_context(topic, tavily_key, max_results=3):
    """
    Fetch a short summary of recent, real-world information about the topic
    using the free Tavily Search API. Returns a plain-text block suitable
    for injecting into an AI prompt, or None if unavailable.
    """
    if not tavily_key:
        return None

    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": tavily_key,
                "query": topic,
                "search_depth": "basic",
                "include_answer": True,
                "max_results": max_results,
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

        pieces = []

        answer = data.get("answer")
        if answer:
            pieces.append(answer.strip())

        for result in data.get("results", [])[:max_results]:
            title = result.get("title", "").strip()
            content = result.get("content", "").strip()
            if content:
                snippet = content[:300]
                if title:
                    pieces.append(f"{title}: {snippet}")
                else:
                    pieces.append(snippet)

        if not pieces:
            return None

        return "\n".join(pieces)

    except Exception:
        return None
