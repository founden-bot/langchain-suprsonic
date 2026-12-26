"""Suprsonic tools for LangChain and LangGraph."""

import os
from pathlib import Path
from importlib.metadata import PackageNotFoundError, version
from typing import Any

from langchain_core.tools import StructuredTool, ToolException
from suprsonic import Suprsonic, SuprsonicResult

__all__ = [
    "CLIENT_NAME",
    "source_page_tool",
    "source_search_tool",
    "get_suprsonic_tools",
    "build_suprsonic_tool_node",
    "YoutubeAudioLoader",
    "YoutubeLoader",
    "VideoTranscriptLoader",
]

try:
    _VERSION = version("langchain-suprsonic")
except PackageNotFoundError:  # a source checkout that was never installed
    _VERSION = "0.0.0"
# How these tools name themselves on every call (the SDK adds its own name after it).
CLIENT_NAME = f"langchain-suprsonic/{_VERSION}"


def _saved_key() -> str:
    try:
        root = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
        return (root / "suprsonic" / "key").read_text(encoding="utf-8").strip()
    except (OSError, ValueError, RuntimeError):
        return ""


def _key(api_key: str | None) -> str:
    key = (api_key if api_key is not None else (os.getenv("SUPRSONIC_API_KEY") or _saved_key())).strip()
    if not key:
        raise ValueError(
            "Suprsonic API key is required. Run `uvx suprsonic login` (25 free credits, no card, saves "
            "~/.config/suprsonic/key) or set SUPRSONIC_API_KEY from "
            "https://suprsonic.ai/get-api-key?utm_source=pypi&utm_medium=langchain."
        )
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
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return {"source_url": url, **_result(client.scrape(url, mode="fast", output="markdown"))}

    return StructuredTool.from_function(load_source_page)


def source_search_tool(api_key: str | None = None) -> StructuredTool:
    """Create a tool that finds source links for a changelog or release monitor."""
    key = _key(api_key)

    def search_sources(query: str, num_results: int = 5) -> dict[str, Any]:
        """Find source links and snippets with a targeted web query, such as an official release-note search."""
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return _result(client.search(query, mode="serp", num_results=num_results))

    return StructuredTool.from_function(search_sources)


def get_suprsonic_tools(api_key: str | None = None, base_url: str = "https://suprsonic.ai") -> list[StructuredTool]:
    """Return all 15 Suprsonic StructuredTools (search, scrape, research, enrich, email, site intel, screenshot, video info/captions, video download, video watch, subtitles, transcribe, TTS, image gen)."""
    key = _key(api_key)

    def suprsonic_search(query: str, mode: str = "serp", vertical: str = "web", num_results: int = 5, country: str = "us") -> dict[str, Any]:
        """Search Google Web, News, Scholar, Shopping, or Maps via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.search(query=query, mode=mode, vertical=vertical, num_results=num_results, country=country))

    def suprsonic_scrape(url: str, mode: str = "fast", output: str = "markdown") -> dict[str, Any]:
        """Scrape any webpage to clean LLM-ready Markdown via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.scrape(url=url, mode=mode, output=output))

    def suprsonic_research(query: str, depth: str = "standard", max_sources: int = 10) -> dict[str, Any]:
        """Run multi-source cited web research via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.research(query=query, depth=depth, max_sources=max_sources))

    def suprsonic_enrich_company(domain: str) -> dict[str, Any]:
        """Enrich company metadata by domain via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.companies(domain=domain))

    def suprsonic_find_email(first_name: str, last_name: str, domain: str) -> dict[str, Any]:
        """Find a verified work email by name and domain (misses cost $0)."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.emails(first_name=first_name, last_name=last_name, domain=domain))

    def suprsonic_verify_email(email: str) -> dict[str, Any]:
        """Verify email deliverability, MX records, and disposable status."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.verify_email(email=email))

    def suprsonic_site_intel(domain: str, mode: str = "overview") -> dict[str, Any]:
        """Inspect a domain's technology stack, WHOIS, DNS, and SSL."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.site_intel(domain=domain, mode=mode))

    def suprsonic_screenshot(url: str, full_page: bool = False) -> dict[str, Any]:
        """Capture a rendered webpage screenshot via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.screenshot(url=url, full_page=full_page))

    def suprsonic_transcribe(audio_url: str, language: str = "en", speaker_labels: bool = True) -> dict[str, Any]:
        """Transcribe audio, video, or YouTube URLs with speaker labels and timestamps."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.transcribe(audio_url=audio_url, language=language, speaker_labels=speaker_labels))

    def suprsonic_tts(text: str, voice_model: str | None = None, encoding: str = "mp3") -> dict[str, Any]:
        """Convert text into natural speech audio via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.tts(text=text, voice_model=voice_model, encoding=encoding))

    def suprsonic_generate_image(prompt: str, aspect_ratio: str = "1:1") -> dict[str, Any]:
        """Generate an AI image from a text prompt via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.generate_image(prompt=prompt, aspect_ratio=aspect_ratio))

    def suprsonic_video_info(
        url: str,
        captions: str | None = None,
        caption_times: bool = False,
        max_videos: int | None = None,
    ) -> dict[str, Any]:
        """Get one video's details and YouTube/TikTok captions (1 credit, 0 when none), or list a channel, playlist, or account."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(
                client.video_info(
                    url=url,
                    captions=captions,
                    caption_times=caption_times,
                    max_videos=max_videos,
                )
            )

    def suprsonic_video_download(url: str, quality: str = "720", format: str = "mp4", wait: bool = True) -> dict[str, Any]:
        """Download a public video or extract MP3/M4A audio via Suprsonic (auto-polls async jobs when wait=True)."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.video_download(url=url, quality=quality, format=format, wait=wait))

    def suprsonic_video_watch(
        url: str,
        start_seconds: int = 0,
        end_seconds: float | None = None,
        frames: int = 24,
        language: str | None = None,
    ) -> dict[str, Any]:
        """Watch a video from its link: time-stamped frames and transcript via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(
                client.video_watch(
                    url=url,
                    start_seconds=start_seconds,
                    end_seconds=end_seconds,
                    frames=frames,
                    language=language,
                )
            )

    def suprsonic_subtitles(audio_url: str, language: str = "en", format: str = "srt") -> dict[str, Any]:
        """Generate SRT or VTT subtitles from an audio or video URL via Suprsonic."""
        with Suprsonic(key, base_url=base_url, client_name=CLIENT_NAME) as client:
            return _result(client.generate_subtitles(audio_url=audio_url, language=language, format=format))

    return [
        StructuredTool.from_function(fn)
        for fn in (
            suprsonic_search,
            suprsonic_scrape,
            suprsonic_research,
            suprsonic_enrich_company,
            suprsonic_find_email,
            suprsonic_verify_email,
            suprsonic_site_intel,
            suprsonic_screenshot,
            suprsonic_transcribe,
            suprsonic_tts,
            suprsonic_generate_image,
            suprsonic_video_info,
            suprsonic_video_download,
            suprsonic_video_watch,
            suprsonic_subtitles,
        )
    ]


def build_suprsonic_tool_node(api_key: str | None = None, base_url: str = "https://suprsonic.ai") -> Any:
    """Return a ready-to-wire langgraph.prebuilt.ToolNode holding all 15 Suprsonic tools."""
    from langgraph.prebuilt import ToolNode  # type: ignore[import-not-found]
    return ToolNode(get_suprsonic_tools(api_key=api_key, base_url=base_url))


from .loaders import VideoTranscriptLoader, YoutubeAudioLoader, YoutubeLoader  # noqa: E402
