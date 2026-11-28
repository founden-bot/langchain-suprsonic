"""Run either example directly against Suprsonic with your own API key."""

import argparse
import json

from langchain_core.tools import ToolException

from langchain_suprsonic import source_page_tool, source_search_tool


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    examples = parser.add_subparsers(dest="example", required=True)
    examples.add_parser("source-page", help="Load a public page as Markdown").add_argument("url")
    search = examples.add_parser("search-sources", help="Find official source links")
    search.add_argument("query")
    search.add_argument("--num-results", type=int, default=5)
    args = parser.parse_args()
    try:
        if args.example == "source-page":
            result = source_page_tool().invoke({"url": args.url})
        else:
            result = source_search_tool().invoke({"query": args.query, "num_results": args.num_results})
    except (ValueError, ToolException) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
