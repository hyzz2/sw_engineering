#!/usr/bin/env bash
# Moodia Fuseki 중지 스크립트
set -euo pipefail
RUN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="$RUN_DIR/fuseki.pid"

if [[ ! -f "$PID_FILE" ]]; then
    echo "PID 파일 없음 — 이미 중지된 상태"
    exit 0
fi

PID=$(cat "$PID_FILE")
if kill -0 "$PID" 2>/dev/null; then
    kill "$PID"
    sleep 2
    if kill -0 "$PID" 2>/dev/null; then
        kill -9 "$PID"
    fi
    echo "✅ Fuseki 중지 (PID $PID)"
else
    echo "PID $PID 미가동 상태"
fi
rm -f "$PID_FILE"
