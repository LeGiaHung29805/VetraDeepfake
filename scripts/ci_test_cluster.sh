#!/usr/bin/env bash
# Linux only. Enter via the workflow's isolated network namespace as the runner.
set -euo pipefail
export PATH="/usr/lib/postgresql/16/bin:$PATH"
[[ $(id -u) != 0 && $(ip -o link show | wc -l) == 1 ]] || { echo "Expected private loopback"; exit 1; }
umask 077
cluster=$(mktemp -d)
trap 'pg_ctl -D "$cluster/data" -m immediate -w stop >/dev/null 2>&1 || true; rm -rf -- "$cluster"' EXIT
initdb -D "$cluster/data" --no-instructions --encoding=UTF8 --locale=C \
  --auth-host=scram-sha-256 --auth-local=peer > /dev/null
pg_ctl -D "$cluster/data" -l "$cluster/db.log" -w -t 30 \
  -o "-p 55432 -k $cluster -h 127.0.0.1 -c log_min_error_statement=panic" start
sql() { psql -X -v ON_ERROR_STOP=1 -q -h "$cluster" -p 55432 -d postgres; }
for role in migrate app worker purge; do
  pw=$(openssl rand -hex 24)
  sql <<< "CREATE ROLE vetra_test_$role LOGIN PASSWORD '$pw';"
  export "VETRA_TEST_${role^^}_URL=postgresql+psycopg://vetra_test_$role:$pw@127.0.0.1:55432/vetra_test"
done
sql <<'SQL'
CREATE DATABASE vetra_test OWNER vetra_test_migrate;
REVOKE ALL ON DATABASE vetra_test FROM PUBLIC;
GRANT CONNECT ON DATABASE vetra_test TO vetra_test_migrate, vetra_test_app, vetra_test_worker, vetra_test_purge;
SQL
VETRA_TEST_KEY=$(python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')
export VETRA_TEST_KEY
export PYTHONHASHSEED=0 VETRA_BROWSER_TEST=1 VETRA_ANALYSIS_MODE=fixture
python -m scripts.ci_vee test
