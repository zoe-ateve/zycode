"""Ateve search, only for explicit provider selection."""

from __future__ import annotations

import httpx

from pi_web_access.providers.brave import SearchResult


class AteveProvider:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://api.ateve.ai/v1/search",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "User-Agent": "ateve-zycode/0.1.0",
                },
                json={"query": query, "max_results": max_results},
            )
            response.raise_for_status()
            payload = response.json()

        hits = payload.get("results") if isinstance(payload, dict) else None
        if not isinstance(hits, list):
            raise ValueError("Invalid Ateve search response")
        return [
            SearchResult(
                title=str(hit.get("title") or hit["url"]),
                url=hit["url"],
                snippet=str(hit.get("snippet") or ""),
            )
            for hit in hits[:max_results]
            if isinstance(hit, dict)
            and isinstance(hit.get("url"), str)
            and hit["url"].startswith(("http://", "https://"))
        ]
