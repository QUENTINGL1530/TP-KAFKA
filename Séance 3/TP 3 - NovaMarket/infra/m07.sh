set -eu
source infra/env.sh
test -s .runtime/pg-data/PG_VERSION
pg_isready -h "$PWD/.runtime/pg-socket" -p "$PGPORT" -d postgres -U "$(id -un)"
if [ ! -e .runtime/pg-password ]; then
 (umask 077; "$PY" -c 'import secrets; print(secrets.token_hex(24))' > .runtime/pg-password)
fi
export PGPASSWORD="$(<.runtime/pg-password)"
admin(){ psql -X -v ON_ERROR_STOP=1 -h "$PWD/.runtime/pg-socket" -U "$(id -un)" -d "$1" -f "$2"; }
admin postgres infra/roles.sql
admin novamarket infra/schema.sql
psql -X -v ON_ERROR_STOP=1 <<'SQL'
SELECT current_user,current_database(),inet_server_port();
BEGIN;
INSERT INTO order_events VALUES ('test-sql','ord-test',100,'EUR');
SELECT * FROM order_events WHERE event_id='test-sql';
ROLLBACK;
SELECT COUNT(*) FROM order_events;
SQL
