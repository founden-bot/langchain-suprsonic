"""Unit tests for cloud-safe LangChain YouTube and video loaders."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

from langchain_suprsonic import VideoTranscriptLoader, YoutubeAudioLoader, YoutubeLoader


@dataclass
class _FakeResult:
    success: bool
    data: dict[str, Any] | None = None
    error: dict[str, Any] | None = None
    request_id: str = "req_1"
    credits_used: int = 1


class _FakeClient:
    def __init__(self, *, info_responses=None, download_response=None, transcribe_response=None):
        self.info_responses = list(info_responses or [])
        self.download_response = download_response
        self.transcribe_response = transcribe_response
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def video_info(self, **kwargs):
        self.calls.append(("video_info", kwargs))
        return self.info_responses.pop(0)

    def video_download(self, **kwargs):
        self.calls.append(("video_download", kwargs))
        return self.download_response

    def transcribe(self, **kwargs):
        self.calls.append(("transcribe", kwargs))
        return self.transcribe_response

    def close(self):
        pass


def test_youtube_loader_loads_captions_and_metadata():
    client = _FakeClient(
        info_responses=[
            _FakeResult(
                success=True,
                data={
                    "title": "Inside the Mind of a Master Procrastinator",
                    "uploader": "TED",
                    "duration_seconds": 844,
                    "captions": {"language": "en", "transcript": "So in college I was a government major."},
                },
            )
        ]
    )
    docs = YoutubeLoader.from_youtube_url(
        "https://www.youtube.com/watch?v=arj7oStGLkU",
        language=("en",),
        client=client,
    ).load()
    assert len(docs) == 1
    assert "government major" in docs[0].page_content
    assert docs[0].metadata["source"] == "arj7oStGLkU"
    assert docs[0].metadata["title"] == "Inside the Mind of a Master Procrastinator"
    assert docs[0].metadata["author"] == "TED"
    assert docs[0].metadata["length"] == 844
    assert docs[0].metadata["language"] == "en"


def test_youtube_loader_falls_back_to_transcribe_when_no_captions():
    client = _FakeClient(
        info_responses=[_FakeResult(success=True, data={"title": "No Captions Talk", "captions": None})],
        transcribe_response=_FakeResult(success=True, data={"transcript": "Spoken audio text.", "language": "en"}),
    )
    docs = YoutubeLoader.from_youtube_url(
        "https://youtu.be/jNQXAC9IVRw",
        language=("en",),
        transcribe_if_no_captions=True,
        client=client,
    ).load()
    assert len(docs) == 1
    assert docs[0].page_content == "Spoken audio text."
    assert docs[0].metadata["source"] == "jNQXAC9IVRw"
    assert [c[0] for c in client.calls] == ["video_info", "transcribe"]


def test_youtube_audio_loader_yields_blob_and_reuses_existing_file(tmp_path: Path):
    client = _FakeClient(
        download_response=_FakeResult(
            success=True,
            data={
                "status": "done",
                "download_url": "https://cdn.test/audio.m4a",
                "filename": "talk.m4a",
                "title": "Test Talk",
                "duration_seconds": 60,
                "format": "m4a",
                "job_id": "vdl_123",
            },
        )
    )
    download_calls = []

    def fake_download(url: str, dest: Path) -> Path:
        download_calls.append((url, dest))
        dest.write_bytes(b"fake-m4a-bytes")
        return dest

    with patch("langchain_suprsonic.loaders._download_file", side_effect=fake_download):
        loader = YoutubeAudioLoader(
            ["https://www.youtube.com/watch?v=jNQXAC9IVRw"],
            save_dir=tmp_path,
            format="m4a",
            client=client,
        )
        blobs = list(loader.yield_blobs())
        assert len(blobs) == 1
        assert Path(blobs[0].path) == tmp_path / "talk.m4a"
        assert blobs[0].metadata["title"] == "Test Talk"
        assert blobs[0].metadata["format"] == "m4a"
        assert len(download_calls) == 1

        # Second pass with overwrite=False reuses the saved file without re-downloading bytes.
        blobs_again = list(loader.yield_blobs())
        assert len(blobs_again) == 1
        assert len(download_calls) == 1


def test_youtube_audio_loader_raises_clear_error_on_failure(tmp_path: Path):
    client = _FakeClient(download_response=_FakeResult(success=False, error={"message": "Video is private"}))
    loader = YoutubeAudioLoader(["https://www.youtube.com/watch?v=jNQXAC9IVRw"], save_dir=tmp_path, client=client)
    with pytest.raises(RuntimeError, match="Video is private"):
        list(loader.yield_blobs())


def test_video_transcript_loader_handles_multiple_urls():
    client = _FakeClient(
        info_responses=[
            _FakeResult(success=True, data={"title": "YT", "captions": {"language": "en", "transcript": "Hello YT"}}),
            _FakeResult(success=True, data={"title": "TT", "captions": {"language": "en", "transcript": "Hello TT"}}),
        ]
    )
    docs = VideoTranscriptLoader(
        ["https://www.youtube.com/watch?v=jNQXAC9IVRw", "https://www.tiktok.com/@nasa/video/123"],
        client=client,
    ).load()
    assert [d.page_content for d in docs] == ["Hello YT", "Hello TT"]
