from __future__ import annotations

from typing import Any, Dict, Optional

import httpx


class HttpClient:
    """Thin wrapper around :class:`httpx.AsyncClient` with sane defaults."""

    def __init__(self, timeout: float) -> None:
        self._client = httpx.AsyncClient(timeout=timeout)

    async def get(self, url: str, headers: Optional[Dict[str, str]] = None, params: Optional[Dict[str, Any]] = None) -> httpx.Response:
        response = await self._client.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response

    async def aclose(self) -> None:
        await self._client.aclose()
