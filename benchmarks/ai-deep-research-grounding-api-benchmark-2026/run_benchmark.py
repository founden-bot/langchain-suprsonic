"""Reproducible 2026-2027 Suprsonic benchmark runner for ai-deep-research-grounding-api-benchmark-2026.

Run:
    pip install suprsonic
    export SUPRSONIC_API_KEY="omk_..."
    python run_benchmark.py
"""
import os, time
from suprsonic import Suprsonic

def main() -> None:
    key = os.getenv("SUPRSONIC_API_KEY", "").strip()
    if not key:
        raise SystemExit("Set SUPRSONIC_API_KEY from https://suprsonic.ai/get-api-key")
    t0 = time.perf_counter()
    with Suprsonic(key) as client:
        res = client.search("compare unified agent APIs 2026", mode="ai", num_results=5)
    elapsed_ms = round((time.perf_counter() - t0) * 1000)
    print(f"benchmark='ai-deep-research-grounding-api-benchmark-2026' success={res.success} elapsed_ms={elapsed_ms} credits={res.credits_used} request_id={res.request_id}")

if __name__ == "__main__":
    main()
