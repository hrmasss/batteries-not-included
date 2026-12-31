class_name NetProtocol
extends RefCounted
## What two copies of the game must agree on to play together: the protocol version, the
## ports and the message kinds (03_architecture A7, NF-14). Bump VERSION on any change to what
## is sent or how the rules step; two different versions refuse each other and say who updates.

const VERSION := 1

## The game's port, and how many above it are tried when it is taken.
const PORT := 27620
const PORT_TRIES := 16
## Where hosts answer "who is there?". Several hosts on one machine take the next ones up.
const FIND_PORT := 27640
const FIND_PORTS := 16

## ENet channels: orders in sequence, the match's fast traffic, and the big state copies.
enum Channel { CONTROL, FAST, STATE }
const CHANNELS := 3

## The match's shape in ticks (SimClock.TICK_RATE a second): a snapshot every SNAPSHOT_EVERY,
## inputs as often, a full copy of the match every STATE_EVERY (rule A5).
const SNAPSHOT_EVERY := 2
const INPUT_EVERY := 2
const STATE_EVERY := 30
## Inputs repeated in each packet at most, so a lost packet costs nothing.
const INPUT_REPEAT := 24

## The first byte of every message.
enum Msg {
	HELLO = 1, ## joiner to host: version, name, id, ruleset it has
	WELCOME, ## host to joiner: your player id, the ruleset, the lobby
	REFUSED, ## host to joiner: why not
	LOBBY, ## host to all: players, rules, phase
	COMMAND, ## app to host: switch team, chat, and the host's own buttons
	CHAT, ## host to all or a team: a quick-chat line
	START, ## host to one app: the match to load, with a full copy of it
	READY, ## app to host: the match is loaded
	RESULT, ## host to all: the match is over
	GOODBYE, ## either way: leaving, with a reason
	INPUT, ## app to host: the last inputs
	SNAPSHOT, ## host to one app: what it needs to see
	STATE, ## host to all: the full copy a new host needs
	WAIT, ## a phone that may take over: not hosting yet, hold on
	NOTE, ## host to all: a line for the match log
	HERE, ## either way: nothing to say, still here
}

## Why a host says no, or a game ends for a player.
enum Reason { NONE, VERSION, FULL, IN_RESULTS, KICKED, BAD_HELLO, HOST_LEFT, HOST_ALIVE, RULES, MAP, LOST, NO_ANSWER, IDLE }

## A joiner is told why within these many seconds, or it gives up.
const JOIN_PATIENCE := 6.0
## No word from the host for this long means it is gone (US-31.2 leaves 5 s for everything).
const HOST_SILENCE := 1.8
## Outside a running match the host says it is there this often. These are the packets that may
## get lost: orders wait in line behind a lost one and would look like silence.
const BEAT := 0.1
## How long a phone tries the next host before it goes on to the one after.
const TAKEOVER_TRY := 1.2
## How long a new host waits for the others before play goes on.
const TAKEOVER_WAIT := 1.5
## A phone still on its way to the new host by then, or one whose line just broke, keeps its
## seat and toy this much longer.
const LATE_WAIT := 3.0
## A player who drops keeps their team and score this long (US-32.1).
const SEAT_KEPT := 60.0
## A player silent this long is gone.
const PLAYER_SILENCE := 5.0
## How long the match waits for slow phones to load the map.
const LOAD_PATIENCE := 8.0


static func game_version() -> String:
	return str(ProjectSettings.get_setting("application/config/version", "0.1.0"))


## A control message: its kind, then plain values. No objects can come through.
static func pack(kind: Msg, d: Dictionary = {}) -> PackedByteArray:
	var out := PackedByteArray([kind])
	out.append_array(var_to_bytes(d))
	return out


## The values of a control message, or {} for one that is not what it says.
static func unpack(data: PackedByteArray) -> Dictionary:
	if data.size() < 5:
		return {}
	var v: Variant = bytes_to_var(data.slice(1))
	return v if v is Dictionary else {}


## Says who has to update (US-29.4).
static func version_text(host: int, host_game: String, joiner: int, joiner_game: String) -> String:
	if host > joiner:
		return "The host has a newer game (%s). Update yours (%s) to join." % [host_game, joiner_game]
	return "The host has an older game (%s). The host needs to update to %s." % [host_game, joiner_game]


static func reason_text(reason: int) -> String:
	match reason:
		Reason.FULL:
			return "That game is full."
		Reason.IN_RESULTS:
			return "That match is just ending. Try again in a moment."
		Reason.KICKED:
			return "The host removed you from the game."
		Reason.HOST_LEFT:
			return "The host closed the game."
		Reason.RULES:
			return "The host's rules do not work on this version of the game."
		Reason.MAP:
			return "The host is playing a map this phone does not have."
		Reason.IDLE:
			return "You were away from the controls, so you left the match."
		Reason.LOST:
			return "The connection was lost."
		Reason.NO_ANSWER:
			return "No answer from that address."
	return "Could not join that game."
