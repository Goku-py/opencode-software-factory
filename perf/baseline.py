#!/usr/bin/env python3
"""Stdlib-only micro-benchmark baseline (Phase 4, Flow F6 step 2).

Workloads (one variable at a time, no server/network/browser):
  A. SHA-256 hashing of fixtures/fullstack-todo/backend/server.mjs
     + fixtures/fullstack-todo/frontend/index.html, repeated 200x.
     File bytes are read once before timing; each timed iteration
     hashes both byte strings with hashlib.sha256.
  B. JSON parse (json.loads) of a generated 1000-record JSON array,
     repeated 200x. The payload is generated once with a fixed seed
     (random.Random(42)) and encoded once before timing.

Reports per-iteration median/mean (and min/max/stdev) in milliseconds.
Warm-up iterations are run but not counted in the reported statistics.
Exit 0 on success; missing input files raise and exit non-zero.
"""

import hashlib
import json
import random
import statistics
import time
from pathlib import Path

REPS = 200
WARMUP = 20
SEED = 42

ROOT = Path(__file__).resolve().parent.parent
SERVER_MJS = ROOT / "fixtures" / "fullstack-todo" / "backend" / "server.mjs"
INDEX_HTML = ROOT / "fixtures" / "fullstack-todo" / "frontend" / "index.html"


def time_iterations(fn, reps=REPS, warmup=WARMUP):
    for _ in range(warmup):
        fn()
    samples_ms = []
    for _ in range(reps):
        start = time.perf_counter()
        fn()
        samples_ms.append((time.perf_counter() - start) * 1000.0)
    return samples_ms


def report(label, samples_ms):
    print(
        f"{label}: n={len(samples_ms)} "
        f"median_ms={statistics.median(samples_ms):.4f} "
        f"mean_ms={statistics.mean(samples_ms):.4f} "
        f"min_ms={min(samples_ms):.4f} "
        f"max_ms={max(samples_ms):.4f} "
        f"stdev_ms={statistics.pstdev(samples_ms):.4f}"
    )


def main():
    server_bytes = SERVER_MJS.read_bytes()
    html_bytes = INDEX_HTML.read_bytes()
    print(f"server.mjs_bytes={len(server_bytes)} index.html_bytes={len(html_bytes)}")

    # Workload A: SHA-256 of both fixture files per iteration.
    def hash_workload():
        digest = hashlib.sha256(server_bytes).hexdigest()
        digest = hashlib.sha256(html_bytes).hexdigest()
        return digest

    last_digest = hash_workload()
    report_a = time_iterations(hash_workload)
    report("sha256_two_files", report_a)
    print(f"sha256_last_digest_prefix={last_digest[:16]}")

    # Workload B: JSON parse of a generated 1000-record array.
    rng = random.Random(SEED)
    records = [
        {
            "id": i,
            "title": f"task-{i}-{rng.randint(0, 1000000)}",
            "done": bool(rng.getrandbits(1)),
            "priority": rng.randint(1, 5),
        }
        for i in range(1000)
    ]
    payload = json.dumps(records)
    print(f"json_payload_chars={len(payload)} records={len(records)} seed={SEED}")

    def parse_workload():
        return json.loads(payload)

    parsed_len = len(parse_workload())
    report_b = time_iterations(parse_workload)
    report("json_parse_1000_records", report_b)
    print(f"json_parsed_records={parsed_len}")
    print(f"reps={REPS} warmup={WARMUP}")


if __name__ == "__main__":
    main()
