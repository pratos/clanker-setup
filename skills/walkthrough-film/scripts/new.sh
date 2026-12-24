#!/bin/bash
# new.sh DIR: start a film folder. Refuses a folder that already holds one.
set -euo pipefail
S=$(cd "$(dirname "$0")/.." && pwd); D=${1:?usage: new.sh DIR}
[ -e "$D/lines.py" ] && { echo "$D already has a film; nothing changed" >&2; exit 1; }
mkdir -p "$D"/assets/{screens,clips,fonts,vo} "$D/renders"
cp "$S"/template/{lines.py,film.py} "$S"/scripts/{filmkit.py,voice.py,mask.py,verify.py,snap.sh,hf.sh} "$D/"
bash "$S/scripts/hf.sh" --where > "$D/hf.path" 2>/dev/null || rm -f "$D/hf.path"
cp "$S/template/gitignore" "$D/.gitignore"; touch "$D/never.txt"
printf '{"name":"%s","private":true,"type":"module"}\n' "$(basename "$D")" > "$D/package.json"
printf '{"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json","paths":{"blocks":"compositions","components":"compositions/components","assets":"assets"},"media":{"autoProxy":true},"authoringSkill":"hyperframes"}\n' > "$D/hyperframes.json"
echo "Film started in $D. Edit lines.py and film.py."
