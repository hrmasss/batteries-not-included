#!/usr/bin/env bash
# An Android emulator joins a game hosted on this machine: starts a desktop host, boots the
# emulator, installs the APK, and through real taps opens Join game, types nothing (the address
# is the last one used) and joins. Plays the match to its results and into the rematch. Saves
# screenshots, a recording, both logs, and what Android says about the Wi-Fi locks.
#
# Usage: tools/android-lan.sh <apk> <out_dir>
# Env: ANDROID_HOME (~/Android/Sdk), AVD (bni), PORT (5564), GPU (host; needs DISPLAY),
#      EMULATOR_LOCK (a file to flock while the emulator runs), MATCH (match seconds, 60),
#      GODOT (godot).
# The emulator reaches this machine as 10.0.2.2. Its own network hides it from the host, so
# broadcasts and hosting on the emulator are not tested here. Tap positions are for a
# 2400 x 1080 screen (the pixel_6 AVD) in landscape.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -n "${EMULATOR_LOCK:-}" ] && [ -z "${_BNI_LOCKED:-}" ]; then
  export _BNI_LOCKED=1
  "${ANDROID_HOME:-$HOME/Android/Sdk}/platform-tools/adb" start-server >/dev/null 2>&1 || true
  exec flock -o -w 1800 "$EMULATOR_LOCK" "$0" "$@"
fi
APK="$1"; OUT="$2"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
AVD="${AVD:-bni}"; PORT="${PORT:-5564}"; GPU="${GPU:-host}"; MATCH="${MATCH:-60}"; GODOT="${GODOT:-godot}"
SERIAL="emulator-$PORT"
ADB=("$ANDROID_HOME/platform-tools/adb" -s "$SERIAL")
BT="$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -n1)"
PKG="$("$BT/aapt2" dump packagename "$APK")"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
log() { echo "[$(date -u +%H:%M:%S)] $*"; }

emu=("$ANDROID_HOME/emulator/emulator" -avd "$AVD" -port "$PORT" -no-window -no-audio
  -no-boot-anim -no-snapshot -gpu "$GPU" -accel on -memory 2048)
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
  "${emu[@]}" >"$OUT/emulator.log" 2>&1 &
else
  sg kvm -c "$(printf '%q ' "${emu[@]}")" >"$OUT/emulator.log" 2>&1 &
fi
EMU_PID=$!
HOST_PID=""
stop_all() {
  [ -n "$HOST_PID" ] && kill "$HOST_PID" 2>/dev/null || true
  "${ADB[@]}" emu kill >/dev/null 2>&1 || true
  for _ in $(seq 1 20); do kill -0 "$EMU_PID" 2>/dev/null || return 0; sleep 1; done
  kill "$EMU_PID" 2>/dev/null || true
}
trap stop_all EXIT

