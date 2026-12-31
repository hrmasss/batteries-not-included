# How the code is laid out

The specs live in the workspace (`docs/specs/`); this page maps their parts onto folders.

| Folder | Part (03_architecture) | Holds |
|---|---|---|
| `src/rules/` | Ruleset and content | `RulesetSchema` (names, T-IDs, ranges), `Ruleset` (the values), `RulesetLoader` (reads, checks, refuses, saves) |
| `data/rulesets/<id>/` | Ruleset and content | The values: `ruleset.cfg` plus one file per tuning group, T-IDs in comments |
| `src/sim/` | Match server | `MatchSim`, `SimToy`, `ToyMotor` (movement rules), `SimClock` (60 Hz), `InputIntent`, `ScriptedInput`, `Drills` |
| `src/sim/combat/` | Match server | `CombatSim` (fighting rules, one step per tick after movement), `Fighter`, `WeaponItem`, `WeaponTable` and `WeaponDef` (the T-50 rows). See [combat.md](combat.md) |
| `src/sim/match/` | Match server | `MatchConfig`, `Scoreboard`, `MatchRules`, `MatchRunner`: a match from start to results. See [match-and-bots.md](match-and-bots.md) |
| `src/sim/bots/` | Match server | `Bot`, `BotSkills`, `NavGrid`: bots that drive the same intent as players |
| `src/net/` | Match server and game app | LAN play: `LanSession` (one phone's side of it all), `LanServer`, `LanClient`, `MatchCopy` (a phone's copy of the match), `NetCodec`, `LanFinder`. See below and [how to host](how-to-host.md) |
| `src/lessons/` | Game app | `LessonRunner`: the lessons' steps and checks |
| `src/app/` | Game app | `App` and its screens: menu, bootcamp, host, join, lobby, match, results, lessons, settings |
| `src/maps/` | Ruleset and content | Map node types: `GameMap`, `Terrain`, `SpawnPoint`, `PickupPoint`, `TeamBase` |
| `maps/` | Ruleset and content | The maps themselves, one folder each |
| `src/view/` | Game app | `GameView` (runs the clock, feeds intents, draws), `ToyView`, `CombatView`, `GameCamera`, `DebugOverlay`, input sources |
| `src/art/` | Game app | `ArtAtlas` and `ArtLibrary` (sheets and the art's json), `ToyCast`, `ToyRig` and `ToyAnimator` (the six toys and their looks, posed), `FxField` (effects), `KitProp` and `KitTiles` (map art), `TeamLook`. See [art-in-game.md](art-in-game.md) |
| `src/audio/` | Game app | `MatchSounds`, `SoundPool`, `SoundBank`, `MusicBox`, `AudioBuses`. See [sound.md](sound.md) |
| `src/hud/` | Game app | The match display (`Hud`), what it shows (`HudState`) and the screens' art (`UiSkin`). See [screens.md](screens.md) |
| `src/text/` | Game app | `Say`: every word the game shows, from `data/text/` |
| `tests/` | | GUT tests: `unit/`, `sim/` (criteria with check "Sim"), `combat/` (the same, for fighting), `net/` (check "Net", in virtual time), `view/`, `app/` |
| `tools/` | | Tests, pictures, map and network checks, the Android and engine builds. Not in the app |

## The split (rules A1 to A3)

```
 device input ──> InputSource ──> InputIntent ──┐
 (keys, pad,      (desktop,       one per toy,  │  MatchSim.step()   one fixed tick, 60 Hz
  touch, bot,      scripted,      per tick      ├─────────────────> SimToy state
  network)         touch later)                 │                       │
                                                │                       v
                         SimClock: frames in, whole ticks out      ToyView draws between
                                                                   the last two ticks
```

- **The sim decides; the view draws.** Nothing under `src/sim/`, `src/rules/` or `src/maps/`
  reads device input, knows a view class, or steps from an engine frame callback.
  `tests/unit/test_architecture.gd` checks that.
- **One intent shape.** Keyboard, gamepad, touch, bots, replays and the network all produce
  `InputIntent`. The sim takes `intent.sanitized()`, never raw numbers.
- **Fixed clock.** `SimClock` turns frames of any length into 60 Hz ticks, so a run gives the
  same path at 30, 60 or 120 fps (US-04.2, NF-12). The view draws between the last two tick
  states.
- **Rules are data.** `ToyMotor` reads every number from the `Ruleset`; the only literals it
  holds are 0, 1 and two named solver constants (checked by a test). Add a value: one row in
  `RulesetSchema.FIELDS`, one typed field on `Ruleset`, one line in the group's `.cfg`.
- **Physics.** Collision uses Godot's physics queries (`CharacterBody2D.move_and_collide`)
  against static terrain, stepped by the sim's own clock in two sub-steps per tick, like the
  classic. Contacts bounce and rub by toy × terrain values from `surfaces.cfg`.

## Playing nearby (`src/net/`)

```
 host's phone                                             each friend's phone
 ┌───────────────────────────────┐                        ┌──────────────────────┐
 │ LanServer                     │   inputs, every tick's  │ LanClient            │
 │  MatchRunner + MatchSim       │ <────────────────────── │  MatchCopy:          │
 │  (the same as bootcamp)       │                         │   own toy, predicted │
 │                               │   toys, events, state   │   others, a bit late │
 │                               │ ──────────────────────> │   the state to take  │
 │ LanClient + MatchCopy         │        ENet, UDP        │   over               │
 │  (joins over LocalLink)       │                        └──────────────────────┘
 └───────────────────────────────┘
```

- **One referee.** Only `LanServer`'s match decides. A copy has `CombatSim.authority` off: it
  plays events the server sent and never makes its own. The host's own screen is a copy too, so
  every phone runs the same code.
- **Own toy.** Moves on the next tick. The server's word for that input comes back later; the
  copy replays the inputs since and blends the difference in.
- **Others.** Drawn a little behind the server's word, so a late packet does not show.
- **Hits.** The server rewinds the targets to what the shooter saw, up to `lag_limit` of network
  delay (`network.cfg`), plus the game's own drawing delay.
- **Host gone.** The lobby lists who is next: phones the host could call back first, then by
  connection, then by join order. They call the first one. It builds a server from its own copy,
  holds the match for a moment while the others arrive, and goes on.
- **Trust.** Joiners get the host's ruleset with a fingerprint. Inputs that break the rules are
  ignored and logged. Every phone also checks the host's own toy (`HostWatch`).
- **The search** broadcasts, and slowly asks each address of the network one by one. Slowly
  matters: a burst of unanswered packets fills the socket and stops the app.

## Coordinates

World space is Godot's 2D space: x right, **y down**, 1 pixel = 1 `u`. Stick and intent vectors
are **y up**, as in the specs. `SimToy.position` is the classic's body origin; the feet are
`-body_bottom` (15 u) below it.
