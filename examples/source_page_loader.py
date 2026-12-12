"""Load a public documentation page as clean Markdown using langchain-suprsonic.

Run:
    export SUPRSONIC_API_KEY="omk_..."
    python examples/source_page_loader.py https://www.python.org/downloads/
"""

from __future__ import annotations

import sys

from langchain_suprsonic import source_page_tool


def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.python.org/downloads/"
    tool = source_page_tool()
    result = tool.invoke({"url": url})
    data = result.get("data") or {}
    title = data.get("title") or "(no title)"
    content = str(data.get("content") or "")
    print(f"Title: {title}")
    print(f"Source URL: {result.get('source_url') or url}")
    print(f"Request ID: {result.get('request_id')} | Credits used: {result.get('credits_used')}")
    print("\n--- Markdown excerpt ---\n")
    print(content[:600])


if __name__ == "__main__":
    main()
