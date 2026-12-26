#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# The v14.16 updater (force_update_v1416.sh), the v14.17 updater
# (force_update_v1417.sh), the v14.18 updater (force_update_v1418.sh), the
# v14.19 updater (force_update_v1419.sh), the v14.20 updater
# (force_update_v1420.sh), the v14.21 updater (force_update_v1421.sh) and the
# v14.22 updater (force_update_v1422.sh) and the v14.23 updater
# (force_update_v1423.sh), the v14.24 updater (force_update_v1424.sh) and the
# v14.25 updater (force_update_v1425.sh), the v14.26 updater
# (force_update_v1426.sh), the v14.27 updater (force_update_v1427.sh), the
# v14.28 updater (force_update_v1428.sh), the v14.29 updater
# (force_update_v1429.sh), the v14.30 updater (force_update_v1430.sh), the
# v14.31 updater (force_update_v1431.sh) and the v14.32 updater
# (force_update_v1432.sh), the v14.33 updater (force_update_v1433.sh) and the
# v14.34 updater (force_update_v1434.sh) and the v14.35 updater
# (force_update_v1435.sh) stay in the package so older staged releases keep
# their chain; this release installs through v14.36.
exec /usr/bin/env bash "$SCRIPT_DIR/force_update_v1436.sh" "$@"
