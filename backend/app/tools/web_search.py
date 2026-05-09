"""Web search tool via Tavily (AI-native search).

Agents call this to get fresh context. When ``TAVILY_API_KEY`` is not configured
or the SDK is unavailable, we return an empty result — callers must handle
that gracefully (usually by falling back to assumptions).
"""

from __future__ import annotations

from dataclasses import dataclass

from app.config import get_settings
from app.logging_setup import get_logger

log = get_logger(__name__)


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    score: float = 0.0


async def web_search(query: str, max_results: int = 5) -> list[SearchResult]:
    """Search the web for ``query``.

    Returns an empty list when disabled or misconfigured so agent flows
    don't hard-fail on missing optional tooling.
    """
    settings = get_settings()
    if not settings.enable_web_search or not settings.tavily_api_key:
        log.info("tool.web_search.disabled", query=query[:80])
        return []

    try:
        from tavily import AsyncTavilyClient  # type: ignore[import-not-found]
    except ImportError:
        log.warning("tool.web_search.sdk_missing")
        return []

    client = AsyncTavilyClient(api_key=settings.tavily_api_key)
    try:
        data = await client.search(
            query=query,
            max_results=max_results,
            search_depth="advanced",
            include_answer=False,
        )
    except Exception as exc:  # noqa: BLE001 — external API, log and degrade
        log.warning("tool.web_search.failed", query=query[:80], error=str(exc)[:200])
        return []

    raw_results = data.get("results", []) if isinstance(data, dict) else []
    results = [
        SearchResult(
            title=r.get("title", ""),
            url=r.get("url", ""),
            snippet=r.get("content", ""),
            score=float(r.get("score", 0.0)),
        )
        for r in raw_results
    ]
    log.info("tool.web_search.ok", query=query[:80], count=len(results))
    return results


def format_results_for_prompt(results: list[SearchResult]) -> str:
    """Render search results as a compact context block for the LLM."""
    if not results:
        return "(Tidak ada hasil pencarian — pakai analogi/asumsi dan deklarasikan secara eksplisit.)"
    return "\n\n".join(
        f"[{i + 1}] {r.title}\nURL: {r.url}\n{r.snippet[:500]}"
        for i, r in enumerate(results)
    )
