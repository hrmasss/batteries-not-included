# Tuning the feel

For whoever sets the numbers. Specs: US-37, US-43. Settings > Screen > Tuning panel turns it on; players never see it.

| In a bootcamp match | What it does |
|---|---|
| Readouts, top left | Speed, battery, airtime, time since thrust, last hit, frame time |
| Wrench | Opens the panel over the running match |
| `−` `+` or type | Changes one value at once. A value out of range, or out of order with its pair, is refused |
| ‹ group › | Every group of the ruleset, then every weapon |
| Save, Load | `user://rulesets/tuned`, a ruleset directory like `data/rulesets/standard`. Reset goes back to the standard |
| Record, Compare | Records your sticks and buttons, then plays the run on the standard rules (yellow line) and on yours (green line) |
| Drills | Full-up flight, refill, top speeds, stopping, jump height, time to pop per weapon at 150 u. The standard's number in brackets where it differs |
| Marks | Hitboxes, bullet and rocket paths, blast reach, the held gun's range |

A restart keeps the tuning. LAN matches always run the host's standard rules.

To make a tuning the game's own, copy the changed lines into `data/rulesets/standard/*.cfg` and run the tests.

Code: `src/rules/ruleset_tuner.gd`, `src/sim/input_take.gd`, `src/sim/drills.gd`, `src/app/tuning_panel.gd`, `src/view/debug_marks.gd`.
Pictures: `tools/app_shot.sh tools/shot/plans/tuning.json out/`.
