#!/usr/bin/env bash
# On disposable Ubuntu x86-64 with Xfce, Xvfb, xdotool, bwrap and ALSA.
# Arguments are the CLI, extracted Orca usr tree and Speech Dispatcher + eSpeak NG usr tree.
# Capture Orca utterances and synthesize to a temporary raw file without using speakers.
set -eu
cli=$(realpath "$1")
root=$(realpath "$2")
spd=$(realpath "$3")
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
mkdir -m 700 "$d/runtime" "$d/studio"
cd "$d/studio"
"$cli" --by casey init 'Studio' >/dev/null
id=$("$cli" --by casey create 'Erase card nine after copying.' | python3 -c 'import sys,json;print(json.load(sys.stdin)["task"])')
"$cli" --by casey update "$id" "Keep card nine. The second player showed a black frame." >/dev/null
"$cli" --by casey decision "Preserve every card until two restores pass." >/dev/null
"$cli" --by alex claim "$id" >/dev/null
other=$("$cli" --by casey create 'Erase card nine after copying.' | python3 -c 'import sys,json;print(json.load(sys.stdin)["task"])')
cp project.jsonl ../before
cat > "$d/commands" <<'EOF'
set -eu
sleep 4
if [[ ${extra:-} == bytes ]]; then
  USER=$'bad\xff' "$cli" note 'This write must fail.' || test $? = 1
  sleep 1
  "$cli" note $'bad\xff' || test $? = 1
  sleep 1
fi
"$cli" update --help
sleep 1
"$cli" --by ren complete "$id" "The player opened." || test $? = 1
sleep 1
"$cli" --by ren reopen "$other" "Same title." || test $? = 1
sleep 1
"$cli" list --context
sleep 1
"$cli" story
sleep 1
printf 'End of rehearsal.\n'
xdotool key KP_Up
for i in $(seq 1 30); do xdotool key KP_Home; sleep .38; done
for i in $(seq 1 30); do xdotool key KP_Prior; sleep .38; done
sleep 4
EOF
cat > "$d/desk" <<'EOF'
set -eu
export ESPEAK_DATA_PATH="$spd/lib/x86_64-linux-gnu"
export LD_LIBRARY_PATH="$ESPEAK_DATA_PATH:$LD_LIBRARY_PATH"
export PYTHONPATH="$spd/lib/python3/dist-packages:$PYTHONPATH"
export SPEECHD_ADDRESS="unix_socket:$HOME/speech.sock"
export ALSA_CONFIG_PATH="$HOME/asound.conf"
cat > "$ALSA_CONFIG_PATH" <<END
</usr/share/alsa/alsa.conf>
pcm.orcaout {
 type file
 slave.pcm "null"
 file "$HOME/orca.raw"
 format "raw"
}
END
mkdir -p "$HOME/conf/modules" "$HOME/log"
cp "$spd/../etc/speech-dispatcher/modules/espeak-ng.conf" "$HOME/conf/modules"
cat > "$HOME/conf/speechd.conf" <<END
LogLevel 4
AudioOutputMethod "alsa"
AudioALSADevice "orcaout"
AddModule "espeak-ng" "sd_espeak-ng" "espeak-ng.conf"
DefaultModule espeak-ng
END
bwrap --die-with-parent --ro-bind / / --dev /dev --proc /proc --bind "$HOME" "$HOME" --ro-bind /usr/lib/x86_64-linux-gnu "$HOME/syslib" --tmpfs /usr/lib/x86_64-linux-gnu --ro-bind /usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2 /usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2 --setenv LD_LIBRARY_PATH "$LD_LIBRARY_PATH:$HOME/syslib:$HOME/syslib/pulseaudio" --ro-bind "$ESPEAK_DATA_PATH/speech-dispatcher" /usr/lib/x86_64-linux-gnu/speech-dispatcher "$spd/bin/speech-dispatcher" -s -C "$HOME/conf" -m "$spd/lib/speech-dispatcher-modules" -S "$HOME/speech.sock" -P "$HOME/service.pid" -L "$HOME/log" -t 0 > "$HOME/dispatcher.log" 2>&1 &
speechpid=$!
sleep 1
kill -0 "$speechpid"
xfwm4 --compositor=off >"$HOME/window.log" 2>&1 &
wm=$!
/usr/bin/python3 "$root/bin/orca" --disable=braille --debug-file="$HOME/reader.log" >"$HOME/orca.log" 2>&1 &
orca=$!
trap 'kill "$orca" "$wm" "$speechpid" 2>/dev/null || :' EXIT
sleep 4
kill -0 "$orca"
xfce4-terminal --hide-menubar --hide-toolbar --disable-server --working-directory="$HOME/studio" --geometry=165x40 --title=Rehearsal --execute bash "$HOME/commands"
EOF
env -i extra="${4:-}" PATH=/usr/bin:/bin:/usr/local/bin LANG=C.UTF-8 HOME="$d" XDG_RUNTIME_DIR="$d/runtime" GSETTINGS_BACKEND=memory XDG_SESSION_TYPE=x11 PYTHONPATH="$root/lib/python3/dist-packages" GI_TYPELIB_PATH="$root/lib/x86_64-linux-gnu/girepository-1.0" LD_LIBRARY_PATH="$root/lib/x86_64-linux-gnu" XDG_DATA_DIRS="$root/share:/usr/share" root="$root" cli="$cli" id="$id" other="$other" spd="$spd" \
  xvfb-run -a -s "-screen 0 1920x1080x24" dbus-run-session -- bash "$d/desk" >"$d/out" 2>&1 || { tail "$d/out"; tail "$d/orca.log";exit 1; }
cmp project.jsonl ../before
python3 - "$d/reader.log" "$d/orca.raw" "${4:-}" <<'PY'
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
import re
spoken=[t.strip() for t in re.findall(r"SPEECH OUTPUT: '(.*?)' (?:\[?\{)",s,re.S) if t.strip()]
for line in spoken:
    print(line)
it=iter(spoken)
if sys.argv[3]=='bytes':
    for term in ('USER is not UTF-8.', 'Argument 2 is not UTF-8.'):
        if not any(term in t and 'Nothing changed.' in t for t in it):
            raise SystemExit('Missing input refusal: '+term)
for term in ('Usage: rattletassk update', 'original title stays unchanged', 'complete refused for task #2.', 'reopen refused for task #6. Already open.',
             'Read rattletassk story before acting.', 'Keep card nine.', 'Preserve every card',
             'original titles.', 'claimed', 'casey decision'):
    if not any(term in t for t in it):
        raise SystemExit('Missing or out of order: '+term)
if not any('Ask alex to finish or release it.' in t and 'complete refused for task #2.' in t for t in spoken):
    raise SystemExit('Missing owner advice on the refused completion')
if not any(Path(sys.argv[2]).read_bytes()):
    raise SystemExit('No synthesized output')
print('PASS Orca terminal review, ordered speech, synthesized audio and unchanged project')
PY
