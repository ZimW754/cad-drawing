#!/usr/bin/env bash
# Shared ODA File Converter driver (headless via Xvfb, or an existing DISPLAY).
# Paths are found automatically; override with ODA_BIN / XVFB_BIN / CAD_WORKSPACE.
# shellcheck shell=bash
set -euo pipefail

_LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE="${CAD_WORKSPACE:-$PWD}"

_find_first() {
  local c base
  for c in "$@"; do
    [ -n "$c" ] && [ -x "$c" ] && { echo "$c"; return 0; }
  done
  return 1
}

if [ -n "${ODA_BIN:-}" ] && [ -x "${ODA_BIN}" ]; then
  : # env override
else
  ODA_BIN="$(_find_first \
    "$WORKSPACE/.oda/squashfs-root/usr/bin/ODAFileConverter" \
    "$(dirname "$_LIB_DIR")/.oda/squashfs-root/usr/bin/ODAFileConverter" \
    "/opt/ODAFileConverter/ODAFileConverter" \
    "$(command -v ODAFileConverter 2>/dev/null || true)" \
    "$(command -v ODAFileConverter.AppImage 2>/dev/null || true)" || true)"
fi
if [ -n "${XVFB_BIN:-}" ] && [ -x "${XVFB_BIN}" ]; then
  : # env override
else
  XVFB_BIN="$(_find_first \
    "$WORKSPACE/.oda/xvfb-root/usr/bin/Xvfb" \
    "$(dirname "$_LIB_DIR")/.oda/xvfb-root/usr/bin/Xvfb" \
    "$(command -v Xvfb 2>/dev/null || true)" || true)"
fi

run_oda() {
  # run_oda <in_dir> <out_dir> <ACAD2018> <input_glob>
  local in_dir="$1" out_dir="$2" target="$3" pattern="$4"
  if [ -z "${ODA_BIN:-}" ] || [ ! -x "$ODA_BIN" ]; then
    echo "ODA File Converter not found. Install it (see skill README) or set ODA_BIN=/path/to/ODAFileConverter." >&2
    return 1
  fi
  mkdir -p "$in_dir" "$out_dir"
  local attempt xpid="" i log n disp=()
  for attempt in 1 2 3; do
    if [ -n "${XVFB_BIN:-}" ] && [ -x "$XVFB_BIN" ]; then
      mkdir -p /tmp/.X11-unix
      n=$((80 + (RANDOM % 100)))
      while [ -e "/tmp/.X${n}-lock" ] || [ -S "/tmp/.X11-unix/X${n}" ]; do
        n=$((80 + (RANDOM % 100)))
      done
      "$XVFB_BIN" ":${n}" -screen 0 1024x768x24 -nolisten tcp >"/tmp/xvfb-oda-${n}.log" 2>&1 &
      xpid=$!
      for i in $(seq 1 50); do
        [ -S "/tmp/.X11-unix/X${n}" ] && break
        sleep 0.2
      done
      if [ ! -S "/tmp/.X11-unix/X${n}" ]; then
        kill "$xpid" 2>/dev/null || true
        wait "$xpid" 2>/dev/null || true
        xpid=""
        continue
      fi
      disp=("DISPLAY=:${n}" "QT_QPA_PLATFORM=xcb")
    elif [ -n "${DISPLAY:-}" ]; then
      : # use the existing display
    else
      echo "No Xvfb binary and no DISPLAY. Install Xvfb (apt install xvfb) or set XVFB_BIN." >&2
      return 1
    fi
    set +e
    env ${disp[@]+"${disp[@]}"} "$ODA_BIN" "$in_dir" "$out_dir" "ACAD2018" "$target" 0 1 "$pattern" > /tmp/oda-final.log 2>&1
    local ec=$?
    set -e
    if [ -n "$xpid" ]; then
      kill "$xpid" 2>/dev/null || true
      wait "$xpid" 2>/dev/null || true
    fi
    if [ "$ec" -eq 0 ]; then
      return 0
    fi
    echo "ODA attempt ${attempt} failed (exit ${ec}); see /tmp/oda-final.log" >&2
    sleep 1
  done
  echo "ODA conversion failed after retries (${target} ${pattern})" >&2
  return 1
}
