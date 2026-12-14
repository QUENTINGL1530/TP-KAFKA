set -a
source infra/ports.env
KAFKA_BOOTSTRAP="127.0.0.1:$KAFKA_PORT"
set +a
K="$PWD/.runtime/kafka_2.13-4.4.0/bin"
PY="$PWD/.venv/bin/python"
export KAFKA_HEAP_OPTS="-Xms256m -Xmx512m"
if [ -d /opt/homebrew/opt/openjdk@21 ]; then
  export JAVA_HOME=/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home
  export PATH="$JAVA_HOME/bin:$PATH"
fi

export PG_BIN=/Library/PostgreSQL/19/bin
export PATH="$PG_BIN:$PATH"
export PGHOST=127.0.0.1 PGPORT="$PG_PORT" PGDATABASE=novamarket PGUSER=nova_app
export API_URL="http://127.0.0.1:$API_PORT"
export LOG_DIR="$PWD/.runtime/kafka-logs"
export KAFKA_OPTS="-Djava.net.preferIPv4Stack=true"
