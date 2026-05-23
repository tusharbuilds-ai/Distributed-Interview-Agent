"""
test_ingestion_bottleneck.py
============================
Benchmarks the RAG ingestion pipeline by pushing jobs into the Redis
ingestion queue via the test API endpoint.

Strategy:
  - You place 5 PDFs inside the /data folder
  - The script sends them round-robin, repeating 2 times → 10 total jobs
  - Run once with 1 worker open, then again with 4 workers open
  - Compare the timing output to identify the bottleneck

Setup:
  pip install aiohttp

Run:
  python test_ingestion_bottleneck.py
"""

import asyncio
import json
import time
from statistics import mean, median, stdev

import aiohttp

# ──────────────────────────────────────────────────────────────────────────────
# CONFIGURATION — edit these before running
# ──────────────────────────────────────────────────────────────────────────────

API_URL = "http://localhost:8000/api/checking"

# List your 5 PDF file names here (without extension — .pdf is added automatically)
TEST_FILES = [
    "file1",
    "file2",
    "file3",
    "file4",
    "file5",
]

ROUNDS = 1    # how many times to repeat the full file list
                    # 5 files × 2 rounds = 10 total jobs

# Session/user IDs — in real flow these come from the running session.
# For testing we use fixed IDs (your test API already has the payload built in).
SESSION_ID = "test-session-002"
USER_ID    = "test-user-002"

# ──────────────────────────────────────────────────────────────────────────────


def build_job_list() -> list[dict]:
    """Build the ordered list of payloads: 5 files x ROUNDS times."""
    jobs = []
    for round_num in range(1, ROUNDS + 1):
        for file_name in TEST_FILES:
            full_name = f"{file_name}.pdf"
            jobs.append({
                "session_id": SESSION_ID,
                "user_id":    USER_ID,
                "file_path":  f"./data/{full_name}",   # e.g. ./data/file1.pdf
                "file_name":  full_name,               # e.g. file1.pdf
                "_meta": {                             # for logging only, not sent to API
                    "round": round_num,
                    "file":  full_name,
                }
            })
    return jobs


async def dispatch_job(
    session: aiohttp.ClientSession,
    job: dict,
    job_index: int,
) -> dict:
    """Send one job to the API. Returns a result dict with timing info."""
    payload = {k: v for k, v in job.items() if k != "_meta"}
    meta    = job["_meta"]

    t0 = time.perf_counter()
    try:
        async with session.post(
            API_URL,
            json=payload,
            timeout=aiohttp.ClientTimeout(total=120),
        ) as resp:
            elapsed_ms = (time.perf_counter() - t0) * 1000
            body = await resp.text()
            success = resp.status == 200

            status_icon = "✓" if success else "✗"
            print(
                f"  [{job_index:>2}] {status_icon}  "
                f"Round {meta['round']} | {meta['file']:<20} | "
                f"{elapsed_ms:>8.1f} ms | HTTP {resp.status}"
                + (f" → {body[:80]}" if not success else "")
            )

            return {
                "job_index":   job_index,
                "file_name":   meta["file"],
                "round":       meta["round"],
                "status_code": resp.status,
                "elapsed_ms":  elapsed_ms,
                "success":     success,
                "error":       None if success else body,
            }

    except Exception as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000
        print(
            f"  [{job_index:>2}] ✗  "
            f"Round {meta['round']} | {meta['file']:<20} | "
            f"{elapsed_ms:>8.1f} ms | ERROR: {exc}"
        )
        return {
            "job_index":   job_index,
            "file_name":   meta["file"],
            "round":       meta["round"],
            "status_code": -1,
            "elapsed_ms":  elapsed_ms,
            "success":     False,
            "error":       str(exc),
        }


async def run_test(jobs: list[dict]) -> dict:
    """
    Dispatch all jobs SEQUENTIALLY (one at a time).
    This matches the real flow — you're testing how fast the *worker* drains
    the queue, not how fast the API accepts requests in parallel.
    """
    results = []

    async with aiohttp.ClientSession() as session:
        wall_start = time.perf_counter()

        for i, job in enumerate(jobs, start=1):
            result = await dispatch_job(session, job, i)
            results.append(result)

        wall_time = time.perf_counter() - wall_start

    return {"results": results, "wall_time_s": wall_time}


def print_summary(run_data: dict):
    results   = run_data["results"]
    wall_time = run_data["wall_time_s"]

    successes = [r for r in results if r["success"]]
    failures  = [r for r in results if not r["success"]]
    latencies = [r["elapsed_ms"] for r in successes]

    print("\n" + "═" * 62)
    print("  BENCHMARK SUMMARY")
    print("═" * 62)
    print(f"  Total jobs        : {len(results)}")
    print(f"  Successful        : {len(successes)}")
    print(f"  Failed            : {len(failures)}")
    print(f"  Total wall time   : {wall_time:.2f}s")
    print(f"  Throughput        : {len(successes) / wall_time:.2f} jobs/sec")

    if latencies:
        print(f"\n  Dispatch latency (time to enqueue into Redis):")
        print(f"    Avg    : {mean(latencies):.1f} ms")
        print(f"    Median : {median(latencies):.1f} ms")
        print(f"    Min    : {min(latencies):.1f} ms")
        print(f"    Max    : {max(latencies):.1f} ms")
        if len(latencies) > 1:
            print(f"    Stdev  : {stdev(latencies):.1f} ms")

    if failures:
        print(f"\n  Failed jobs:")
        for r in failures:
            print(f"    Round {r['round']} | {r['file_name']} → {r['error'][:80]}")

    print("═" * 62)
    print()
    print("  How to interpret:")
    print("  ─────────────────")
    print("  1. Run with 1 worker terminal open  → note 'Total wall time'")
    print("  2. Run with 4 workers open          → compare wall time")
    print()
    print("  Wall time drops a lot with 4 workers:")
    print("    → bottleneck is worker count. Scale workers in prod.")
    print()
    print("  Wall time barely changes with 4 workers:")
    print("    → bottleneck is inside build_rag_document itself")
    print("      (heavy embedding, slow PDF parse, DB write, etc.)")
    print("═" * 62)


def save_results(run_data: dict, path: str = "benchmark_results.json"):
    with open(path, "w") as f:
        json.dump(run_data, f, indent=2)
    print(f"\n  Full results saved → {path}")


async def main():
    jobs = build_job_list()

    print("═" * 62)
    print("  RAG INGESTION PIPELINE — BOTTLENECK TEST")
    print("═" * 62)
    print(f"  Endpoint  : {API_URL}")
    print(f"  Files     : {len(TEST_FILES)}  x  {ROUNDS} rounds  =  {len(jobs)} total jobs")
    print(f"  Files     : {', '.join(TEST_FILES)}")
    print(f"  Mode      : Sequential (one job at a time)")
    print("═" * 62)
    print()
    print("  Starting dispatch...\n")

    run_data = await run_test(jobs)
    print_summary(run_data)
    save_results(run_data)


if __name__ == "__main__":
    asyncio.run(main())