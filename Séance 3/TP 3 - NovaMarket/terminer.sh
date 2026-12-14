#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source infra/env.sh
mkdir -p docs/preuves
exec 2>&1
if [ ! -s .runtime/pg-data/postmaster.pid ]; then bash infra/init-local.sh; fi
pg_ctl -D .runtime/pg-data status | tee docs/preuves/M06.txt
if [ ! -f .runtime/role-ok ]; then
 bash infra/m07.sh | tee docs/preuves/M07.txt
 touch .runtime/role-ok
fi
for port in "$KAFKA_PORT" "$KRAFT_PORT" "$API_PORT"; do
 if lsof -nP -iTCP:"$port" -sTCP:LISTEN; then echo "Port $port occupé"; exit 1; fi
done
"$K/kafka-server-start.sh" .runtime/kafka.properties >.runtime/server-local.log 2>&1 &
broker=$!
"$PY" -m novamarket.api >.runtime/api.log 2>&1 &
api=$!
cleanup(){ kill -TERM "$api" "$broker" 2>/dev/null || true; wait "$broker" || true; wait "$api" || true; }
trap cleanup EXIT
for i in {1..40}; do grep -q 'Kafka Server started' .runtime/server-local.log && break; sleep 1; done
grep 'Kafka Server started' .runtime/server-local.log
curl -fsS "$API_URL/events/initial"
echo
if ! "$K/kafka-topics.sh" --bootstrap-server "$KAFKA_BOOTSTRAP" --list | grep -qx nova.orders; then bash infra/m08.sh | tee docs/preuves/M08.txt; fi
for step in M09 M10a M10b M10c M11; do
 if [ ! -f ".runtime/$step-ok" ]; then
 echo "$step"
 bash infra/scenarios.sh "$step" | tee "docs/preuves/$step.txt"
 touch ".runtime/$step-ok"
 fi
done
bash infra/reprise.sh | tee docs/preuves/reprise.txt
echo "Contrôles terminés"
