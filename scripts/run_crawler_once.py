#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from eumyo_api.ingestion.crawler import crawl_source


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one crawl pass for a source URL")
    parser.add_argument("source_url", help="Source URL to crawl")
    args = parser.parse_args()

    result = crawl_source(args.source_url)

    payload = {
        "source_url": result.source_url,
        "fetched_at": result.fetched_at.isoformat(),
        "http_status": result.http_status,
        "checksum": result.checksum,
        "discovered_links": result.discovered_links,
    }

    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
