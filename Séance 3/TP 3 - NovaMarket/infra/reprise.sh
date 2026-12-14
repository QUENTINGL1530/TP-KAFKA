set -eu
source infra/env.sh
pg_ctl -D .runtime/pg-data -m fast -w stop
bash infra/pg-start.sh
export PGPASSWORD="$(<.runtime/pg-password)"
psql -X -c "SELECT COUNT(*) AS apres_redemarrage FROM order_events"
pg_ctl -D .runtime/pg-data -m fast -w stop
