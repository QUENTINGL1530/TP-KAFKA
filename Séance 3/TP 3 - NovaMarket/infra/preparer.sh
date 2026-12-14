set -eu
cd "$(dirname "$0")/.."
test ! -e .runtime || { echo "Dossier .runtime existant, arrêt."; exit 1; }
dist=kafka_2.13-4.4.0
test -x "$HOME/Projects/m1-ingestion/.runtime/$dist/bin/kafka-storage.sh"
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
mkdir .runtime
ln -s "$HOME/Projects/m1-ingestion/.runtime/$dist" ".runtime/$dist"
source infra/env.sh
mkdir -p "$LOG_DIR"
"$PY" infra/render-kafka.py
"$K/kafka-storage.sh" format --standalone -t "$("$K/kafka-storage.sh" random-uuid)" -c .runtime/kafka.properties
