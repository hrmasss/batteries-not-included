# Screens

Menus, the match display, results, lessons and settings.

## Art

`art/ui/ship.py` draws everything and writes `assets/ui/`.

| File | What |
|---|---|
| `ui.webp`, `ui.json` | One sheet at 3 px per UI unit, and where each piece is |
| `logo`, `ribbon`, `winged`, `cup`, `badge` | Big pieces, loaded by the screen that shows them |
| `bedroom`, `camp` | The rooms behind the menus and the results |

A UI unit is 1/360 of the screen's height. `UiSkin` draws from the sheet:

| Call | For |
|---|---|
| `UiSkin.frame(item, "frame/gold", rect)` | Buttons, plates and bars that stretch; corners keep their shape |
| `UiSkin.box("panel", margins)` | The same as a style for a Godot control |
| `UiSkin.put(self, "icon/heart", centre, size)` | Icons and round dishes |
| `UiSkin.prop(self, piece, rect)` | A gun or grenade from the match's own art |

`Ui` makes the controls: `action` (a button with an id, words, a colour and an icon), `square`, `title`, `label`, `ink`.
Green starts a match, gold is the main step, blue is the rest, brown goes back.

## Words

Every word is in `data/text/en.json`. `Say.line("menu.play")` reads one; `Say.count("setup.bot_count", 3)` picks one or many.
A new language is a new file with the same keys. The network screens and the toy picker still hold their own words.

## Rules the tests hold

| Rule | Why |
|---|---|
| No letter under 13 units | 2.2 mm on a 5-inch phone |
| Every choice fits its box | |
| `Hud.plates()` clear of the sticks, the buttons and each other, on 16:9, 20:9 and 4:3 | Thumbs |
| Every line the code asks for is in the text file | |
| Clearer colours change every colour that means something | Colour vision |

## Looking at them

`tools/app_shot.sh <plan> <out>` runs a plan and saves pictures; add `--movie` for a clip with sound.

| Plan | Shows |
|---|---|
| `tools/shot/plans/screens.json` | Every menu screen and a lesson |
| `tools/shot/plans/match.json` | A match, the scores, the pause, the results |
| `tools/shot/plans/end.json` | Batteries Included, free-for-all results |
| `tools/shot/plans/host-lobby.json` | Hosting and joining |
| `tools/shot/plans/whole-loop.json` | Menu, match, results, menu |
