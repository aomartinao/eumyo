#!/usr/bin/env bash
set -euo pipefail

uvicorn eumyo_api.main:app --reload --host 0.0.0.0 --port 8000
