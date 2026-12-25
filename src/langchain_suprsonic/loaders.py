"""Cloud-safe LangChain document and audio loaders for YouTube, TikTok, Instagram, Facebook and X.

Drop-in replacements for ``langchain_community.document_loaders.YoutubeLoader`` and
``langchain_community.document_loaders.YoutubeAudioLoader`` that run through Suprsonic's hosted
video API, so AWS, GCP, Azure, Render, Railway and Docker servers never hit YouTube's
"Sign in to confirm you're not a bot" or IpBlocked errors.
"""

from __future__ import annotations

import os
import re
import shutil
import urllib.request
from pathlib import Path
from typing import Any, Iterator, Sequence
from urllib.parse import parse_qs, urlparse

from langchain_core.document_loaders import BaseLoader, Blob
from langchain_core.document_loaders.blob_loaders import BlobLoader
from langchain_core.documents import Document
from suprsonic import Suprsonic

from . import CLIENT_NAME, _key

_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def _extract_youtube_id(url_or_id: str) -> str:
    raw = url_or_id.strip()
    if _VIDEO_ID_RE.match(raw):
        return raw
    parsed = urlparse(raw)
    host = (parsed.hostname or "").lower()
    if host in ("youtu.be", "www.youtu.be"):
        return parsed.path.lstrip("/").split("/")[0]
    qs = parse_qs(parsed.query)
    if "v" in qs and qs["v"]:
        return qs["v"][0]
    parts = [p for p in parsed.path.split("/") if p]
    for prefix in ("shorts", "embed", "live", "v"):
        if len(parts) >= 2 and parts[0] == prefix:
            return parts[1]
    return raw


def _youtube_url(url_or_id: str) -> str:
    raw = url_or_id.strip()
    if raw.startswith(("http://", "https://")):
        return raw
    return f"https://www.youtube.com/watch?v={_extract_youtube_id(raw)}"


def _download_file(download_url: str, target_path: Path) -> Path:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(download_url, headers={"User-Agent": CLIENT_NAME})
    with urllib.request.urlopen(req, timeout=300) as resp, target_path.open("wb") as out:
        shutil.copyfileobj(resp, out)
    return target_path


class YoutubeAudioLoader(BlobLoader):
    """Drop-in cloud-safe replacement for ``langchain_community.document_loaders.YoutubeAudioLoader``.

    Downloads audio (M4A by default, or MP3) for each URL via Suprsonic's hosted video API
    (2 credits per file, 0 on failure) with zero cookies, proxies, or FFmpeg required on your
    server, and yields LangChain ``Blob`` objects ready for ``GenericLoader`` +
    ``OpenAIWhisperParser`` or ``FasterWhisperParser``.
    """

    def __init__(
        self,
        urls: Sequence[str],
        save_dir: str | Path,
        *,
        format: str = "m4a",
        api_key: str | None = None,
        base_url: str = "https://suprsonic.ai",
        overwrite: bool = False,
        max_wait: float = 900.0,
        client: Suprsonic | None = None,
    ) -> None:
        if format not in ("m4a", "mp3"):
            raise ValueError("format must be 'm4a' or 'mp3'")
        self.urls = list(urls)
        self.save_dir = Path(save_dir)
        self.format = format
        self.api_key = api_key
        self.base_url = base_url
        self.overwrite = overwrite
        self.max_wait = max_wait
        self._client = client

    def _get_client(self) -> tuple[Suprsonic, bool]:
        if self._client is not None:
            return self._client, False
        return Suprsonic(_key(self.api_key), base_url=self.base_url, client_name=CLIENT_NAME), True

    def yield_blobs(self) -> Iterator[Blob]:
        """Download each URL's audio file and yield it as a LangChain Blob."""
        self.save_dir.mkdir(parents=True, exist_ok=True)
        client, owns_client = self._get_client()
        try:
            for url in self.urls:
                res = client.video_download(url=url, format=self.format, wait=True, max_wait=self.max_wait)
                if not res.success or not isinstance(res.data, dict) or not res.data.get("download_url"):
                    err = res.error or {}
                    msg = err.get("message") or err.get("detail") or err.get("title") or "Video audio download failed."
                    raise RuntimeError(f"YoutubeAudioLoader failed for {url}: {msg}")
                data = res.data
                filename = Path(str(data.get("filename") or f"{_extract_youtube_id(url)}.{self.format}")).name
                dest = self.save_dir / filename
                if self.overwrite or not dest.exists():
                    _download_file(str(data["download_url"]), dest)
                metadata: dict[str, Any] = {
                    "source": url,
                    "title": data.get("title"),
                    "duration_seconds": data.get("duration_seconds"),
                    "format": data.get("format") or self.format,
                    "job_id": data.get("job_id"),
                }
                yield Blob.from_path(dest, metadata={k: v for k, v in metadata.items() if v is not None})
        finally:
            if owns_client:
                client.close()


