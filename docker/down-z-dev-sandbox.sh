#!/usr/bin/env bash
# Tear down the dev-sandbox stack.
# Usage:  sudo ./down-z-dev-sandbox.sh
set -euo pipefail

cd "$(dirname "$0")"

set -a
# shellcheck disable=SC1091
source ./z-dev-sandbox.env
set +a

docker compose -f docker-compose-z-dev-sandbox.yml down -v "$@"
