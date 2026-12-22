class_name Snd extends Node
var pool: Array[AudioStreamPlayer] = []
var mus := AudioStreamPlayer.new()
var bed := AudioStreamPlayer.new()
var cache := {}
var cur := ""
var mode := "all"
var duck := 0.0
const HAS := ["arena", "stage", "hall"]
func _init():
	for i in 14:
		var p := AudioStreamPlayer.new()
		add_child(p)
		pool.append(p)
	add_child(mus)
	add_child(bed)
func st(n: String) -> AudioStream:
	if not cache.has(n):
		var p := "res://snd/%s.ogg" % n
		cache[n] = load(p) if ResourceLoader.exists(p) else null
	return cache[n]
var note := Callable()
func play(n: String, vol := 1.0, pitch := 1.0):
	if note.is_valid(): note.call(n, vol, pitch)
	if mode == "off": return
	var s := st(n)
	if s == null: return
	for p in pool:
		if not p.playing:
			p.stream = s
			p.volume_db = linear_to_db(vol)
			p.pitch_scale = pitch * randf_range(.96, 1.04)
			p.play()
			return
func crowd(n := "cheer", v := 1.0): if cur in HAS: play(n, v)
func theme(id: String, fast := 1.0):
	mus.pitch_scale = fast
	if cur == id: return
	cur = id
	for q in [[mus, "m_", .5], [bed, "b_", .5]]:
		q[0].stop()
		var s = st(q[1] + id)
		if s and mode != "off" and (mode == "all" or q[0] == bed):
			s.loop = true
			q[0].stream = s
			q[0].volume_db = linear_to_db(q[2])
			q[0].play()
func set_mode(m: String):
	mode = m
	var c := cur
	cur = ""
	theme(c, mus.pitch_scale)
func hush(sec: float): duck = sec
func _process(d):
	duck -= d
	var want := linear_to_db(.12 if duck > 0 else .5)
	mus.volume_db = move_toward(mus.volume_db, want, d * (60 if duck > 0 else 18))

# the opening film brings its own music
func film(on: bool):
	mus.stream_paused = on
	bed.stream_paused = on
