#!/usr/bin/env bash
# Use an isolated Linux test host. No existing desktop or profile is used.
set -eu
site=$(realpath "$1")
root=$(realpath "$2")
test -f "$site/sessions/index.html"
test -f "$root/bin/orca"
PYTHONPATH=$root/lib/python3/dist-packages
GI_TYPELIB_PATH=$root/lib/x86_64-linux-gnu/girepository-1.0
LD_LIBRARY_PATH=$root/lib/x86_64-linux-gnu
XDG_DATA_DIRS=$root/share:/usr/share
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
mkdir -m 700 "$d/runtime" "$d/site"
for name in index.html sessions benchmarks manual.css operations.svg; do
  if [[ -d $site/$name ]]; then
    mkdir "$d/site/$name"
    cp "$site/$name/index.html" "$d/site/$name/"
  else
    cp "$site/$name" "$d/site/"
  fi
done
site=$d/site
cat > "$d/check" <<'EOF'
set -eu
cd "$HOME"
xfwm4 --compositor=off >window.log 2>&1 &
wm=$!
/usr/bin/python3 "$root/bin/orca" --disable=braille --debug-file="$HOME/reader.log" >orca.log 2>&1 &
orca=$!
sleep 3
if ! kill -0 "$orca" 2>/dev/null;then tail -12 orca.log; tail -4 reader.log;exit 1; fi
/usr/bin/python3 -u -m http.server 0 --bind 127.0.0.1 --directory "$site" >server.log 2>&1 &
server=$!
sleep .4
port=$(head -1 server.log | cut -d' ' -f6)
google-chrome --user-data-dir="$HOME/profile" --no-first-run --no-default-browser-check --proxy-server=127.0.0.1:1 --proxy-bypass-list=127.0.0.1 --disable-sync --disable-background-networking --force-renderer-accessibility --disable-gpu --disable-dev-shm-usage "http://127.0.0.1:$port/sessions/" >chrome.log 2>&1 &
chrome=$!
trap 'kill "$server" "$chrome" "$orca" "$wm" 2>/dev/null || :; wait "$chrome" 2>/dev/null || :' EXIT
sleep 4
if ! kill -0 "$chrome" 2>/dev/null;then tail -6 chrome.log;exit 1;fi
xdotool getactivewindow getwindowname
cat > focus.py <<'PY'
import sys
import pyatspi as a
def focus(obj):
 try:
  if obj.getState().contains(a.STATE_FOCUSED) and obj.getRole()==a.ROLE_LINK:
   print(obj.name,flush=True)
   sys.exit(0)
  for child in obj:
   focus(child)
 except Exception:
  pass
focus(a.Registry.getDesktop(0))
PY
read_page() {
 xdotool key ctrl+Home; sleep .5; xdotool key KP_Add; sleep 3
}
follow_link() {
 xdotool key ctrl+Home; sleep 1
 for n in $(seq 1 12); do
   xdotool key Tab; sleep .4
   name=$(timeout 5 /usr/bin/python3 focus.py 2>/dev/null || :)
   if [ "$name" = "$1" ]; then
     echo "Focused $name"
     xdotool key Return; sleep 2
     xdotool getactivewindow getwindowname
     return
   fi
 done
 echo "Missed $1 by keyboard" >&2
 exit 1
}
read_page
follow_link 'Benchmarks'
read_page
follow_link 'Start here'
read_page


EOF
env -i PATH=/usr/bin:/bin:/usr/local/bin LANG=C.UTF-8 HOME="$d" XDG_RUNTIME_DIR="$d/runtime" GSETTINGS_BACKEND=memory XDG_SESSION_TYPE=x11 PYTHONPATH="$PYTHONPATH" GI_TYPELIB_PATH="$GI_TYPELIB_PATH" LD_LIBRARY_PATH="$LD_LIBRARY_PATH" XDG_DATA_DIRS="$XDG_DATA_DIRS" root="$root" site="$site" SPEECHD_ADDRESS="unix_socket:$d/silent.sock" \
  xvfb-run -a dbus-run-session -- bash "$d/check" >"$d/out" 2>&1 || {
  tail -15 "$d/out" >&2
  exit 1
}
python3 - "$d/reader.log" <<'PY'
import sys
from pathlib import Path
speech=[line.split("SPEECH OUTPUT: ",1)[1] for line in Path(sys.argv[1]).read_text().splitlines() if "SPEECH OUTPUT: " in line]
items=iter(speech)
for term in ('def decode','Unexpected receipt','Benchmarks link.', 'Rattletassk ms','Backlog.md ms',
             "'total'","'3236.56'","'54884.88'",'Start here link.','photo 183 failed','second copy restores'):
    match=next((line for line in items if term in line),None)
    if match is None:
        sys.exit('Missing or out of order in Orca speech output: '+term)
    print('Orca',match.split(' {',1)[0][:240])
print('PASS Orca keyboard trip and utterance order. Human speech quality remains open.')
PY
