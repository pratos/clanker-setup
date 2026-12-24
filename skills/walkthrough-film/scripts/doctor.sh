#!/bin/bash
# doctor.sh: say what this machine has and lacks for a film, before any work starts. Exits 1 if a film cannot be built.
S=$(cd "$(dirname "$0")" && pwd); bad=0; soft=0
ok(){ echo "ok    $1"; }; no(){ echo "MISSING  $1"; echo "      $2"; bad=1; }; warn(){ echo "absent   $1"; echo "      $2"; soft=1; }
command -v python3 >/dev/null && ok "python3" || no "python3" "install Python 3"
command -v node >/dev/null && ok "node" || no "node" "install Node 20 or later"
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null && ok "ffmpeg and ffprobe" || no "ffmpeg" "install ffmpeg (it brings ffprobe)"
H=$(bash "$S/hf.sh" --where 2>/dev/null) && ok "HyperFrames CLI: $H" || no "HyperFrames skill" "install the hyperframes skill beside this one, or set HF"
C=${CARAMEL:-$HOME/personal/nyi/caramel-2}
[ -x "$C/.venv/bin/python" ] && ok "voice: $C" || warn "local voice (Caramel-2)" "set CARAMEL=/path/to/caramel-2. Without it, build on estimated timing and tell the person there is no narration yet"
command -v whisper-cli >/dev/null && ok "whisper-cli" || warn "whisper-cli" "needed to score takes and check the finished file"
M=${WHISPER_MODEL:-$HOME/.cache/hyperframes/whisper/models/ggml-small.en.bin}
[ -f "$M" ] && ok "whisper model" || warn "whisper model" "set WHISPER_MODEL, or let HyperFrames fetch ggml-small.en.bin"
[ $bad = 1 ] && { echo "A film cannot be built here yet."; exit 1; }
[ $soft = 1 ] && echo "Scenes can be built and rendered; voice or the file check will be skipped." || echo "Everything is here."
