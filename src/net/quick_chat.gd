class_name QuickChat
extends RefCounted
## The quick-chat lines (US-30.5). A line travels as its number; there is no free text.

const LINES: PackedStringArray = [
	"Hi!", "Ready!", "Wait for me", "Swap teams?", "Nice one!", "Oops", "Follow me", "Need help here", "One more!", "Good game",
]
## Least time between two lines from one player, s.
const REST := 1.0


static func line(i: int) -> String:
	return LINES[i] if i >= 0 and i < LINES.size() else ""
