extends NetTest
## US-28 to US-30, US-19.4, US-20.4: hosting, joining, the lobby, start and rematch.


func _lobby(n: int, delay: float = 0.0, loss: float = 0.0) -> void:
	room = NetRoom.new(self, rules, delay, loss)
	room.gather(n)


func _client(i: int) -> LanClient:
	return room.phones[i].session.client


func test_us28_3_hosts_joins_and_plays_with_no_internet() -> void:
	_lobby(3, 0.04, 0.05)
	assert_eq(_client(2).lobby.players.size(), 3)
	room.start()
	assert_true(_client(2).is_live(), "playing")


func test_us29_4_another_version_is_told_who_updates() -> void:
	assert_string_contains(NetProtocol.version_text(3, "0.3", 2, "0.2"), "Update yours")
	assert_string_contains(NetProtocol.version_text(2, "0.2", 3, "0.3"), "host needs to update")
	_lobby(1)
	var ends := LocalLink.pair()
	room.server().accept(ends[1])
	ends[0].send(NetProtocol.pack(NetProtocol.Msg.HELLO, {"protocol": NetProtocol.VERSION + 1, "game": "9.9", "uid": "abcdefgh12345678"}))
	room.run(0.1)
	var got := ends[0].take()
	assert_eq(got[0][0], NetProtocol.Msg.REFUSED)
	assert_string_contains(NetProtocol.unpack(got[0]).text, "host needs to update")
	assert_eq(room.server().seats.size(), 1)


func test_us29_5_a_full_game_says_so_at_once() -> void:
	room = NetRoom.new(self, rules)
	var cfg := room.config()
	cfg.players = 2
	room.gather(2, cfg)
	var late := room.phone("Late")
	late.session.join("test", room.server().port.port)
	room.run(0.3)
	assert_eq(late.closed, ["That game is full."])
	assert_eq(room.server().listing().closed, NetProtocol.Reason.FULL, "and the list says it before anyone tries")


func test_us29_a_dead_address_gives_up() -> void:
	room = NetRoom.new(self, rules)
	var p := room.phone("Lost")
	p.session.join("test", 9)
	room.run(NetProtocol.JOIN_PATIENCE + 0.5)
	assert_eq(p.closed, ["No answer from that address."])


func test_us29_6_joining_late_smaller_team_after_the_wait() -> void:
	play(3, 0.03, 0.02)
	room.run(1.0)
	var late := room.phone("Late")
	late.session.join("test", room.server().port.port)
	assert_true(room.run_until(func() -> bool: return late.session.client.is_live(), 3.0), "in the match")
	var f := server_fighter(late)
	assert_eq(f.team, 2, "team 1 has two, team 2 has one")
	assert_false(f.alive, "waiting")
	assert_almost_eq(late.me().respawn_left, rules.respawn_wait, 1.0)
	room.run(rules.respawn_wait + 0.5)
	assert_true(f.alive, "on the field after the respawn wait")
	assert_true(late.me().alive)
	assert_not_null(room.phones[0].copy().combat.fighter(f.id()), "and everyone sees them")


func test_us30_2_switch_team_and_balance() -> void:
	_lobby(6)
	for i in 6:
		_client(i).command("team", {"team": 1})
	room.run(0.2)
	assert_eq(_client(3).lobby.players.map(func(p: Dictionary) -> int: return p.team), [1, 1, 1, 1, 1, 1])
	assert_ne(room.server().cannot_start(), "", "one team cannot fight itself")
	_client(0).command("balance")
	room.run(0.2)
	var teams: Array = _client(3).lobby.players.map(func(p: Dictionary) -> int: return p.team)
	assert_eq([teams.count(1), teams.count(2)], [3, 3])


func test_us30_3_countdown_and_cancel() -> void:
	rules.lobby_countdown = 10.0
	_lobby(2)
	_client(1).command("start")
	room.run(0.2)
	assert_eq(_client(1).phase(), LanServer.Phase.LOBBY, "only the host starts")
	_client(0).command("start")
	room.run(3.0)
	assert_eq(_client(1).phase(), LanServer.Phase.COUNTDOWN)
	assert_almost_eq(float(_client(1).lobby.countdown), 7.0, 0.6, "everyone sees it run")
	_client(0).command("cancel")
	room.run(0.2)
	assert_eq(_client(1).phase(), LanServer.Phase.LOBBY, "cancelled")
	_client(0).command("start")
	room.run(rules.lobby_cancel + 0.5)
	_client(0).command("cancel")
	room.run(0.2)
	assert_eq(_client(1).phase(), LanServer.Phase.COUNTDOWN, "too late to cancel (T-74)")
	assert_true(room.run_until(func() -> bool: return _client(1).is_live(), 5.0), "and it starts")


func test_us30_4_the_host_removes_a_player() -> void:
	_lobby(3)
	_client(0).command("kick", {"pid": _client(2).pid})
	room.run(0.3)
	assert_eq(room.phones[2].closed, ["The host removed you from the game."])
	assert_eq(_client(1).lobby.players.size(), 2)
	room.phones[2].session.join("test", room.server().port.port)
	room.run(0.3)
	assert_eq(_client(1).lobby.players.size(), 2, "and not back in this game")


func test_us30_5_quick_chat_to_all_and_to_the_team() -> void:
	_lobby(4)
	_client(0).command("chat", {"line": 0})
	room.run(0.2)
	for p in room.phones:
		assert_eq(p.chats, [["Hi!", "P1", false]])
	_client(1).command("chat", {"line": 6, "team": true})
	_client(1).command("chat", {"line": 5, "team": true})
	room.run(0.2)
	assert_eq(room.phones[3].chats.size(), 2, "a teammate hears it, and only one line a second")
	assert_eq(room.phones[2].chats.size(), 1, "the others do not")


func test_us19_the_host_changes_the_rules_for_all() -> void:
	_lobby(2)
	var cfg := room.config(MatchConfig.Mode.FFA)
	cfg.length = 120.0
	_client(0).command("config", {"config": cfg.to_dict()})
	room.run(0.2)
	var seen := _client(1).match_config()
	assert_eq(seen.mode, MatchConfig.Mode.FFA)
	assert_eq(seen.length, 120.0)


func test_us20_4_full_match_results_and_rematch() -> void:
	rules.match_length_min = 3.0
	room = NetRoom.new(self, rules, 0.04, 0.05)
	var cfg := room.config()
	cfg.length = 3.0
	room.gather(4, cfg)
	var teams: Array = _client(2).lobby.players.map(func(p: Dictionary) -> int: return p.team)
	room.start()
	room.run(4.5)
	for p in room.phones:
		assert_eq(p.ended.size(), 1, "everyone has the result")
		assert_eq(p.ended[0].reason, MatchRules.End.TIME)
		assert_eq(p.ended[0].rows.size(), 4)
	_client(0).command("rematch")
	assert_true(room.run_until(func() -> bool: return room.phones.all(func(p: NetRoom.Phone) -> bool: return p.copy() != null and p.copy().match_id == 2 and p.session.client.is_live()), 5.0), "the next match")
	assert_eq(_client(2).lobby.players.map(func(p: Dictionary) -> int: return p.team), teams, "same teams")
	assert_eq(room.phones[1].copy().scores.row(room.phones[1].copy().my_id).kills, 0, "a clean slate")


func test_a_player_leaving_ends_a_one_sided_match() -> void:
	play(2)
	room.run(1.0)
	room.phones[1].session.leave()
	room.run(0.5)
	assert_eq(room.phones[0].ended.size(), 1)
	assert_eq(room.phones[0].ended[0].reason, MatchRules.End.LAST_TEAM, "US-17.6")
