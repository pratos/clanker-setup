#!/bin/bash
# hf.sh [args…]: run the HyperFrames CLI. Finds it beside this skill, then in each agent's skill folder. HF=path overrides.
set -euo pipefail
find_hf(){
  [ -n "${HF:-}" ] && [ -f "$HF" ] && { echo "$HF"; return; }
  local here; here=$(cd "$(dirname "$0")" && pwd)
  [ -f "$here/hf.path" ] && [ -f "$(cat "$here/hf.path")" ] && { cat "$here/hf.path"; return; }
  for d in "$here/../../hyperframes" "$here/../hyperframes" "$HOME/.claude/skills/hyperframes" "$HOME/.agents/skills/hyperframes" "$HOME/.pi/agent/skills/hyperframes" "${CODEX_HOME:-$HOME/.codex}/skills/hyperframes" "$HOME/.gemini/skills/hyperframes"; do
    [ -f "$d/scripts/plugin-cli.mjs" ] && { echo "$d/scripts/plugin-cli.mjs"; return; }
  done
  echo "HyperFrames skill not found. Install it beside this skill, or set HF=/path/to/plugin-cli.mjs" >&2; exit 1
}
P=$(find_hf); [ "${1:-}" = "--where" ] && { echo "$P"; exit 0; }
exec node "$P" "$@"
