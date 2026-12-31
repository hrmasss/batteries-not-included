class_name PerfLog
extends Node
## Prints what a running match costs, every few seconds: frame time, script time, draw calls and
## memory. Only when the settings file asks for it (`AppSettings.perf`), for recordings and
## phones, where no profiler is at hand.

const EVERY := 5.0

var _t: float = 0.0
var _frames: int = 0
var _draws: int = 0
var _worst_draws: int = 0
var _process_s: float = 0.0


func _ready() -> void:
	ToyView.spent_usec = 0


func _process(delta: float) -> void:
	_t += delta
	_frames += 1
	var draws := int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	_draws += draws
	_worst_draws = maxi(_worst_draws, draws)
	_process_s += Performance.get_monitor(Performance.TIME_PROCESS)
	if _t < EVERY:
		return
	var tex := ArtLibrary.actors().texture.get_size()
	print("bni: perf fps %.0f, process %.1f ms, toys %.2f ms, draw calls %d (worst %d), video memory %d MB, memory %d MB, toy sheet %dx%d" % [
		_frames / _t, _process_s / _frames * 1000.0, ToyView.spent_usec / 1000.0 / _frames, _draws / _frames, _worst_draws,
		int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0), int(OS.get_static_memory_usage() / 1048576.0), int(tex.x), int(tex.y)])
	_t = 0.0
	_frames = 0
	_draws = 0
	_worst_draws = 0
	_process_s = 0.0
	ToyView.spent_usec = 0
