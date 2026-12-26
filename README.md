# langchain-suprsonic

[Suprsonic](https://suprsonic.ai?utm_source=langchain-js&utm_medium=npm&utm_campaign=readme) tools for [LangChain.js](https://js.langchain.com) and LangGraph.js: one API key gives an agent Google web, News, Scholar, Shopping and Maps search, web scraping, multi-source research, screenshots, work email finding and verification, company enrichment, site intel, image generation and transcription.

Each tool's description and arguments come from Suprsonic's API registry, the same definitions its hosted MCP server gives a model.

## Install

```bash
npm install langchain-suprsonic @langchain/core
```

Sign in once with zero copy-paste (`npx suprsonic-ai-sdk login`, 25 free credits, no card, saves `~/.config/suprsonic/key`), or set `SUPRSONIC_API_KEY` from [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=langchain-js&utm_medium=npm&utm_campaign=readme).

## Use

```typescript
import { createAgent } from "langchain";
import { suprsonicTools } from "langchain-suprsonic";

const agent = createAgent({
  model: "openai:gpt-5.4-mini",
  tools: suprsonicTools(["search", "scrape"]),
});

const result = await agent.invoke({
  messages: [{ role: "user", content: "What changed in the latest Next.js release? Read the release notes." }],
});
```

The tools are LangChain `StructuredTool`s, so they also go to LangGraph's `ToolNode`, to `model.bindTools(tools)`, or to any agent that takes LangChain tools:

```typescript
import { ToolNode } from "@langchain/langgraph/prebuilt";
import { suprsonicTool, suprsonicTools } from "langchain-suprsonic";

const all = suprsonicTools();                                   // every capability
const node = new ToolNode(suprsonicTools(["search", "companies", "email-verify"]));
const keyed = suprsonicTool("scrape", { apiKey: process.env.MY_SUPRSONIC_KEY });
```

## Cloud-safe `YoutubeLoader` and `VideoTranscriptLoader` (`0.1.2+`)

`@langchain/community`'s `YoutubeLoader` fails on AWS, Vercel, Render, and Docker when YouTube blocks cloud server IPs. Swap the import to `langchain-suprsonic` to fetch captions (1 credit, 0 when none) with optional speech-to-text fallback:

```typescript
import { YoutubeLoader, VideoTranscriptLoader } from "langchain-suprsonic";

const docs = await YoutubeLoader.createFromUrl("https://www.youtube.com/watch?v=arj7oStGLkU", {
  language: "en",
  transcribeIfNoCaptions: true,
}).load();

// Works across YouTube, TikTok, Instagram Reels, Facebook Live, and X:
const multi = await new VideoTranscriptLoader([
  "https://www.youtube.com/watch?v=arj7oStGLkU",
  "https://www.tiktok.com/@nasa/video/7720719284049022221",
]).load();
```

## Tools

Each tool is named `suprsonic_<capability>`:

| Tool | What it gives the model |
| --- | --- |
| `suprsonic_search` | Google web, News, Scholar, Shopping, Maps places and reviews, or a written answer with citations |
| `suprsonic_scrape` | A page as Markdown or HTML (fast, JavaScript-rendered, or anti-bot) |
| `suprsonic_research` | A research report built from many web sources |
| `suprsonic_screenshot` | A rendered screenshot of a page, as a hosted image URL |
| `suprsonic_companies` | A company's firmographics from its domain |
| `suprsonic_emails` | A person's work email from their name and company domain |
| `suprsonic_email_verify` | Whether an email address takes mail |
| `suprsonic_site_intel` | A website's tech stack, WHOIS, DNS, SSL and hosting |
| `suprsonic_images` | An image from a prompt, as a hosted URL |
| `suprsonic_transcribe` | The transcript of an audio file, a video or a YouTube link |

`suprsonicTools()` also holds the rest of the registry (`SUPRSONIC_TOOL_DEFINITIONS` lists them all).

A call that fails costs nothing. When a key runs out of credits, the tool answers the model with the error and a link to add credits instead of throwing, so the agent can tell the user what happened.

## Pricing

Credits are bought once, with no subscription, and never expire. A search costs 1 credit for Google's results (`mode: "serp"`) and 2 for a written answer with citations (the default); a fast scrape costs 1.

- [$9 Starter Pack (500 credits)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=langchain-js&utm_medium=npm&utm_campaign=readme)
- [$25 Builder Pack (2,000 credits)](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=langchain-js&utm_medium=npm&utm_campaign=readme)
- [$99 Pro Pack (9,000 credits)](https://suprsonic.ai/get-api-key?buy_pack=pro_99&utm_source=langchain-js&utm_medium=npm&utm_campaign=readme) (10% bonus)
- [$250 Growth Pack (23,000 credits)](https://suprsonic.ai/get-api-key?buy_pack=volume_250&utm_source=langchain-js&utm_medium=npm&utm_campaign=readme) (15% bonus)
- [$25 prepaid balance](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=langchain-js&utm_medium=npm&utm_campaign=readme), priced per 1,000 calls (from $1/1k fast scrapes, $3/1k Google SERP)
- Keyless pay-per-call (no signup or API key): 26 endpoints at [suprsonic.ai/pay-per-call](https://suprsonic.ai/pay-per-call) ($0.01 to $0.09/call via x402 Base USDC or Stripe MPP)

## Links

- Docs: [suprsonic.ai/docs/api](https://suprsonic.ai/docs/api?utm_source=langchain-js&utm_medium=npm&utm_campaign=readme)
- Hosted MCP server: `https://suprsonic.ai/v1/mcp`
- Vercel AI SDK and Mastra: `npm install suprsonic-ai-sdk`
- Python: `pip install langchain-suprsonic`, or `pip install suprsonic` for LangGraph, CrewAI, LlamaIndex and more

MIT licensed.

## Try Live (Zero Login), Hosted MCP & Pricing

- **Zero-login browser playground:** [suprsonic.ai/playground](https://suprsonic.ai/playground?utm_source=langchain-suprsonic&utm_medium=npm)
- **Hosted Streamable HTTP MCP:** `https://suprsonic.ai/v1/mcp` (all 29 tools) or focused servers `/v1/mcp/web`, `/v1/mcp/enrich`, `/v1/mcp/voice`, `/v1/mcp/video`, plus keyless x402 `/api/pay/mcp`
- **Multi-framework starter kit:** [github.com/founden-bot/suprsonic-mcp-cookbook](https://github.com/founden-bot/suprsonic-mcp-cookbook)
- **Pricing ($0 on failed calls):** 25 free credits on signup (no card) at [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=langchain-suprsonic&utm_medium=npm), non-expiring packs from [$9 Starter Pack (500 credits)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=langchain-suprsonic&utm_medium=npm), Pro $29/mo (7-day / 300-credit free trial) at [suprsonic.ai/plans](https://suprsonic.ai/plans), or [$290 Pro Annual Pass (24,000 credits)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=langchain-suprsonic&utm_medium=npm).
