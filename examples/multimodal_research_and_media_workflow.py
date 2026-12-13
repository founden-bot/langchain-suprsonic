"""Multi-modal research, audio/YouTube transcription, voice, and image workflow for LangChain.

One SUPRSONIC_API_KEY powers web search, page scraping, audio/YouTube transcription,
text-to-speech, and image generation as LangChain StructuredTools.

Run:
    export SUPRSONIC_API_KEY="omk_..."
    python examples/multimodal_research_and_media_workflow.py "AI workflow automation" "https://dpgr.am/spacewalk.wav"
"""

from __future__ import annotations

import os
import sys
from typing import Any

from langchain_core.tools import StructuredTool, ToolException
from langchain_suprsonic import CLIENT_NAME, source_page_tool, source_search_tool
from suprsonic import Suprsonic, SuprsonicResult


def _api_key(api_key: str | None = None) -> str:
    key = (api_key if api_key is not None else os.getenv("SUPRSONIC_API_KEY", "")).strip()
    if not key:
        raise ValueError("Set SUPRSONIC_API_KEY to a key from https://suprsonic.ai/get-api-key")
    return key


def _unwrap(result: SuprsonicResult) -> dict[str, Any]:
    if not result.success or result.data is None:
        err = result.error or {}
        raise ToolException(str(err.get("detail") or err.get("title") or "Suprsonic request failed"))
    return {"data": result.data, "request_id": result.request_id, "credits_used": result.credits_used}


def transcribe_media_tool(api_key: str | None = None) -> StructuredTool:
    """Transcribe any public audio file or YouTube link with speaker labels."""
    key = _api_key(api_key)

    def transcribe_media(audio_url: str, language: str = "en", speaker_labels: bool = True) -> dict[str, Any]:
        """Transcribe a public audio file (MP3, WAV, M4A) or YouTube link via Suprsonic."""
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return _unwrap(client.transcribe(audio_url=audio_url, language=language, speaker_labels=speaker_labels))

    return StructuredTool.from_function(transcribe_media)


def generate_cover_image_tool(api_key: str | None = None) -> StructuredTool:
    """Generate an editorial or product image from a text prompt."""
    key = _api_key(api_key)

    def generate_cover_image(prompt: str, aspect_ratio: str = "16:9", image_size: str = "1024px") -> dict[str, Any]:
        """Generate an image from a prompt through Suprsonic."""
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return _unwrap(client.generate_image(prompt=prompt, aspect_ratio=aspect_ratio, image_size=image_size))

    return StructuredTool.from_function(generate_cover_image)


def text_to_speech_tool(api_key: str | None = None) -> StructuredTool:
    """Synthesize lifelike MP3 voice narration from text."""
    key = _api_key(api_key)

    def speak_text(text: str, encoding: str = "mp3") -> dict[str, Any]:
        """Convert plain text into spoken audio via Suprsonic."""
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return _unwrap(client.tts(text=text, provider="auto", encoding=encoding))

    return StructuredTool.from_function(speak_text)


def get_multimodal_tools(api_key: str | None = None) -> list[StructuredTool]:
    """Drop-in LangChain/LangGraph toolset: web search, scrape, transcribe, voice, and image generation."""
    return [
        source_search_tool(api_key),
        source_page_tool(api_key),
        transcribe_media_tool(api_key),
        text_to_speech_tool(api_key),
        generate_cover_image_tool(api_key),
    ]


def main() -> None:
    topic = sys.argv[1] if len(sys.argv) > 1 else "AI agent frameworks 2026"
    audio_url = sys.argv[2] if len(sys.argv) > 2 else "https://dpgr.am/spacewalk.wav"

    search = source_search_tool()
    scrape = source_page_tool()
    transcribe = transcribe_media_tool()

    search_res = search.invoke({"query": topic, "num_results": 3})
    organic = (search_res.get("data") or {}).get("organic_results") or []
    print(f"[search] request_id={search_res['request_id']} results={len(organic)} credits={search_res['credits_used']}")

    if organic and organic[0].get("url"):
        page_res = scrape.invoke({"url": organic[0]["url"]})
        content = str((page_res.get("data") or {}).get("content") or "")
        print(f"[scrape] url={organic[0]['url']} chars={len(content)} credits={page_res['credits_used']}")

    tx_res = transcribe.invoke({"audio_url": audio_url, "speaker_labels": True})
    transcript = str((tx_res.get("data") or {}).get("transcript") or "")
    print(f"[transcribe] request_id={tx_res['request_id']} chars={len(transcript)} credits={tx_res['credits_used']}")
    print("\nTranscript excerpt:\n", transcript[:300])


if __name__ == "__main__":
    main()
