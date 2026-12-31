class_name WifiLock
extends RefCounted
## Keeps an Android phone's Wi-Fi awake while a game nearby runs. Without it the radio naps
## between packets to save power and everything arrives late in bunches. Does nothing elsewhere.
##
## The lock that lets broadcasts through (to find games) is taken by the engine itself when a
## socket turns broadcasting on; it needs CHANGE_WIFI_MULTICAST_STATE in the export.

## WifiManager.WIFI_MODE_FULL_LOW_LATENCY, Android 10 and up.
const LOW_LATENCY := 4

var _lock: Object


func take() -> bool:
	if _lock != null:
		return true
	if not Engine.has_singleton("AndroidRuntime"):
		return false
	var context: Object = Engine.get_singleton("AndroidRuntime").getApplicationContext()
	var wifi: Object = context.getSystemService("wifi") if context != null else null
	if wifi == null:
		return false
	_lock = wifi.createWifiLock(LOW_LATENCY, "bni-lan")
	if _lock == null:
		return false
	_lock.setReferenceCounted(false)
	_lock.acquire()
	return true


func release() -> void:
	if _lock != null:
		_lock.release()
	_lock = null
