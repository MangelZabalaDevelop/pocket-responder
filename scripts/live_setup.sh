#!/usr/bin/env bash
# Live mode, part 1: a private Velociraptor server on the Dell Pro Precision with GB10.
#
# Creates once, in live/: the server keys and certificates, the client settings, the client installer for the
# owner's Windows computers and an API key that only Pocket Responder uses. Then runs the server as a user
# service. Safe to run again: existing keys are kept, so installed clients stay connected.
#
#   scripts/live_setup.sh            set up or refresh, then check that the server answers
#   scripts/live_setup.sh --share    also serve the installer to the lab for 30 minutes (http://<this-ip>:8088/)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LIVE="$ROOT/live"
VDIR="$ROOT/tools/velociraptor"
VELO="$VDIR/velociraptor"
VERSION="0.77.4"
BIN_SHA="365e70d020f76afcecb1ccb0302157fbeac6ae5bdf9f777077a9e17e9844fb70"
MSI="$VDIR/velociraptor-v$VERSION-windows-amd64.msi"
MSI_SHA="c8d5705157a752c9b9ed8bf08769a30030e30766b998cedb7436a2be2b5bf76f"
URL="https://github.com/Velocidex/velociraptor/releases/download/v$VERSION"
PORT="${POCKET_VELO_PORT:-8000}"
IP="${POCKET_VELO_IP:-$(ip -4 route get 1.1.1.1 | sed -n 's/.* src \([0-9.]*\).*/\1/p')}"
UNIT="pocket-responder-velociraptor.service"

say() { printf '\n==> %s\n' "$*"; }
verify() { echo "$2  $1" | sha256sum -c --quiet - || { echo "Checksum mismatch: $1" >&2; exit 1; }; }
velo() { "$VELO" --nobanner "$@"; }

[ "$(uname -m)" = "aarch64" ] || { echo "This script is for the Dell Pro Precision with GB10 (aarch64)." >&2; exit 1; }
[ -n "$IP" ] || { echo "Could not find this computer's address. Set POCKET_VELO_IP." >&2; exit 1; }
mkdir -p "$VDIR" "$LIVE/data" "$LIVE/logs" "$LIVE/share"
chmod 700 "$LIVE"

say "1/6 Velociraptor $VERSION (pinned SHA-256)"
if [ ! -x "$VELO" ]; then
  curl -fsSL "$URL/velociraptor-v$VERSION-linux-arm64.gz" | gunzip > "$VELO.tmp"
  verify "$VELO.tmp" "$BIN_SHA" && chmod +x "$VELO.tmp" && mv "$VELO.tmp" "$VELO"
fi
if [ ! -f "$MSI" ]; then
  curl -fsSL -o "$MSI.tmp" "$URL/velociraptor-v$VERSION-windows-amd64.msi"
  verify "$MSI.tmp" "$MSI_SHA" && mv "$MSI.tmp" "$MSI"
fi
verify "$VELO" "$BIN_SHA"
verify "$MSI" "$MSI_SHA"

say "2/6 Server settings for https://$IP:$PORT/ (keys are created only once)"
if [ ! -f "$LIVE/server.config.yaml" ]; then
  velo config generate --merge "$(cat <<EOF
{"Client": {"server_urls": ["https://$IP:$PORT/"], "use_self_signed_ssl": true},
 "Frontend": {"hostname": "$IP", "bind_address": "0.0.0.0", "bind_port": $PORT},
 "API": {"bind_address": "127.0.0.1", "bind_port": 8001},
 "GUI": {"bind_address": "127.0.0.1", "bind_port": 8889},
 "Monitoring": {"bind_address": "127.0.0.1", "bind_port": 8003},
 "Datastore": {"implementation": "FileBaseDataStore", "location": "$LIVE/data", "filestore_directory": "$LIVE/data"},
 "Logging": {"output_directory": "$LIVE/logs", "separate_logs_per_component": true}}
EOF
)" > "$LIVE/server.config.yaml.tmp"
  mv "$LIVE/server.config.yaml.tmp" "$LIVE/server.config.yaml"
fi

say "3/6 Client settings and the Pocket Responder API key"
velo --config "$LIVE/server.config.yaml" config client > "$LIVE/client.config.yaml"
if [ ! -f "$LIVE/api.config.yaml" ]; then
  # investigator: can list computers, collect artifacts and read results. It cannot run programs on them.
  velo --config "$LIVE/server.config.yaml" config api_client --name pocket-responder \
    --role investigator,api "$LIVE/api.config.yaml"
fi
chmod 600 "$LIVE"/*.yaml

say "4/6 Client installer for the Windows computers"
rm -f "$LIVE/share/"*
velo config repack --msi "$MSI" "$LIVE/client.config.yaml" "$LIVE/share/pocket-responder-client.msi" \
  >/dev/null 2>"$LIVE/logs/repack.log" || { cat "$LIVE/logs/repack.log" >&2; exit 1; }
cp "$LIVE/client.config.yaml" "$MSI" "$LIVE/share/"
(cd "$LIVE/share" && sha256sum -- * > SHA256SUMS)

say "5/6 Background service ($UNIT)"
mkdir -p "$HOME/.config/systemd/user"
cat > "$HOME/.config/systemd/user/$UNIT" <<EOF
[Unit]
Description=Pocket Responder live mode: Velociraptor server
After=network-online.target

[Service]
ExecStart="$VELO" --nobanner --config "$LIVE/server.config.yaml" --definitions "$ROOT/config/velociraptor" frontend
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
EOF
systemctl --user daemon-reload
systemctl --user enable "$UNIT" >/dev/null 2>&1
systemctl --user restart "$UNIT"
loginctl enable-linger "$USER" 2>/dev/null || echo "   (note: the server runs while $USER is signed in)"

say "6/6 Check"
for _ in $(seq 1 30); do
  if velo --api_config "$LIVE/api.config.yaml" query --format jsonl \
       "SELECT Hostname, Architecture FROM info()" >/dev/null 2>&1; then
    echo "   The server answers. Computers connect to https://$IP:$PORT/"
    break
  fi
  sleep 1
done
velo --api_config "$LIVE/api.config.yaml" query --format jsonl \
  "SELECT name FROM artifact_definitions(names='Custom.PocketResponder.EventLogs')" | grep -q EventLogs \
  || { echo "The server is not answering or the artifact did not load. See $LIVE/logs/" >&2; exit 1; }

echo
echo "Client installer: $LIVE/share/pocket-responder-client.msi"
grep pocket-responder-client.msi "$LIVE/share/SHA256SUMS"

if [ "${1:-}" = "--share" ]; then
  say "Serving the installer at http://$IP:8088/ for 30 minutes (Ctrl+C to stop sooner)"
  timeout 1800 python3 -m http.server 8088 --bind "$IP" --directory "$LIVE/share" || true
fi
