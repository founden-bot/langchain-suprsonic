"""Cloud-safe YouTube audio and transcript loading for LangChain RAG and Whisper pipelines.

Replaces langchain_community's YoutubeAudioLoader and YoutubeLoader when cloud servers hit
YouTube's "Sign in to confirm you're not a bot" or IP blocks.

    export SUPRSONIC_API_KEY=omk_...
    python examples/youtube_audio_loader.py "https://www.youtube.com/watch?v=arj7oStGLkU"
"""

import sys
from pathlib import Path

from langchain_suprsonic import YoutubeAudioLoader, YoutubeLoader


def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.youtube.com/watch?v=arj7oStGLkU"

    # 1. Fast path: load existing captions as LangChain Documents (1 credit, 0 when none).
    docs = YoutubeLoader.from_youtube_url(url, language=("en", "original")).load()
    if docs:
        doc = docs[0]
        print(f"Loaded transcript ({len(doc.page_content)} chars): {doc.metadata.get('title')}")
        print(doc.page_content[:240], "...\n")

    # 2. Audio path: download M4A audio for Whisper / FasterWhisperParser (2 credits, no bot check).
    audio_loader = YoutubeAudioLoader([url], save_dir=Path("audio_downloads"), format="m4a")
    for blob in audio_loader.yield_blobs():
        print(f"Downloaded audio blob: {blob.path} ({blob.metadata.get('duration_seconds')} s)")


if __name__ == "__main__":
    main()
