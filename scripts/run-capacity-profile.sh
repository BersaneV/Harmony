#!/usr/bin/env bash
# Run in a separate checkout. Requires npm ci, a local Chrome and a debug server build.
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  1|4) source_mode=webaudio-canvas; rate=$1; duration=120 ;;
  native) source_mode=native-fake; rate=4; duration=180 ;;
  *) echo 'Usage: bash scripts/run-capacity-profile.sh 1|4|native' >&2; exit 2 ;;
esac
umask 077
mkdir -p .local
dir=$(mktemp -d "$PWD/.local/capacity-XXXXXX")
echo "Private output: $dir"
export HARMONY_TEST_URL=http://127.0.0.1:18581 HARMONY_WEB_URL=http://127.0.0.1:1420
python3 - <<'PY'
import socket
for p in (1420, 18581):
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", p))
        sock.listen(1)
PY
python3 scripts/configure.py --directory "$dir" > "$dir/setup.log"
export HARMONY_ENV_FILE="$dir/.env"
export HARMONY_MEDIA_TRANSPORT=p2p HARMONY_P2P_DIAGNOSTICS=false HARMONY_CALL_STUN_URLS=
export HARMONY_STORAGE_DIR="$dir/files" DATABASE_URL="sqlite:$dir/call.db"
export HARMONY_PUBLIC_API_URL="$HARMONY_TEST_URL" HARMONY_BIND=127.0.0.1:18581
python3 scripts/with-env.py target/debug/harmony-server >"$dir/server.log" 2>&1 &
server=$!
node node_modules/vite/bin/vite.js apps/desktop --host 127.0.0.1 --port 1420 --strictPort >"$dir/vite.log" 2>&1 &
web=$!
trap 'kill "$server" "$web" 2>/dev/null || true; wait "$server" "$web" 2>/dev/null || true' EXIT
for i in {1..30}; do
  kill -0 "$server" "$web"
  if curl -fs "$HARMONY_TEST_URL/health" >/dev/null && curl -fs "$HARMONY_WEB_URL" >/dev/null; then
    export HARMONY_CAPACITY_BITRATE_MBPS=$rate HARMONY_CAPACITY_FPS=15 HARMONY_CAPACITY_HEIGHT=720
    export HARMONY_CAPACITY_MEDIA_SOURCE=$source_mode HARMONY_CAPACITY_BROWSER_MODE=processes
    export HARMONY_CAPACITY_SECONDS=$duration HARMONY_CAPACITY_SETTLE_SECONDS=30
    export HARMONY_CALL_REPORT="$dir/run.json"
    python3 scripts/with-env.py python3 scripts/profile-capacity.py
    exit 0
  fi
  sleep 1
done
echo "Loopback services unavailable" >&2
exit 1
