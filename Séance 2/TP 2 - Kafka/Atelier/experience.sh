#!/bin/bash
set -eo pipefail
source infra/env.sh
D=docs/preuves
C=.runtime/kafka.properties
cli(){ "$K/kafka-$1.sh" --bootstrap-server "$KAFKA_BOOTSTRAP" "${@:2}"; }
start(){
 "$K/kafka-server-start.sh" "$C" > ".runtime/server-$1.log" 2>&1 &
 pid=$!
 for i in {1..40}; do grep -q 'Kafka Server started' ".runtime/server-$1.log" && return 0; sleep 1; done
 tail ".runtime/server-$1.log"; exit 1
}
stop(){
 if [[ -n "$pid" ]]; then kill -TERM "$pid" || true; wait "$pid" || true; pid=; fi
 for port in 9092 9093; do lsof -nP -iTCP:$port -sTCP:LISTEN || echo "$port libre"; done
}
readtopic(){ cli console-consumer --topic s2.demo --from-beginning --max-messages "$1" --timeout-ms 20000 --formatter-property print.partition=true --formatter-property print.offset=true; }
test ! -e .runtime/kafka-data
"$K/kafka-storage.sh" format --standalone -t "$("$K/kafka-storage.sh" random-uuid)" -c "$C" | tee "$D/02.txt"
trap stop EXIT
start 1
{ lsof -nP -iTCP:9092 -iTCP:9093 -sTCP:LISTEN
cli metadata-quorum describe --status
cli topics --create --topic s2.demo --partitions 3 --replication-factor 1
cli topics --describe --topic s2.demo; } | tee "$D/03.txt"
printf '{"message":"terminal-1"}\n{"message":"terminal-2"}\n' | cli console-producer --topic s2.demo
{ readtopic 2
"$PY" -c 'import confluent_kafka; print(confluent_kafka.version())'
"$PY" -m examples.producer; } | tee "$D/04.txt"
for g in a a b; do echo "GROUP_ID=s2-groupe-$g"; GROUP_ID=s2-groupe-$g "$PY" -m examples.consumer; done | tee "$D/05.txt"
cli consumer-groups --describe --group s2-groupe-a | tee "$D/06.txt"
stop > "$D/arret.txt"
pid=
start 2
readtopic 5 | tee "$D/07.txt"
stop > "$D/fin.txt"
