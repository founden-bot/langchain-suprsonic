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

For recurring production requests, add credits to the same account once, with no subscription, and they never expire (instant Stripe checkout with automatic invoice PDF): [$9 Starter Pack (500 credits)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader), [$25 Builder Pack (2,000 credits)](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader), [$99 Pro Pack (9,000 credits, +10% bonus)](https://suprsonic.ai/get-api-key?buy_pack=pro_99&utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader), [$250 Growth Pack (23,000 credits, +15% bonus)](https://suprsonic.ai/get-api-key?buy_pack=volume_250&utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader), [$1,000 Scale Pack (96,000 credits, +20% bonus)](https://suprsonic.ai/get-api-key?buy_pack=volume_1000&utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader), or [choose a monthly plan](https://suprsonic.ai/plans?utm_source=langchain&utm_medium=example&utm_campaign=source-page-loader). Then rerun the command with the same key. Check the request and its credit charge in your API dashboard.

## Full 13-Tool LangChain & LangGraph Suite (`0.2.1+`)

```python
from langchain_suprsonic import get_suprsonic_tools, build_suprsonic_tool_node

# All 13 StructuredTools: search (Web/Maps/News/Scholar), scrape, deep research,
# company enrich, email find/verify, site intel, screenshot, transcribe, TTS,
# image gen, video download (auto-polling), and SRT/VTT subtitles
tools = get_suprsonic_tools()
tool_node = build_suprsonic_tool_node()  # LangGraph ToolNode
```

## Keyless Pay-Per-Call (x402 & Stripe MPP)

Need zero signup or API key for autonomous agents? All 26 capabilities are also live at [`https://suprsonic.ai/api/pay/*`](https://suprsonic.ai/pay-per-call) ($0.01 to $0.09/call in USDC on Base via x402 v2 or Tempo via Stripe MPP). Try it directly with `npx mppx https://suprsonic.ai/api/pay/search -X POST --data '{"query":"langchain"}'`.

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

### Official Integrations & Agent Protocols
- **Official n8n Verified Community Node** (approved for n8n Cloud and self-hosted): search **Suprsonic** (`n8n-nodes-suprsonic`) in n8n or download ready-to-import workflow JSON blueprints at [suprsonic.ai/integrations/n8n](https://suprsonic.ai/integrations/n8n).
- **Official Make.com App** (approved and live across all Make zones): search **Suprsonic** in Make's scenario builder ([setup guide](https://suprsonic.ai/integrations/make)).
- **Remote MCP Server**: `https://suprsonic.ai/v1/mcp` (OAuth 2.1 / API key; Official MCP Registry: `ai.suprsonic/mcp`).
- **Keyless x402 / MPP MCP Server**: `POST https://suprsonic.ai/api/pay/mcp` (no signup or API key; `initialize` & `tools/list` free, unpaid `tools/call` returns HTTP 402 Base USDC / Tempo USDC.e).
- **A2A v0.3 Agent Endpoint**: `https://suprsonic.ai/a2a` (`/.well-known/agent-card.json`, verified on A2A Registry & Agentry).
- **26 Keyless HTTP 402 Endpoints**: `$0.01-$0.09/call` via x402 (Base USDC) and Stripe MPP ([catalog](https://suprsonic.ai/pay-per-call) | [x402 v2 Bazaar](https://suprsonic.ai/discovery/resources)).

## Independent 2026 API Benchmarks (Live Production Telemetry)

First-hand latency, completion rate, and cost-per-1,000 comparisons of Suprsonic alongside specialist APIs (updated December 2026):

- [Best Video Download APIs in 2026: YouTube, TikTok, X](https://suprsonic.ai/articles/best-video-download-apis-2026) ([API page](https://suprsonic.ai/apis/video-download))
- [How to Download YouTube, TikTok, Instagram, and Facebook Videos with an API (2026 Guide)](https://suprsonic.ai/articles/how-to-download-youtube-tiktok-facebook-videos-api-2026)
- [How to Scrape JavaScript & Anti-Bot Websites to Markdown (2026 Guide)](https://suprsonic.ai/articles/how-to-scrape-javascript-websites-to-markdown-api-2026)
- [How to Verify Emails in Real Time & Bulk with a Pay-As-You-Go API (2026 Guide)](https://suprsonic.ai/articles/how-to-verify-emails-with-pay-as-you-go-api-2026)
- [How to Search Google SERPs, News & Maps Places with a Pay-As-You-Go API (2026 Guide)](https://suprsonic.ai/articles/how-to-search-google-serps-and-maps-with-api-2026)
- [Best Pay-As-You-Go Email Verification APIs (2026)](https://suprsonic.ai/articles/best-pay-as-you-go-email-verification-apis-2026) (99.0% completion across 24,402 calls, $6/1K prepaid, [API page](https://suprsonic.ai/apis/email-verify))
- [Top 10 Screenshot APIs for AI Agents (2026)](https://suprsonic.ai/articles/top-10-screenshot-apis-for-ai-agents-2026) (96.8% completion, p50 4.9 s stealth failover, [API page](https://suprsonic.ai/apis/screenshot))
- [How to Screenshot Anti-Bot Protected Websites with an API (2026 Guide)](https://suprsonic.ai/articles/how-to-screenshot-anti-bot-protected-websites-api-2026)
- [Best Unified APIs for AI Agents in 2026 (One Key)](https://suprsonic.ai/articles/best-unified-apis-for-ai-agents-in-2026-one-key) (26 APIs + Hosted MCP + keyless x402)
- [Best Web Search APIs for AI Agents (2026)](https://suprsonic.ai/articles/best-web-search-apis-for-ai-agents-2026) ($3/1K Google SERP, 99.7% completion, [API page](https://suprsonic.ai/apis/search))
- [Top 10 Scraping APIs for AI Agents (2026)](https://suprsonic.ai/articles/top-10-scraping-apis-for-ai-agents-2026) ($1/1K Fast, $5/1K Standard JS, [API page](https://suprsonic.ai/apis/scrape))
