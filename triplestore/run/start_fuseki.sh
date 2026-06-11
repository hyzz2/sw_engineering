#!/usr/bin/env bash
# Moodia Fuseki 가동 스크립트
# 사용: bash start_fuseki.sh
# 중지: bash stop_fuseki.sh

set -euo pipefail

FUSEKI_BIN="/opt/apache-jena-fuseki-5.4.0/fuseki-server"
PORT="${FUSEKI_PORT:-3030}"
DATASET="moodia"
RUN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$RUN_DIR/logs"
PID_FILE="$RUN_DIR/fuseki.pid"
ONTOLOGY_TTL="$RUN_DIR/../../ontology/moodia_v1.ttl"
SAMPLE_TTL="$RUN_DIR/../../ontology/sample_data_v0.ttl"

mkdir -p "$LOG_DIR"

if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "이미 가동 중 (PID: $(cat "$PID_FILE"), port: $PORT)"
    exit 0
fi

echo "Fuseki 가동 (포트 $PORT, in-memory dataset /$DATASET)"
nohup "$FUSEKI_BIN" --port "$PORT" --mem --update "/$DATASET" \
    > "$LOG_DIR/fuseki.log" 2>&1 &
echo $! > "$PID_FILE"

sleep 5

if curl -s -f -o /dev/null "http://localhost:$PORT/\$/ping"; then
    echo "✅ Fuseki ready — PID $(cat "$PID_FILE")"
    echo "   SPARQL endpoint: http://localhost:$PORT/$DATASET/sparql"
    echo "   Data endpoint  : http://localhost:$PORT/$DATASET/data"
    echo ""
    echo "스키마·샘플 데이터 적재..."
    curl -s -X POST -H "Content-Type: text/turtle" \
        --data-binary @"$ONTOLOGY_TTL" \
        "http://localhost:$PORT/$DATASET/data?default" > /dev/null
    curl -s -X POST -H "Content-Type: text/turtle" \
        --data-binary @"$SAMPLE_TTL" \
        "http://localhost:$PORT/$DATASET/data?default" > /dev/null

    COUNT=$(curl -s -G "http://localhost:$PORT/$DATASET/sparql" \
        --data-urlencode "query=SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }" \
        -H "Accept: application/sparql-results+json" \
        | python3 -c "import sys,json; print(json.load(sys.stdin)['results']['bindings'][0]['n']['value'])")
    echo "✅ 적재 완료 — 총 $COUNT 트리플"
else
    echo "❌ ping 실패. 로그: $LOG_DIR/fuseki.log"
    tail -20 "$LOG_DIR/fuseki.log"
    exit 1
fi
