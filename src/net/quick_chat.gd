class_name QuickChat
extends RefCounted
## The quick-chat lines (US-30.5), `chat.0` and on in the text file. A line travels as its number, so
## each player reads it in their own language; there is no free text.

const LINES := 10
## Least time between two lines from one player, s.
const REST := 1.0


static func line(i: int) -> String:
	return Say.line("chat." + str(i)) if i >= 0 and i < LINES else ""
