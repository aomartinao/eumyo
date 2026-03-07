#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict

import httpx

from eumyo_api.ingestion.crawler import extract_candidate_links_from_response
from eumyo_api.ingestion.pipeline import build_sink_from_env, run_ingestion_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ingestion across sitemap-discovered start URLs until a target acceptance count is reached")
    parser.add_argument("sitemap_index_url", help="Sitemap index URL or sitemap URL to seed discovery")
    parser.add_argument("--target-accepted", type=int, default=100, help="Stop after this many accepted rows")
    parser.add_argument("--max-sitemaps", type=int, default=25, help="Maximum sitemap/start URLs to process")
    parser.add_argument("--max-links-per-run", type=int, default=100, help="Maximum links per pipeline run")
    parser.add_argument("--sitemap-pattern", default=r"post-sitemap", help="Only process discovered sitemap URLs containing this substring")
    args = parser.parse_args()

    sink = build_sink_from_env()
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }

    with httpx.Client(timeout=30.0, follow_redirects=True, headers=headers) as client:
        response = client.get(args.sitemap_index_url)
        response.raise_for_status()
        discovered = extract_candidate_links_from_response(
            args.sitemap_index_url,
            response.text,
            response.headers.get("content-type"),
            max_links=500,
        )

    start_urls = [url for url in discovered if args.sitemap_pattern.lower() in url.lower()]
    if not start_urls and discovered:
        start_urls = discovered
    start_urls = start_urls[: args.max_sitemaps]

    total_accepted = 0
    batch_results: list[dict[str, object]] = []

    for start_url in start_urls:
        result = run_ingestion_pipeline(
            source_url=start_url,
            sink=sink,
            max_links=args.max_links_per_run,
        )
        total_accepted += result.accepted
        batch_results.append(
            {
                "source_url": start_url,
                "accepted": result.accepted,
                "rejected": result.rejected,
                "processed_links": result.processed_links,
                "review_item_ids": result.review_item_ids,
            }
        )
        if total_accepted >= args.target_accepted:
            break

    print(
        json.dumps(
            {
                "seed_url": args.sitemap_index_url,
                "processed_start_urls": len(batch_results),
                "accepted_total": total_accepted,
                "runs": batch_results,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
