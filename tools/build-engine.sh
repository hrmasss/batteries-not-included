#!/usr/bin/env bash
# Builds a small Godot 4.7.2 for the release APK: the same engine without the parts a 2D game
# never calls (3D, Vulkan, XR, video, web sockets...). The stock library alone is 71 MB.
#
# Usage: tools/build-engine.sh [arm64|x86_64 ...]     default: arm64
#   ENGINE_DIR  where the source and the results go (default: ~/.cache/bni-engine)
#   JOBS        compiler jobs (default: all cores)
#
# Needs git, a JDK 17, the Android SDK (ANDROID_HOME) and scons (or uv, which fetches it). The
# NDK downloads on first use. Result: $ENGINE_DIR/lib/<abi>/libgodot_android.so, picked up by
# `tools/build-android.sh release`.
set -euo pipefail

VERSION=4.7.2-stable
COMMIT=ed1daf0bf001b61586d9930840f2f1394092c079
ENGINE_DIR="${ENGINE_DIR:-$HOME/.cache/bni-engine}"
JOBS="${JOBS:-$(nproc)}"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
SCONS=(scons)
command -v scons >/dev/null || SCONS=(uvx --from scons scons)

# Everything the game needs besides the core: GDScript, the 2D physics server, ENet, fonts,
# WebP pictures, OGG music, and mbedTLS for random ids.
KEEP="enet freetype gdscript godot_physics_2d mbedtls ogg regex text_server_fb vorbis webp"

src="$ENGINE_DIR/src"
if [ ! -d "$src/.git" ]; then
  mkdir -p "$ENGINE_DIR"
  git clone -q --depth 1 -b "$VERSION" https://github.com/godotengine/godot.git "$src"
fi
have="$(git -C "$src" rev-parse HEAD)"
if [ "$have" != "$COMMIT" ]; then
  echo "the source in $src is $have, not $VERSION ($COMMIT)" >&2
  exit 1
fi

modules=()
for m in $KEEP; do modules+=("module_${m}_enabled=yes"); done

for arch in "${@:-arm64}"; do
  case "$arch" in
    arm64) abi=arm64-v8a ;;
    x86_64) abi=x86_64 ;;
    *) echo "unknown architecture $arch" >&2; exit 2 ;;
  esac
  (cd "$src" && "${SCONS[@]}" -j"$JOBS" platform=android target=template_release arch="$arch" \
    generate_android_binaries=no optimize=size lto=none debug_symbols=no \
    disable_3d=yes disable_navigation_2d=yes disable_xr=yes vulkan=no openxr=no \
    accesskit=no minizip=no brotli=no modules_enabled_by_default=no "${modules[@]}")
  built="$(find "$src/platform/android/java/lib/libs/release/$abi" -name 'libgodot_android.so' | head -n1)"
  mkdir -p "$ENGINE_DIR/lib/$abi"
  cp "$built" "$ENGINE_DIR/lib/$abi/libgodot_android.so"
  strip="$(ls -d "$ANDROID_HOME"/ndk/*/toolchains/llvm/prebuilt/*/bin/llvm-strip | sort -V | tail -n1)"
  "$strip" --strip-unneeded "$ENGINE_DIR/lib/$abi/libgodot_android.so"
  echo "engine: $ENGINE_DIR/lib/$abi/libgodot_android.so ($(du -h "$ENGINE_DIR/lib/$abi/libgodot_android.so" | cut -f1))"
done
