"""
test_retrieval_pipeline.py
==========================
Tests the RAG retrieval pipeline via the /api/retrieval endpoint.

Uses the same session_id and user_id from the ingestion test so ChromaDB
can find the vectors stored during that run.

Setup:
  pip install aiohttp

Run:
  python test_retrieval_pipeline.py
"""

import asyncio
import json
import time
from statistics import mean, median, stdev

import aiohttp

# ──────────────────────────────────────────────────────────────────────────────
# CONFIGURATION — must match what was used during ingestion
# ──────────────────────────────────────────────────────────────────────────────

API_URL = "http://localhost:8000/api/retrieval"

# Must be the same IDs used in test_ingestion_bottleneck.py
SESSION_ID = "test-session-001"
USER_ID    = "test-user-001"

TOP_K = 5

# Placeholder queries — swap these with real questions about your PDFs
TEST_QUERIES = [
    "What is this document about?",
    "Summarize the key points.",
    "What are the main topics covered?",
    "What conclusions are drawn?",
    "Are there any important dates or numbers mentioned?",
    "What problem does this document address?",
    "Who is the intended audience?",
    "What recommendations are made?",
    "What is the document's main argument?",
    "List the most important facts from the document.",
]

# ──────────────────────────────────────────────────────────────────────────────


def build_job_list() -> list[dict]:
    """Build one payload per query. retrieval_id is generated server-side."""
    jobs = []
    for i, query in enumerate(TEST_QUERIES, start=1):
        jobs.append({
            "payload": {
                "query":      query,
                "session_id": SESSION_ID,
                "user_id":    USER_ID,
                "top_k":      TOP_K,
            },
            "_meta": {
                "index": i,
                "query": query,
            }
        })
    return jobs


async def dispatch_job(
    session: aiohttp.ClientSession,
    job: dict,
) -> dict:
    """POST one retrieval job and record latency + response."""
    payload = job["payload"]
    meta    = job["_meta"]

    t0 = time.perf_counter()
    try:
        async with session.post(
            API_URL,
            json=payload,
            timeout=aiohttp.ClientTimeout(total=60),
        ) as resp:
            elapsed_ms = (time.perf_counter() - t0) * 1000
            body = await resp.text()
            success = resp.status == 200

            try:
                parsed = json.loads(body)
                body_display = json.dumps(parsed, indent=2)
            except Exception:
                parsed = None
                body_display = body

            status_icon = "✓" if success else "✗"
            print(f"\n  [{meta['index']:>2}] {status_icon}  {elapsed_ms:.1f} ms | HTTP {resp.status}")
            print(f"       Query    : {meta['query']}")
            if success:
                print(f"       Response : {body_display[:500]}")
            else:
                print(f"       Error    : {body[:200]}")

            return {
                "index":       meta["index"],
                "query":       meta["query"],
                "status_code": resp.status,
                "elapsed_ms":  elapsed_ms,
                "success":     success,
                "response":    parsed if parsed else body,
                "error":       None if success else body,
            }

    except Exception as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000
        print(f"\n  [{meta['index']:>2}] ✗  {elapsed_ms:.1f} ms | ERROR")
        print(f"       Query : {meta['query']}")
        print(f"       Error : {exc}")
        return {
            "index":       meta["index"],
            "query":       meta["query"],
            "status_code": -1,
            "elapsed_ms":  elapsed_ms,
            "success":     False,
            "response":    None,
            "error":       str(exc),
        }


async def run_test(jobs: list[dict]) -> dict:
    """Dispatch all retrieval jobs sequentially and collect results."""
    results = []

    async with aiohttp.ClientSession() as session:
        wall_start = time.perf_counter()

        for job in jobs:
            result = await dispatch_job(session, job)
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
    print("  RETRIEVAL PIPELINE — SUMMARY")
    print("═" * 62)
    print(f"  Session ID      : {SESSION_ID}")
    print(f"  User ID         : {USER_ID}")
    print(f"  Top K           : {TOP_K}")
    print(f"  Total queries   : {len(results)}")
    print(f"  Successful      : {len(successes)}")
    print(f"  Failed          : {len(failures)}")
    print(f"  Total wall time : {wall_time:.2f}s")

    if latencies:
        print(f"\n  Retrieval latency (dispatch → API response):")
        print(f"    Avg    : {mean(latencies):.1f} ms")
        print(f"    Median : {median(latencies):.1f} ms")
        print(f"    Min    : {min(latencies):.1f} ms")
        print(f"    Max    : {max(latencies):.1f} ms")
        if len(latencies) > 1:
            print(f"    Stdev  : {stdev(latencies):.1f} ms")

    if failures:
        print(f"\n  Failed queries:")
        for r in failures:
            print(f"    [{r['index']}] {r['query']} → {r['error'][:80]}")

    print("═" * 62)
    print()
    print("  What to check in the results:")
    print("  ─────────────────────────────")
    print("  • Are chunks being returned for each query?")
    print("  • Do returned chunks match the query topic?")
    print("  • Is top_k=5 actually returning 5 chunks?")
    print("  • Are session_id / user_id filtering correctly?")
    print("    (only chunks from your ingestion session should appear)")
    print("═" * 62)


def save_results(run_data: dict, path: str = "retrieval_results.json"):
    with open(path, "w") as f:
        json.dump(run_data, f, indent=2)
    print(f"\n  Full results saved → {path}")


async def main():
    jobs = build_job_list()

    print("═" * 62)
    print("  RAG RETRIEVAL PIPELINE — TEST")
    print("═" * 62)
    print(f"  Endpoint   : {API_URL}")
    print(f"  Session ID : {SESSION_ID}")
    print(f"  User ID    : {USER_ID}")
    print(f"  Top K      : {TOP_K}")
    print(f"  Queries    : {len(jobs)}")
    print("═" * 62)
    print()
    print("  Dispatching queries...\n")

    run_data = await run_test(jobs)
    print_summary(run_data)
    save_results(run_data)


if __name__ == "__main__":
    asyncio.run(main())