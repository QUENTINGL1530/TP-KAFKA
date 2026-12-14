#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
source infra/env.sh
mkdir -p .runtime
mkdir -m 700 -p .runtime/pg-socket
if [ ! -e .runtime/pg-data ]; then
 initdb -D .runtime/pg-data --auth-local=peer --auth-host=scram-sha-256 --encoding=UTF8 --locale=C
fi
pg_ctl -D .runtime/pg-data status || bash infra/pg-start.sh
