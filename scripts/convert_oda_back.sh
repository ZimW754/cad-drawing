#!/usr/bin/env bash
set -euo pipefail
TOOLS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IN_DIR="${1:?input directory}"
OUT_DIR="${2:?output directory}"
. "$TOOLS/oda_lib.sh"
run_oda "$IN_DIR" "$OUT_DIR" DXF '*.DWG'
