extends GutTest
## US-28.4, US-28.5, US-29.1, US-29.2: hosts are found on the local network. Real UDP on this
## machine, on ports of its own.

const PORTS := 28110

var beacons: Array = []
var finder: LanFinder


func before_each() -> void:
	finder = LanFinder.new()
	finder.first_port = PORTS
	finder.open()


func after_each() -> void:
	finder.close()
	for b: LanFinder.Beacon in beacons:
		b.close()
	beacons.clear()


func _host(n: int) -> Dictionary:
	return {"id": n, "host": "Host %d" % n, "map": "bedroom", "mode": 1, "here": 3, "most": 12, "batteries": false, "playing": false, "closed": 0}


func _run(seconds: float, live: int) -> void:
	for k in roundi(seconds / 0.05):
		for i in live:
			(beacons[i] as LanFinder.Beacon).poll(_host.bind(i + 1), 5000 + i)
		finder.advance(0.05)
		OS.delay_msec(1)


func test_ten_hosts_at_once_are_all_listed_and_drop_off() -> void:
	for i in 10:
		var b := LanFinder.Beacon.new()
		assert_true(b.open(PORTS), "host %d can advertise" % (i + 1))
		beacons.append(b)
	_run(2.0, 10)
	var names := finder.games.values().map(func(g: Dictionary) -> String: return g.host)
	names.sort()
	assert_eq(names.size(), 10, "all ten within 3 s (T-91), each once")
	var g: Dictionary = finder.games.values()[0]
	for k in ["host", "map", "mode", "batteries", "here", "most", "address", "port"]:
		assert_true(g.has(k), "the listing says its %s" % k)
	_run(LanFinder.GONE_AFTER + 1.0, 4)
	assert_eq(finder.games.size(), 4, "six stopped answering and are gone within 11 s")


func test_looking_never_holds_up_the_game() -> void:
	# In real time: unanswered questions wait in the socket for about 3 s.
	finder._knock_due = 0.0
	var worst := 0
	for k in 250:
		var t := Time.get_ticks_usec()
		finder.advance(0.02)
		worst = maxi(worst, Time.get_ticks_usec() - t)
		OS.delay_msec(20)
	assert_lt(worst, 50000, "5 s of asking every address with nobody there, no long stop")


func test_local_addresses() -> void:
	assert_true(LanFinder.is_local("192.168.43.1"))
	assert_true(LanFinder.is_local("172.20.10.2"))
	assert_false(LanFinder.is_local("100.64.3.2"))
	assert_true(LanFinder.broadcasts().has("255.255.255.255"))
