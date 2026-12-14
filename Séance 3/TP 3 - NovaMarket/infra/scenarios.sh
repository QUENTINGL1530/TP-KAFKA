#!/bin/bash
set -euo pipefail
source infra/env.sh
export PGPASSWORD="$(<.runtime/pg-password)"
sql(){ psql -X -v ON_ERROR_STOP=1 -c "$1"; }
count(){ local n; n=$(psql -XAt -c 'SELECT COUNT(*) FROM order_events'); echo "Lignes SQL = $n"; test "$n" = "$1"; }
group(){ "$K/kafka-consumer-groups.sh" --bootstrap-server "$KAFKA_BOOTSTRAP" --describe --group nova-s3 | awk 'NF>5 {print $1,$2,$3,$4,$5,$6}'; }
publish(){ "$PY" -m novamarket.producteur "$1"; }
consume(){ "$PY" -m novamarket.consommateur --attente 35 --max "$@"; }
rows(){ sql 'SELECT event_id,order_id,total_cents,currency FROM order_events ORDER BY event_id'; }
case "$1" in
M09) count 0; consume 3; rows; count 3; group ;;
M10a) count 3; publish suite; count 3; group; consume 2; count 5 ;;
M10b) count 5; consume 5 --groupe nova-rejeu; count 5; publish suite; consume 2; count 5 ;;
M10c) count 5; publish incident
rc=0
consume 1 --crash-apres-sql evt-6 || rc=$?
echo "Code de sortie = $rc"
test "$rc" = 86
count 6; group; consume 1; count 6
sql "SELECT count(*) AS occurrences_evt6 FROM order_events WHERE event_id='evt-6'" ;;
M11) count 6; rows; group; lsof -nP -iTCP:"$PGPORT","$KAFKA_PORT","$API_PORT" -sTCP:LISTEN ;;
*) exit 2 ;;
esac