class YoutubeLoader(BaseLoader):
    """Drop-in cloud-safe replacement for ``langchain_community.document_loaders.YoutubeLoader``.

    Loads captions via Suprsonic ``POST /v1/video/info`` (1 credit, 0 when no captions exist)
    so cloud servers never hit ``youtube-transcript-api`` IP blocks. Set
    ``transcribe_if_no_captions=True`` to fall back to speech-to-text transcription when a video
    has no captions.
    """

    def __init__(
        self,
        video_id: str,
        *,
        add_video_info: bool = True,
        language: str | Sequence[str] = ("en",),
        transcribe_if_no_captions: bool = False,
        api_key: str | None = None,
        base_url: str = "https://suprsonic.ai",
        client: Suprsonic | None = None,
    ) -> None:
        self.video_id = _extract_youtube_id(video_id)
        self.url = _youtube_url(video_id)
        self.add_video_info = add_video_info
        self.language = (language,) if isinstance(language, str) else tuple(language)
        self.transcribe_if_no_captions = transcribe_if_no_captions
        self.api_key = api_key
        self.base_url = base_url
        self._client = client

    @classmethod
    def from_youtube_url(
        cls,
        youtube_url: str,
        *,
        add_video_info: bool = True,
        language: str | Sequence[str] = ("en",),
        transcribe_if_no_captions: bool = False,
        api_key: str | None = None,
        base_url: str = "https://suprsonic.ai",
        client: Suprsonic | None = None,
    ) -> "YoutubeLoader":
        """Construct a YoutubeLoader from any watch, Shorts, live, or youtu.be URL."""
        return cls(
            youtube_url,
            add_video_info=add_video_info,
            language=language,
            transcribe_if_no_captions=transcribe_if_no_captions,
            api_key=api_key,
            base_url=base_url,
            client=client,
        )

    def _get_client(self) -> tuple[Suprsonic, bool]:
        if self._client is not None:
            return self._client, False
        return Suprsonic(_key(self.api_key), base_url=self.base_url, client_name=CLIENT_NAME), True

    def lazy_load(self) -> Iterator[Document]:
        client, owns_client = self._get_client()
        try:
            languages = list(self.language) or ["original"]
            transcript = ""
            chosen_lang = ""
            data: dict[str, Any] = {}
            for lang in languages:
                res = client.video_info(url=self.url, captions=lang)
                if res.success and isinstance(res.data, dict):
                    data = res.data
                    captions = data.get("captions") or {}
                    text = str(captions.get("transcript") or "").strip()
                    if text:
                        transcript = text
                        chosen_lang = str(captions.get("language") or lang)
                        break

            if not transcript and self.transcribe_if_no_captions:
                tx_lang = languages[0] if languages[0] != "original" else "en"
                tx = client.transcribe(audio_url=self.url, language=tx_lang, speaker_labels=False)
                if tx.success and isinstance(tx.data, dict):
                    transcript = str(tx.data.get("transcript") or tx.data.get("text") or "").strip()
                    chosen_lang = str(tx.data.get("language") or tx_lang)

            if not transcript:
                return

            metadata: dict[str, Any] = {"source": self.video_id, "url": self.url}
            if chosen_lang:
                metadata["language"] = chosen_lang
            if self.add_video_info and data:
                for src_key, dst_key in (
                    ("title", "title"),
                    ("uploader", "author"),
                    ("channel", "author"),
                    ("duration_seconds", "length"),
                    ("duration", "length"),
                    ("view_count", "view_count"),
                    ("upload_date", "publish_date"),
                    ("thumbnail_url", "thumbnail_url"),
                ):
                    if data.get(src_key) is not None and dst_key not in metadata:
                        metadata[dst_key] = data[src_key]

            yield Document(page_content=transcript, metadata=metadata)
        finally:
            if owns_client:
                client.close()


class VideoTranscriptLoader(BaseLoader):
    """Load transcripts from YouTube, TikTok, Instagram Reels, Facebook Live, or X URLs.

    Tries 1-credit platform captions first; falls back to audio transcription when
    ``transcribe_if_no_captions=True`` (default).
    """

    def __init__(
        self,
        urls: Sequence[str],
        *,
        language: str = "original",
        transcribe_if_no_captions: bool = True,
        api_key: str | None = None,
        base_url: str = "https://suprsonic.ai",
        client: Suprsonic | None = None,
    ) -> None:
        self.urls = list(urls)
        self.language = language
        self.transcribe_if_no_captions = transcribe_if_no_captions
        self.api_key = api_key
        self.base_url = base_url
        self._client = client

    def lazy_load(self) -> Iterator[Document]:
        if self._client is not None:
            client, owns_client = self._client, False
        else:
            client, owns_client = Suprsonic(_key(self.api_key), base_url=self.base_url, client_name=CLIENT_NAME), True
        try:
            for url in self.urls:
                loader = YoutubeLoader(
                    url,
                    add_video_info=True,
                    language=(self.language,),
                    transcribe_if_no_captions=self.transcribe_if_no_captions,
                    client=client,
                )
                yield from loader.lazy_load()
        finally:
            if owns_client:
                client.close()
