#!/usr/bin/env bash
# Pictures of a map without a match. Usage and options: tools/shot/map_shot.gd
#   tools/map_shot.sh <map> <out dir> [views|marks|heat=<json>|picture=x,y,width] ...
# Needs xvfb-run. GODOT points at Godot 4.7.2 (default: godot).
set -euo pipefail
cd "$(dirname "$0")/.."
timeout 300 xvfb-run -a -s "-screen 0 640x360x24" "${GODOT:-godot}" --path . --rendering-driver opengl3 \
  --resolution 640x360 --audio-driver Dummy -s tools/shot/map_shot.gd -- "$@"
