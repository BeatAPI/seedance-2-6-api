#!/usr/bin/env bash
set -euo pipefail

: "${BEATAPI_API_KEY:?Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys}"
MODEL="${BEATAPI_MODEL:-seedance-2.6}"

# 1. Create Seedance 2.6 (or seedance-2.6-flash) video generation task
curl -sS -X POST "https://api.beatapi.io/v1/videos/tasks" \
  -H "Authorization: Bearer ${BEATAPI_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "'"${MODEL}"'",
    "prompt": "Cinematic slow-motion tracking shot through a sunlit bamboo forest, crisp wind and rustling leaves.",
    "duration": 8,
    "resolution": "720p",
    "aspect_ratio": "16:9",
    "generate_audio": true,
    "task_type": "auto"
  }'

# 2. Poll result (replace TASK_ID with data.id from step 1)
# curl -sS "https://api.beatapi.io/v1/tasks/TASK_ID" -H "Authorization: Bearer ${BEATAPI_API_KEY}"
