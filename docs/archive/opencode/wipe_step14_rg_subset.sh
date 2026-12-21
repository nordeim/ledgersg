#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
echo "=== install ripgrep static binary into ~/bin ==="
cd /tmp
curl -sL -o rg.tar.gz https://github.com/BurntSushi/ripgrep/releases/download/14.1.1/ripgrep-14.1.1-x86_64-unknown-linux-musl.tar.gz
ls -lh rg.tar.gz
tar xzf rg.tar.gz
cp ripgrep-14.1.1-x86_64-unknown-linux-musl/rg ~/bin/rg
chmod +x ~/bin/rg
hash -r
~/bin/rg --version | head -2
cd ~/ledgersg/apps/backend
~/bin/rg -l "ledgersg\.E112" config apps common || true
echo "=== targeted re-run of the 3 failures (PGHOST exported) ==="
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
export TEST_PG_HOST="$HOME/pgrun"
export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PGHOST="$HOME/pgrun"
taskset -c 0,1 .venv/bin/python -m pytest -q -rs \
  "tests/security/test_migration_runner_p263.py::TestApplyP258RungP263::test_f5a_the_idempotent_rerun_on_a_composite_db" \
  "tests/security/test_migration_runner_p263.py::TestApplyP258RungP263::test_f5b_the_swap_on_a_simulated_held_volume" \
  "tests/security/test_boot_object_set_p266.py::TestTheObjectSetBootCheckP266::test_the_id_is_not_taken_elsewhere" 2>&1 | tail -8
echo "subset rc=${PIPESTATUS[0]}"
echo "STEP14_DONE"
