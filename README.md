# Suprsonic tools for LangChain

One Suprsonic API key and one non-expiring credit balance pay for web scraping and Google search (Web, News, Maps, Shopping, Scholar), audio and YouTube transcription, voice (text to speech), image generation, tech stack lookups, and B2B company/email enrichment. Load source pages, run multi-modal media workflows, or qualify B2B leads from one key without juggling separate vendor subscriptions.

## Load a source page for a documentation assistant

1. [Get your Suprsonic API key](https://suprsonic.ai/app/api?utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader). Sign in and copy a key from the dashboard. If you open a new account, confirm your email to use its welcome credits.
2. Install the package and set `SUPRSONIC_API_KEY` in your shell or secret manager.
3. Run the example with a public page your assistant needs to read, such as the Python release schedule.

```bash
python -m pip install langchain-suprsonic
python -m langchain_suprsonic source-page https://www.python.org/downloads/
```

The response contains the title and Markdown under `data`, plus `source_url`, `request_id`, and `credits_used`. Use `source_url` with the text when you cite it. The example uses Fast mode for static HTML.

```python
from langchain_suprsonic import source_page_tool

load_source_page = source_page_tool()
result = load_source_page.invoke({"url": "https://www.python.org/downloads/"})
print(result["data"]["title"], result["request_id"], result["credits_used"])
```

For recurring production requests, add credits to the same account once, with no subscription, and they never expire: [$9 for 500 credits](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader) or [$25 for 2,000](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader) (each link opens checkout after you sign in), or [choose a monthly plan](https://suprsonic.ai/plans?utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader). Then rerun the command with the same key. Check the request and its credit charge in your API dashboard.

## Find official release notes for an update monitor

[Get your Suprsonic API key](https://suprsonic.ai/app/api?utm_source=langchain&utm_medium=example&utm_campaign=release-note-search), install the same package, and search a publisher's official domain.

```bash
python -m langchain_suprsonic search-sources 'site:docs.python.org Python release notes' --num-results 5
```

The results in `data.organic_results` include titles, links, and snippets. The search uses SERP mode, so your monitor can use the underlying sources directly.

```python
from langchain_suprsonic import source_search_tool

search_sources = source_search_tool()
result = search_sources.invoke({"query": "site:docs.python.org Python release notes"})
for source in result["data"].get("organic_results", []):
    print(source["title"], source["url"])
```

When you are ready to run this on a schedule, add credits once ([$9 for 500](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=langchain&utm_medium=example&utm_campaign=release-note-search), [$25 for 2,000](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=langchain&utm_medium=example&utm_campaign=release-note-search), or a [$25 balance priced per 1,000 searches](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=langchain&utm_medium=example&utm_campaign=release-note-search)) or [choose a monthly plan](https://suprsonic.ai/plans?utm_source=langchain&utm_medium=example&utm_campaign=release-note-search). Keep the same key in your deployment's secret manager.

Both factories return a LangChain `StructuredTool` you can add to an existing agent's `tools` list. Each invocation makes one API request. Runnable workflow templates live in [`examples/`](https://github.com/founden-bot/langchain-suprsonic/tree/main/examples):

- [`source_page_loader.py`](https://github.com/founden-bot/langchain-suprsonic/blob/main/examples/source_page_loader.py): scrape any public page as clean Markdown.
- [`release_notes_monitor.py`](https://github.com/founden-bot/langchain-suprsonic/blob/main/examples/release_notes_monitor.py): search official release notes and load the top result.
- [`multimodal_research_and_media_workflow.py`](https://github.com/founden-bot/langchain-suprsonic/blob/main/examples/multimodal_research_and_media_workflow.py): full LangChain `StructuredTool` workflow combining web search, page scraping, audio/YouTube transcription, voice (TTS), and image generation on one API key.
- [`b2b_lead_and_tech_audit_workflow.py`](https://github.com/founden-bot/langchain-suprsonic/blob/main/examples/b2b_lead_and_tech_audit_workflow.py): full LangChain `StructuredTool` pipeline for Google Maps local leads, company enrichment, website tech-stack audit, and email verification on one API key.

See the [Suprsonic API reference](https://suprsonic.ai/docs/api) for current modes, credit costs, and error details.

## 2026-2027 Open-Web API Benchmarks (Datasets & PDF Reports)

Live-measured 2026-2027 latency, pricing, and stack-consolidation benchmark packages (JSON datasets, CSV tables, reproducible Python scripts, and house-styled PDF reports):

- [**2026-2027 Web Scraping to Markdown API Benchmark (Suprsonic vs Fragmented Scrapers)**](https://github.com/founden-bot/langchain-suprsonic/tree/main/benchmarks/web-scraping-markdown-api-benchmark-2026) ([PDF Report](https://github.com/founden-bot/langchain-suprsonic/blob/main/benchmarks/web-scraping-markdown-api-benchmark-2026/web-scraping-markdown-api-benchmark-2026.pdf) | [JSON Dataset](https://github.com/founden-bot/langchain-suprsonic/blob/main/benchmarks/web-scraping-markdown-api-benchmark-2026/benchmark-data.json))
- [**2026-2027 AI Search & Deep Research Grounding API Benchmark**](https://github.com/founden-bot/langchain-suprsonic/tree/main/benchmarks/ai-deep-research-grounding-api-benchmark-2026) ([PDF Report](https://github.com/founden-bot/langchain-suprsonic/blob/main/benchmarks/ai-deep-research-grounding-api-benchmark-2026/ai-deep-research-grounding-api-benchmark-2026.pdf) | [JSON Dataset](https://github.com/founden-bot/langchain-suprsonic/blob/main/benchmarks/ai-deep-research-grounding-api-benchmark-2026/benchmark-data.json))
- [**2026-2027 Multimodal AI Agent API Stack Consolidation TCO Report (1 Key vs 6 Vendors)**](https://github.com/founden-bot/langchain-suprsonic/tree/main/benchmarks/multimodal-ai-agent-stack-consolidation-2026) ([PDF Report](https://github.com/founden-bot/langchain-suprsonic/blob/main/benchmarks/multimodal-ai-agent-stack-consolidation-2026/multimodal-ai-agent-stack-consolidation-2026.pdf) | [JSON Dataset](https://github.com/founden-bot/langchain-suprsonic/blob/main/benchmarks/multimodal-ai-agent-stack-consolidation-2026/benchmark-data.json))
- [**2026-2027 Agent Builder Integration Benchmark: n8n, Dify, LangChain & Hosted MCP**](https://github.com/founden-bot/langchain-suprsonic/tree/main/benchmarks/n8n-dify-langchain-mcp-agent-tool-benchmark-2026) ([PDF Report](https://github.com/founden-bot/langchain-suprsonic/blob/main/benchmarks/n8n-dify-langchain-mcp-agent-tool-benchmark-2026/n8n-dify-langchain-mcp-agent-tool-benchmark-2026.pdf) | [JSON Dataset](https://github.com/founden-bot/langchain-suprsonic/blob/main/benchmarks/n8n-dify-langchain-mcp-agent-tool-benchmark-2026/benchmark-data.json))
