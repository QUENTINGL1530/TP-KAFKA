set -eu
source infra/env.sh
topics(){ "$K/kafka-topics.sh" --bootstrap-server "$KAFKA_BOOTSTRAP" "$@"; }
topics --create --topic nova.orders --partitions 1 --replication-factor 1
topics --describe --topic nova.orders
curl -si "$API_URL/events/initial" | head -1
curl -si "$API_URL/chemin-inconnu" | head -1
"$PY" -m novamarket.producteur initial
