# Batteries Not Included

A 2D jetpack shooter where toys fight on giant household maps. Dual-stick flying, aiming
and shooting. LAN multiplayer for up to 12 players over Wi-Fi or a phone hotspot, no account
needed.

Built with Godot 4.7, typed GDScript, the Compatibility renderer. Android first.

![Six against six in the bedroom](docs/pictures/six-against-six.webp)

**Status:** 0.1.0, not released yet. Six toys, each with six looks, on three maps. Bootcamp: free-for-all or
team deathmatch against 1 to 11 bots, and seven short lessons. LAN play: host, join, lobby and rematch for up
to 12 phones, and the match goes on when the host leaves ([how to host](docs/how-to-host.md)). Next: play it
on real phones ([the free build](docs/free-build.md)).

## Run it

You need [Godot 4.7.2](https://godotengine.org/download/archive/4.7.2-stable/).

```sh
godot --path .            # play
godot --path . --editor   # open the editor
```

| Input | Keyboard and mouse | Gamepad |
|---|---|---|
| Move stick: walk, jump (up), crouch (down), fly (keep pushing) | WASD or arrows | Left stick |
| Aim | Mouse | Right stick |
| Fire | Left mouse button | Right trigger |
| Grenade, melee, reload | G, F, R | LB, B, X |
| Switch weapon, pick up, zoom, grenade type | Q, E, Z, X | Y, A, right stick click, D-pad down |
| Debug overlay, hitboxes, respawn | F1, F2, F5 | Back (respawn) |
| Spawn a dummy target: enemy, teammate | F6, F7 | |

Jump, keep pushing up, and the jetpack takes over half a second later. Then the toy flies
wherever the stick points. The battery drains faster pointing up and refills a second after
you stop.

## Test

```sh
GODOT=/path/to/godot tools/test.sh                    # every test, headless
GODOT=/path/to/godot tools/test.sh -gselect=test_us02 # one file
GODOT=/path/to/godot tools/test-parts.sh 3           # every test, three parts side by side
```

Tests use [GUT](https://github.com/bitwes/Gut) (vendored in `addons/gut`). Test names carry
the criterion they prove (`test_us02_8_full_up_flight_time` proves US-02.8). CI runs the same
script on every push and pull request.

## Screenshots and clips

```sh
GODOT=/path/to/godot tools/shot.sh tools/shot/runs/foundation.json out/ --movie
```

Plays a scripted run (`tools/shot/runs/*.json`) under a virtual display, saves a PNG at each
named moment and, with `--movie`, an mp4 of the run. Needs `xvfb-run` and `ffmpeg`.

## Android

```sh
GODOT=/path/to/godot tools/build-android.sh       # debug APK in build/android/
DISPLAY=:99 tools/android-run.sh                  # run it in an emulator, save proof
```

Needs the export templates, the Android SDK and a JDK 17. See [docs/android.md](docs/android.md).

## Tune

To change numbers while playing, turn on Settings > Screen > Tuning panel ([tuning](docs/tuning.md)).

Every movement and battery number lives in `data/rulesets/standard/`, one file per group, each
value next to its tuning name (`T-1` and so on). Change a value, run the game, feel it. The
game refuses a ruleset with a missing or out-of-range value and names it.

## Layout

| Path | What |
|---|---|
| `src/sim/` | The match server's simulation: rules, toys, the fixed clock, match rules and bots ([match and bots](docs/match-and-bots.md)). Reads no input, draws nothing |
| `src/net/` | LAN play: the match server's network side, each phone's copy, finding games, moving hosts ([how to host](docs/how-to-host.md)) |
| `src/app/`, `src/lessons/` | The app's screens: menu, bootcamp, match, results, lessons, settings |
| `src/view/` | The app: input, drawing, camera, debug overlay |
| `src/art/` | The art in the game: sheets, the six toys and their animation, effects, kit pieces ([art in game](docs/art-in-game.md)) |
| `assets/`, `art/` | The art and the scripts that draw it ([assets](assets/README.md), [art](art/README.md)) |
| `src/rules/` | Ruleset schema, values and loader |
| `src/maps/`, `maps/` | Map node types and the maps ([format](docs/map-format.md)) |
| `data/rulesets/` | Rulesets |
| `tests/` | Headless tests |
| `tools/` | Test, screenshot, map and Android build scripts |
| `platform/android/` | Launcher icon (`art/ui/icon.py` draws it) |
| `docs/` | [Architecture](docs/architecture.md), [how to host](docs/how-to-host.md), [map format](docs/map-format.md), [Android](docs/android.md), [the free build](docs/free-build.md), [tuning](docs/tuning.md), [art in game](docs/art-in-game.md) |

## License

Code is under the GNU General Public License v3.0 or later, see [LICENSE](LICENSE). Art and
sound are under CC BY-SA 4.0. See [CONTRIBUTING](CONTRIBUTING.md).
