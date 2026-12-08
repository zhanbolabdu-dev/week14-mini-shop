import json
import os
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter
from urllib.request import urlopen


def test_20_catalogue_latency_under_concurrent_requests(shop_url):
    workers, requests, limit_ms = 4, 50, 1000

    def fetch(_):
        started = perf_counter()
        try:
            with urlopen(f'{shop_url}/api/products', timeout=5) as response:
                valid = response.status == 200 and len(json.load(response)) == 3
        except (OSError, ValueError):
            valid = False
        return valid, 1000 * (perf_counter() - started)

    started = perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as executor:
        samples = list(executor.map(fetch, range(requests)))
    duration = perf_counter() - started
    elapsed_ms = sorted(elapsed for _, elapsed in samples)
    failures = sum(not valid for valid, _ in samples)
    p95 = elapsed_ms[ceil(0.95 * requests) - 1]
    metrics = {
        'endpoint': 'GET /api/products',
        'workers': workers,
        'requests': requests,
        'failures': failures,
        'median_ms': round(median(elapsed_ms), 2),
        'p95_ms': round(p95, 2),
        'max_ms': round(elapsed_ms[-1], 2),
        'requests_per_second': round(requests / duration, 2),
        'p95_limit_ms': limit_ms,
    }
    if report_dir := os.getenv('LAB_REPORT_DIR'):
        (Path(report_dir) / 'performance.json').write_text(
            json.dumps(metrics, indent=2) + '\n', encoding='utf-8',
        )
    assert failures == 0, metrics
    assert p95 <= limit_ms, metrics
