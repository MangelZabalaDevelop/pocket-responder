#!/usr/bin/env bash
# Pocket Responder installer for Ubuntu 24.04 (Dell Pro Precision with GB10, aarch64) and Linux RTX workstations (x86_64).
# Safe to run again: every step checks what is already there.
#
#   ./install.sh              everything (system packages, Python env, Hayabusa, APT29 dataset, skills)
#   ./install.sh --no-apt     skip the apt step (no sudo)
set -euo pipefail

ROOT="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
cd "$ROOT"
HAYABUSA_VERSION="4.5.1"
DATASET_URL="https://raw.githubusercontent.com/OTRF/Security-Datasets/master/datasets/compound/apt29/day1/apt29_evals_day1_manual.zip"
DATASET_SHA256="98a073140860560d70080ace9142961be4f64b4862bae892d62d0f254d0fdbe5"
DATASET_JSON="apt29_evals_day1_manual_2020-05-01225525.json"

green() { printf '\033[1;32m%s\033[0m\n' "$*"; }
step()  { printf '\n\033[1;32m==>\033[0m \033[1m%s\033[0m\n' "$*"; }

case "$(uname -m)" in
  aarch64|arm64) HB_ASSET="hayabusa-${HAYABUSA_VERSION}-lin-aarch64-gnu" ;;
  x86_64)        HB_ASSET="hayabusa-${HAYABUSA_VERSION}-lin-x64-gnu" ;;
  *) echo "Unsupported CPU $(uname -m)"; exit 1 ;;
esac

if [[ "${1:-}" != "--no-apt" ]]; then
  step "1/6  System packages (python venv, PDF renderer, fonts)"
  sudo apt-get update -qq
  sudo apt-get install -y -qq python3-venv python3-reportlab python3-cairo fonts-liberation fonts-dejavu-core \
       unzip curl ca-certificates
fi

step "2/6  Python environment (.venv)"
[[ -x .venv/bin/python ]] || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt

step "3/6  Hayabusa ${HAYABUSA_VERSION} (Sigma detection engine, runs offline)"
if [[ ! -x tools/hayabusa/hayabusa ]]; then
  mkdir -p tools/hayabusa
  tmp="$(mktemp -d)"
  curl -fsSL -o "$tmp/hb.zip" \
    "https://github.com/Yamato-Security/hayabusa/releases/download/v${HAYABUSA_VERSION}/${HB_ASSET}.zip"
  unzip -q "$tmp/hb.zip" -d tools/hayabusa
  chmod +x "tools/hayabusa/${HB_ASSET}"
  ln -sf "${HB_ASSET}" tools/hayabusa/hayabusa
  rm -rf "$tmp"
fi
tools/hayabusa/hayabusa help >/dev/null 2>&1 || true
green "    hayabusa ready: $(readlink -f tools/hayabusa/hayabusa)"

step "4/6  Recorded attack for the demo (OTRF Security-Datasets, APT29 evaluation, day 1)"
mkdir -p datasets/apt29
if [[ ! -f "datasets/apt29/${DATASET_JSON}" ]]; then
  curl -fsSL -o datasets/apt29/apt29_evals_day1_manual.zip "$DATASET_URL"
  echo "${DATASET_SHA256}  datasets/apt29/apt29_evals_day1_manual.zip" | sha256sum -c -
  unzip -q -o datasets/apt29/apt29_evals_day1_manual.zip -d datasets/apt29
fi
green "    dataset ready: $(du -h "datasets/apt29/${DATASET_JSON}" | cut -f1)"
{ echo "# Installed $(date -u +%F)"; echo "hayabusa v${HAYABUSA_VERSION} ${HB_ASSET}";
  echo "dataset OTRF APT29 day1 manual"; } > tools/VERSIONS.txt

step "5/6  Skills for Perplexity Portable Computer"
mkdir -p dist
.venv/bin/python scripts/build_plugin.py
installed=0
for d in "$HOME"/.pplx/users/*/skills/user; do
  [[ -d "$d" ]] || continue
  for s in skill/*/; do
    mkdir -p "$d/$(basename "$s")" && cp -r "$s". "$d/$(basename "$s")/"
  done
  installed=1
done
if [[ $installed == 1 ]]; then green "    8 skills copied into Perplexity"; else
  echo "    Perplexity profile not found yet. Open Perplexity once and run this again,"
  echo "    or upload dist/pocket-responder-plugin.zip in Perplexity > Plugins > Add custom > Upload."
fi

step "6/6  Self-test (no AI model needed): replay the attack through every tool"
POCKET_HOME="$ROOT" POCKET_WARROOM_OPEN=0 .venv/bin/python tests/smoke_client.py --quiet

cat <<EOF

$(green "Pocket Responder is installed.")

Last step, in the Perplexity app (one time):
  Settings > MCP servers > Add server > Local (stdio)
    Name:     responder
    Command:  $ROOT/bin/pocket-responder-mcp
    Approval: Auto (all tools are read-only or write only to the case folder)

Then start a Computer task with the local model (PPLX 27B) and paste the prompt from README.md ("Run the demo").
EOF
