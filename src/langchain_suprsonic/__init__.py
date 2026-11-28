"""Suprsonic tools for LangChain and LangGraph."""

import os
from typing import Any

from langchain_core.tools import StructuredTool, ToolException
from suprsonic import Suprsonic, SuprsonicResult

__all__ = ["source_page_tool", "source_search_tool"]


def _key(api_key: str | None) -> str:
    key = (api_key if api_key is not None else os.getenv("SUPRSONIC_API_KEY", "")).strip()
    if not key:
        raise ValueError("Set SUPRSONIC_API_KEY to a key from your Suprsonic API dashboard.")
    return key


def _result(result: SuprsonicResult) -> dict[str, Any]:
    if not result.success or result.data is None:
        error = result.error or {}
        detail = error.get("detail") or error.get("title") or "Suprsonic returned no data."
        action = error.get("alternative_action")
        raise ToolException(f"{detail} {action}" if action else str(detail))
    return {"data": result.data, "request_id": result.request_id, "credits_used": result.credits_used}


def source_page_tool(api_key: str | None = None) -> StructuredTool:
    """Create a tool that loads a known public source page as Markdown."""
    key = _key(api_key)

    def load_source_page(url: str) -> dict[str, Any]:
        """Read a public static source page as Markdown for a research or documentation agent."""
        with Suprsonic(key) as client:
            return {"source_url": url, **_result(client.scrape(url, mode="fast", output="markdown"))}

    return StructuredTool.from_function(load_source_page)


def source_search_tool(api_key: str | None = None) -> StructuredTool:
    """Create a tool that finds source links for a changelog or release monitor."""
    key = _key(api_key)

    def search_sources(query: str, num_results: int = 5) -> dict[str, Any]:
        """Find source links and snippets with a targeted web query, such as an official release-note search."""
        with Suprsonic(key) as client:
            return _result(client.search(query, mode="serp", num_results=num_results))

    return StructuredTool.from_function(search_sources)