start=$(date +%s)
timeout 300 "${ADB[@]}" wait-for-device
until [ "$("${ADB[@]}" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ]; do
  sleep 3
  if [ $(( $(date +%s) - start )) -gt 420 ]; then log "boot timed out"; exit 1; fi
done
log "booted in $(( $(date +%s) - start )) s"
"${ADB[@]}" shell settings put system accelerometer_rotation 0 >/dev/null 2>&1 || true
"${ADB[@]}" shell settings put system user_rotation 1 >/dev/null 2>&1 || true
# Let the screen turn before the game starts: the engine does not survive a relaunch.
for _ in $(seq 1 15); do
  "${ADB[@]}" shell dumpsys window displays 2>/dev/null | grep -q "mCurrentRotation=ROTATION_90\|cur=2400x1080" && break
  sleep 1
done
sleep 2
"${ADB[@]}" shell input keyevent KEYCODE_WAKEUP >/dev/null 2>&1 || true
"${ADB[@]}" shell wm dismiss-keyguard >/dev/null 2>&1 || true
"${ADB[@]}" shell settings put secure immersive_mode_confirmations confirmed >/dev/null 2>&1 || true
for try in 1 2 3; do
  "${ADB[@]}" install -r -g "$APK" >"$OUT/install.log" 2>&1 && break
  log "install try $try failed: $(tail -n1 "$OUT/install.log")"
  [ "$try" = 3 ] && exit 1
  sleep 15
done

"$GODOT" --headless --path . res://tools/net/lan_copy.tscn -- --role host --name Desktop --players 2 \
  --length "$MATCH" --matches 2 --tail 25 >"$OUT/host.log" 2>&1 &
HOST_PID=$!
for _ in $(seq 1 40); do grep -q '"ev":"hosting"' "$OUT/host.log" && break; sleep 0.5; done
GAME_PORT="$(sed -n 's/.*"ev":"hosting","port":\([0-9]*\).*/\1/p' "$OUT/host.log" | head -n1)"
log "desktop host on port $GAME_PORT"

printf '[app]\n\nlessons_offered=true\nlast_address="10.0.2.2:%s"\n\n[me]\n\ntoy="robot"\nname="Phone"\n\n[debug]\n\nautoplay=true\n' "$GAME_PORT" \
  | "${ADB[@]}" shell "run-as $PKG sh -c 'mkdir -p files && cat > files/app.cfg'"
"${ADB[@]}" logcat -c
ACTIVITY="$("${ADB[@]}" shell cmd package resolve-activity --brief "$PKG" | tr -d '\r' | tail -n1)"
"${ADB[@]}" shell screenrecord --time-limit 180 --size 1280x576 /sdcard/lan.mp4 >"$OUT/screenrecord.log" 2>&1 &
REC_PID=$!
"${ADB[@]}" shell am start -W -n "$ACTIVITY" >"$OUT/launch.log" 2>&1
shot() { "${ADB[@]}" exec-out screencap -p >"$OUT/$1.png"; log "screenshot $1"; }
tap() { "${ADB[@]}" shell input tap "$1" "$2"; log "tap $3"; }
host_says() { # wait for an event in the host's log, up to $2 s
  local until=$(( $(date +%s) + $2 ))
  while [ "$(date +%s)" -lt "$until" ]; do
    grep -q "$1" "$OUT/host.log" && return 0
    sleep 1
  done
  return 1
}
sleep 10
shot 01-main-menu
tap 1371 594 "Join game"
sleep 4
shot 02-join
"${ADB[@]}" shell dumpsys wifi 2>/dev/null | grep -iE "multicast|bni-lan|GodotMulticast" >"$OUT/wifi-locks-looking.txt" || true
tap 1704 867 "Join address"
sleep 4
shot 03-lobby
host_says '"ev":"live","match":1,"players":2' 40 && log "both in the match" || log "no match with two players"
"${ADB[@]}" shell dumpsys wifi 2>/dev/null | grep -iE "bni-lan|low.latency" >"$OUT/wifi-locks-playing.txt" || true
sleep 12
shot 04-match
host_says '"ev":"result"' $(( MATCH * 3 )) && log "match over" || log "no result"
sleep 1
shot 05-results
host_says '"ev":"live","match":2,"players":2' 60 && log "both in the rematch" || log "no rematch"
sleep 8
shot 06-rematch
"${ADB[@]}" shell pkill -INT screenrecord >/dev/null 2>&1 || true
wait "$REC_PID" 2>/dev/null || true
sleep 2
"${ADB[@]}" pull /sdcard/lan.mp4 "$OUT/lan.mp4" >/dev/null 2>&1 && log "recording lan.mp4" || log "no recording"
"${ADB[@]}" logcat -d >"$OUT/logcat.txt" 2>&1 || true
grep -E 'bni: |SCRIPT ERROR' "$OUT/logcat.txt" | sed 's/^.*godot *: //' | head -20 || true
grep '"ev":"live"\|"ev":"result"\|"ev":"closed"' "$OUT/host.log" | cut -c1-300
