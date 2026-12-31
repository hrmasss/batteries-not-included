# Android

The Android build: what it targets, how to build it, how to run it in an emulator.

## What the APK is

| Setting | Value | Why |
|---|---|---|
| Min SDK | 29 (Android 10) | NF-3 |
| Target SDK | 36 (Android 16) | What Google Play requires for new apps and updates |
| ABIs | arm64-v8a, and x86_64 in a debug build | Phones, and the emulator |
| Orientation | Landscape, either way up | |
| Package | `io.github.hrmasss.batteriesnotincluded` | Permanent once on the store |
| Native libraries | Stored uncompressed, 16 KB page aligned | Play's page-size rule for apps targeting Android 15+ |
| Permissions | Internet, network and Wi-Fi state, multicast, wake lock, vibrate | LAN play (below); short shakes |

Setting the min SDK needs Godot's Gradle build, so the export uses it. The Gradle project
(`android/`) is installed from the export templates by the build script and is not in git.

The preset is `export_presets.cfg`, preset `Android`. It holds no keystore or password.

## Build

```sh
GODOT=/path/to/godot tools/build-android.sh            # debug APK, build/android/bni-debug.apk
GODOT=/path/to/godot tools/build-android.sh release    # needs the release keystore env, below
```

Needs:

- Godot 4.7.2 and its export templates (Editor > Manage Export Templates, or unzip the `.tpz`
  into `~/.local/share/godot/export_templates/4.7.2.stable/`).
- The Android SDK (`ANDROID_HOME`, default `~/Android/Sdk`) with `platforms;android-36` and
  `build-tools;36.1.0`.
- A JDK 17 with `javac` (`JAVA_HOME`). A Java runtime alone is not enough for Gradle.

A debug build signs with `~/.android/debug.keystore`, made with the standard debug credentials
if missing. A release build reads `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER` and
`_PASSWORD`.

The script refuses an APK that lacks the ruleset files (Godot only packs files it knows as
resources; the `.cfg` rulesets come in through the preset's include filter) or whose native
libraries are not 16 KB aligned.

CI (`.github/workflows/android.yml`) builds the debug APK on every pull request and keeps it as
an artifact for 14 days.

## Run in an emulator

```sh
avdmanager create avd -n bni -k "system-images;android-35;google_apis;x86_64" -d pixel_6
DISPLAY=:99 tools/android-run.sh build/android/bni-debug.apk out/
```

Boots the AVD headless, installs and launches the game, drives the toy with keyboard events,
and saves screenshots, a 20 s screen recording, frame times from SurfaceFlinger and the log.
It stops the emulator at the end. `EMULATOR_LOCK=<file>` holds a lock while the emulator runs,
for machines that share it.

- **GPU.** The default is `-gpu host`, which needs a display; a virtual one under Xvfb works
  with Mesa. SwiftShader (`GPU=swiftshader_indirect`) shows a grey screen: its GLES allows 261
  fragment uniform vectors, fewer than Godot's 2D shader uses.
- **KVM.** A user just added to the `kvm` group keeps the old groups until a new login; the
  script then starts the emulator through `sg kvm`.

## Wi-Fi

None of these permissions asks the player anything.

| Permission | For |
|---|---|
| `INTERNET`, `ACCESS_NETWORK_STATE`, `ACCESS_WIFI_STATE` | Sockets on the local network |
| `CHANGE_WIFI_MULTICAST_STATE` | Lets broadcasts in, to find games. The engine takes the lock when a socket turns broadcasting on (`LanFinder`) |
| `WAKE_LOCK` | The low-latency Wi-Fi lock while in a game (`WifiLock`), so the radio does not nap between packets |

**Before raising the target SDK to 37:** Android 17 then blocks the local network unless the
player allows `ACCESS_LOCAL_NETWORK`. Apps that target 36 keep working without it
([Android's page](https://developer.android.com/privacy-and-security/local-network-permission)).
Ask for it when the player opens Host or Join.

`DISPLAY=:99 tools/android-lan.sh <apk> <out>` hosts a game on this computer and has the emulator
join it by taps, play it and the rematch. It also saves which Wi-Fi locks Android saw. The
emulator sits behind its own network, so hosting on it and being found by broadcast are not
covered. What only phones can show is listed in [how to host](how-to-host.md).

## What the emulator does not prove

- Frame time. The emulator renders on the CPU (Mesa llvmpipe), so its 12 to 25 fps says
  nothing about a phone's GPU. NF-1 needs the reference phone.
- Touch latency (NF-2, US-23.6), heat and battery (NF-5): only a real phone shows them.
- ARM. The emulator runs the x86_64 library; the arm64 one is built and aligned but not run.
- GPU drivers. Real Adreno, Mali and PowerVR drivers have their own limits and bugs.

## Size

NF-4 allows a 67 MB install.

| Release APK, arm64 | Engine library | APK |
|---|---|---|
| Stock Godot 4.7.2 | 71 MB | over the limit by the library alone |
| `tools/build-engine.sh` | 36 MB | 59 MB |

`tools/build-engine.sh` builds the same engine source with the modules the game uses and nothing else: no 3D,
Vulkan, XR, video or web. It takes under 10 minutes on 4 cores and needs NDK 29.0.14206865.
`tools/build-android.sh release` picks the result up from `ENGINE_DIR` and says which engine it used.
A new module in the game (say a video, or a script needing full text shaping such as Arabic) has to be added to
`KEEP` in that script.

A release build is for phones only. For the emulator: `tools/build-engine.sh x86_64`, then
`ABIS=x86_64 tools/build-android.sh release out.apk`.

## Speed

6 v 6 with bots, all six toys, 2027-01-01 (`"perf": true` in a `tools/shot/plans/` plan; `tools/sim/step_cost.gd`):

| Map | Rules and 12 bots, per tick | Worst tick | Draw calls, worst | Video memory | Memory |
|---|---|---|---|---|---|
| Bedroom | 0.57 ms | 2.1 ms | 174 | 71 MB | 102 MB |
| Kitchen | 0.56 ms | 2.1 ms | 173 | 54 MB | 90 MB |
| Backyard | 0.67 ms | 3.1 ms | 142 | 60 MB | 96 MB |

Measured on a desktop Xeon core. A frame has 16.7 ms, and a phone core may be four times slower, so the rules
should fit. Frames per second, heat and touch delay are not in this table: the pictures were drawn in software,
which says nothing about a phone's graphics chip.
