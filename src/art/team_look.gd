class_name TeamLook
extends RefCounted
## How a team shows on a toy (US-26.1, US-26.2): the two batteries in the team colour with a
## pattern per team (plain, stripes, dots, chevrons), and a thin outline in the team colour
## around the whole toy. The outline is the toy's own pieces, grown, laid under all of them, so
## it costs no extra pass. Free-for-all toys keep the copper-top batteries and no outline.
##
## Teams here are the combat sim's: 0 is no team, 1 and up are teams. Colours come from
## `TeamPalette` (palette team = combat team - 1, as the HUD maps them), so the toy, its name
## tag and the HUD agree, and the colour-vision palette (US-42.4) reaches the batteries too.

## Pattern over the batteries' wraps: teams differ by shape too (US-26.2). "" is plain.
const PATTERNS: Array[StringName] = [&"", &"stripes", &"dots", &"chevrons"]


static func index(team: int) -> int:
	return -1 if team <= Fighter.NO_TEAM else team - 1


static func has_marks(team: int) -> bool:
	return index(team) >= 0


static func battery_color(team: int) -> Color:
	return TeamPalette.battery_color(index(team)) if has_marks(team) else Color.WHITE


static func outline_color(team: int) -> Color:
	return TeamPalette.outline_color(index(team))


static func pattern(team: int) -> StringName:
	return PATTERNS[index(team) % PATTERNS.size()] if has_marks(team) else &""
