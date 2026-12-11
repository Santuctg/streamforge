#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# The v14.15 updater (force_update_v1415.sh) stays in the package so older
# staged releases keep their chain; this release installs through v14.16.
exec /usr/bin/env bash "$SCRIPT_DIR/force_update_v1416.sh" "$@"
