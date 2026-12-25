# Suprsonic tools and cloud-safe YouTube loaders for LangChain

One Suprsonic API key and one non-expiring credit balance give LangChain and LangGraph cloud-safe `YoutubeAudioLoader`, `YoutubeLoader`, and `VideoTranscriptLoader` drop-ins plus 15 agent tools (web scraping, Google search and Maps, audio and YouTube transcription, text to speech, image generation, tech stack lookups, and B2B company/email enrichment).

## Fix `YoutubeAudioLoader` and `YoutubeLoader` blocked on cloud servers (`0.2.3+`)

`langchain_community`'s `YoutubeAudioLoader` (backed by `yt-dlp`) and `YoutubeLoader` (backed by `youtube-transcript-api`) work on a laptop and fail on AWS, GCP, Azure, Render, Railway, and Docker with `"Sign in to confirm you're not a bot"` or `IpBlocked`. Swap the import to `langchain_suprsonic` to route downloads and captions through Suprsonic with zero cookies, zero residential proxies, and zero FFmpeg on your server:

```python
from langchain_community.document_loaders.generic import GenericLoader
from langchain_community.document_loaders.parsers import OpenAIWhisperParser
from langchain_suprsonic import YoutubeAudioLoader

# 2 credits per M4A/MP3 audio file ($0.036 at $9/500 credits), 0 when a video fails
loader = GenericLoader(
    YoutubeAudioLoader(["https://www.youtube.com/watch?v=arj7oStGLkU"], save_dir="audio"),
    OpenAIWhisperParser(),
)
docs = loader.load()
```

Or load existing captions directly as LangChain `Document` objects (1 credit, 0 when no captions exist; set `transcribe_if_no_captions=True` to fall back to speech-to-text):

```python
from langchain_suprsonic import YoutubeLoader, VideoTranscriptLoader

docs = YoutubeLoader.from_youtube_url(
    "https://www.youtube.com/watch?v=arj7oStGLkU",
    language=("en",),
    add_video_info=True,
).load()

# Works across YouTube, TikTok, Instagram Reels, Facebook Live, and X:
multi_docs = VideoTranscriptLoader([
    "https://www.youtube.com/watch?v=arj7oStGLkU",
    "https://www.tiktok.com/@nasa/video/7720719284049022221",
]).load()
```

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

## Full 15-Tool LangChain & LangGraph Suite (`0.2.3+`)

```python
from langchain_suprsonic import get_suprsonic_tools, build_suprsonic_tool_node

# All 15 StructuredTools: search (Web/Maps/News/Scholar), scrape, deep research,
# company enrich, email find/verify, site intel, screenshot, transcribe, TTS,
# image gen, video info & YouTube/TikTok captions (1 credit, 0 when none), video watch, video download (auto-polling), and SRT/VTT subtitles
tools = get_suprsonic_tools()
tool_node = build_suprsonic_tool_node()  # LangGraph ToolNode
```

## Keyless Pay-Per-Call (x402 & Stripe MPP)

Need zero signup or API key for autonomous agents? All 28 capabilities (including video download & clip cutting, video ad creative breakdown, timestamped video watch, subtitles, transcription, search, scrape, and enrichment) are also live at [`https://suprsonic.ai/api/pay/*`](https://suprsonic.ai/pay-per-call) ($0.01 to $0.18/call in USDC on Base via x402 v2 or Tempo via Stripe MPP). Try it directly with `npx mppx https://suprsonic.ai/api/pay/search -X POST --data '{"query":"langchain"}'`.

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

## Live Browser Tools, Agent Skills & Hugging Face Spaces

Try Suprsonic capabilities directly in your browser (25 free credits on signup, no card; failed calls cost $0; keyless x402 & Stripe MPP available from `$0.01-$0.18/call`):

- **Web Data & Enrichment:** [Email Verifier](https://suprsonic.ai/email-verifier), [Work Email Finder](https://suprsonic.ai/email-finder), [Phone Validator](https://suprsonic.ai/phone-validator), [Google Maps Scraper](https://suprsonic.ai/google-maps-scraper), [Company Enrichment](https://suprsonic.ai/company-enrichment), [Website Screenshot](https://suprsonic.ai/website-screenshot)
- **Video, Audio & Media:** [TikTok Downloader](https://suprsonic.ai/tiktok-video-downloader), [Facebook Downloader](https://suprsonic.ai/facebook-video-downloader), [Video Clipper](https://suprsonic.ai/video-clipper), [Subtitle Generator](https://suprsonic.ai/subtitle-generator), [Video to Frames](https://suprsonic.ai/video-to-frames), [Audio Transcriber](https://suprsonic.ai/audio-transcriber), [Background Remover](https://suprsonic.ai/background-remover)
- **Document AI:** [Invoice OCR Parser](https://suprsonic.ai/invoice-parser), [File Converter](https://suprsonic.ai/file-converter), [JSON Extractor](https://suprsonic.ai/json-extractor)
- **Ecosystem:** [14 Agent Skills](https://github.com/founden-bot/suprsonic-skills) | [20 Live Hugging Face Spaces](https://huggingface.co/suprsonic) | [n8n Verified Node & 9 Blueprints](https://github.com/founden-bot/n8n-suprsonic-workflows)
