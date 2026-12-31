# Sound

Every sound and both tunes are made in code by `art/sound/` and shipped as files. Specs: US-27, US-03.5, US-06.6,
US-15.1, US-15.4, US-42.1.

| Piece | File | What it does |
|---|---|---|
| Sound engine | `art/sound/synth.py` | Struck things, springs, squeaks, corks, goo, voices, rooms. No recordings |
| The sounds | `art/sound/guns.py`, `toys.py`, `world.py`, `ui.py`, `music.py` | One function per sound |
| Export | `art/sound/ship.py` | Writes `assets/audio/`; `--sheet out.png` draws every sound's shape and pitch |
| Names and families | `src/audio/sound_bank.gd`, `assets/audio/sounds.json` | Finds a sound's files; how loud, how far, how many at once; what terrain is made of |
| Voices | `src/audio/sound_pool.gd` | A fixed number of players; the least important one gives way |
| The match | `src/audio/match_sounds.gd` | Turns the match's events and the toys' movement into sounds, left and right by position |
| Tunes | `src/audio/music_box.gd` | One looping tune, fades, quieter under the pause menu and the results |
| Mixer | `src/audio/audio_buses.gd` | Master over Music, Effects and Voice, with a limiter |

`PlayerHud` owns the `MatchSounds`, so bootcamp, lessons and LAN matches sound the same.

## Add a sound

| New | Files it needs |
|---|---|
| Gun | `fire_<id>` (or `_1`, `_2`... to vary it), `reload_<id>`, `empty_<id>`: a row each in `guns.py` |
| Toy | `pop_<toy>`, `hit_<toy>_1`..., `voice_<toy>_hurt`, `voice_<toy>_cheer`: rows in `toys.py` |
| Surface | `step_<name>_1`..., `land_<name>`, and the terrain pieces it covers in `sounds.json` |

No code changes: names decide. A reload is as long as the gun's `reload` in `weapons.cfg`; run `ship.py reload_` after
changing one (a test compares them). A map's terrain shapes are named after their kit piece, and that name picks the
step sound.

```sh
cd art/sound
uv run --no-project --python 3.12 --with numpy --with scipy python ship.py          # all of them, about 20 s; needs ffmpeg
uv run ... python ship.py fire_uzi pop_                                              # only names that start so
tools/app_shot.sh tools/shot/plans/sounds.json out/ --movie                          # a bot match recorded with its sound, and a count of what was heard
```

The files are 7.6 MB in the repository; Godot packs the effects to 1.6 MB for the phone.
