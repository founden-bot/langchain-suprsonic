"""Search official release notes and scrape the top result with langchain-suprsonic.

Run:
    export SUPRSONIC_API_KEY="omk_..."
    python examples/release_notes_monitor.py "site:docs.python.org Python release notes"
"""

from __future__ import annotations

import sys

from langchain_suprsonic import source_page_tool, source_search_tool


def main() -> None:
    query = sys.argv[1] if len(sys.argv) > 1 else "site:docs.python.org Python release notes"
    search = source_search_tool()
    loader = source_page_tool()

    found = search.invoke({"query": query, "num_results": 5})
    organic = (found.get("data") or {}).get("organic_results") or []
    print(f"Search request_id={found.get('request_id')} results={len(organic)}")
    for idx, item in enumerate(organic[:5], start=1):
        print(f"  {idx}. {item.get('title')} -> {item.get('url')}")

    if organic and organic[0].get("url"):
        top_url = organic[0]["url"]
        page = loader.invoke({"url": top_url})
        content = str((page.get("data") or {}).get("content") or "")
        print(f"\nLoaded top result ({top_url}), {len(content)} chars, credits={page.get('credits_used')}")


if __name__ == "__main__":
    main()
