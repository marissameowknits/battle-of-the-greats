class_name Game extends Node3D
# Battle of the Greats: rules, computer opponent, camera and match flow
const U := 12.4
const FREE := ["idle", "crouch", "block"]
class FS:
	var d: Dictionary
	var kit: Dictionary
	var i := 0
	var n := 0
	var x := 0.0
	var y := 0.0
	var vx := 0.0
	var vy := 0.0
	var f := 1
	var hp := 100.0
	var en := 40.0
	var st := "idle"
	var t := 0
	var pose := []
	var pv := []
	var rot := 0.0
	var wins := 0
	var combo := 0
	var ct := 0
	var buf := {}
	var I := {}
	var cd := 0
	var mv := {}
	var an_ := ""
	var alt := 0
	var hit := false
	var low := false
	var bs := 0
	var pb := 99
	var rl := 99
	var fit := 0
	var dc := 0
	var dd := 1
	var jg := 0
	var inv := 0
	var stun := 20
	var used := false
	var at := 0
	var an := 0
	var dash := {}
	var fire := Callable()
	var champ := false
	var said := 0
	var quote := []
	var flash := 0
	var hk := false
	var il := false
	var ir := false
	var thr := false
	var will := false
	var lowb := false
	var lz := 0.0
	var vz := 0.0
	var dip := 0.0
	var vd := 0.0
	var pk := 1.0
	var air := false
	var turn := 1.0
	var mood := ""
	var df := 1.0
	var dm := 0.0
	var hs := {}
	var wait := 0
	var ph := 0.0
	var go := 0.0
	var pw := 1.0
	var burn := 0
	var kind := ""
	var top := 0
	var bnc := false
	var P0 := []
	var mc := ""
	var mf := 0.0
	var mw := 0.0
	var mu := 1.0
	var mz := 0.0
	var seq := 0
	func keep(): P0 = [x, y, pose.duplicate(), rot, lz, dip, mc, mf, mw, seq]
var D: Dictionary
var P: Dictionary
var blade: Array
var roster: Array
var ix := {}
var phase := "select"
var mode := "arcade"
var lvl := 1
var pick := [0, 1]
var t := 0
var f: Array[FS] = []
var ents := []
var fx := []
var shake := 0.0
var freeze := 0
var dark := 0
var slo := 0
var roar := 0
var rnd := 1
var pt := 0
var t0 := 0
var time := 0
var final := 0
var win: FS
var ladder := []
var rung := 0
var cup := 0
var rule := ""
var stage := "nile"
var spot := "home"
var paused := false
var loading := false
var eid := 0
var F3 := [null, null]
var arena := Arena.new()
var fxn := Fx.new()
var snd := Snd.new()
var cam := Camera3D.new()
var ui
var CM := {x = 52.0, w = 60.0, y = 0.0}
var shown := false
var acc := 0.0
var packs := {}
var inp := [{}, {}]
var fresh := []
var sv := {w = 0, un = {}, th = 0, st = 0, wl = {}, tr = {}, day = "", ds = 0, own = {}, snd = "all", cap = true, vib = true, gfx = "auto", all = false, intro = false, by = {}, ends = {}, adv = {}, cine = true, fit = {}, fw = {}, wp = ["khop", "spear"], we = ["", ""], wx = {}, chip = 0, rv = {}}
var auto := ""
var adv
var look := ""
# how far left and right people can walk
var B0 := 45.0
var B1 := 1255.0
const RULES := [["noblock", "No blocking"], ["nospecial", "No Specials and no Supers"], ["half", "You start every round with half your health"], ["sudden", "Sudden death. Both of you start with a quarter of your health"], ["super", "Your rival starts with a full Super bar"], ["quick", "Rounds last 20 seconds"], ["tough", "Your rival is a champion and takes less damage"]]

func _ready():
	D = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json"))
	P = D.poses
	blade = D.blade
	roster = D.roster
	for i in roster.size(): ix[roster[i].id] = i
	for i in D.extra.size(): ix[D.extra[i].id] = roster.size() + i
	load_save()
	var phone := OS.has_feature("mobile")
	Arena.hq = (sv.gfx == "high") or (sv.gfx == "auto" and not phone)
	if phone or sv.gfx == "light":
		get_viewport().scaling_3d_scale = .72 if sv.gfx == "light" else .85
		get_viewport().msaa_3d = Viewport.MSAA_2X if sv.gfx != "light" else Viewport.MSAA_DISABLED
	elif sv.gfx != "light": get_viewport().msaa_3d = Viewport.MSAA_4X
	add_child(arena)
	add_child(fxn)
	add_child(cam)
	add_child(snd)
	cam.current = true
	cam.attributes = att
	snd.mode = sv.snd
	ui = load("res://ui.gd").new()
	ui.G = self
	add_child(ui)
	adv = load("res://adv.gd").new()
	adv.G = self
	add_child(adv)
	pick = [ix.cleo, ix.caes]
	if int(sv.adv.get("runs", 0)) == 0: mode = "adv"
	menu()
	if not sv.intro: ui.intro()

func load_save():
	if FileAccess.file_exists("user://save.json"):
		var o = JSON.parse_string(FileAccess.get_file_as_string("user://save.json"))
		if o is Dictionary: sv.merge(o, true)
func save():
	var h := FileAccess.open("user://save.json", FileAccess.WRITE)
	if h: h.store_string(JSON.stringify(sv))
func is_open(id: String) -> bool: return D.starters.has(id) or sv.un.has(id) or sv.all
func unlock(l: Array):
	for id in l:
		if not is_open(id):
			sv.un[id] = 1
			fresh.append(id)
			ui.toast(id)
			snd.play("unlock")
	save()
func world_of(id: String) -> int:
	for i in D.worlds.size(): if D.worlds[i][2].has(id): return i
	return 0
func next_in(id: String):
	for x in D.worlds[world_of(id)][2]:
		if not is_open(x):
			unlock([x])
			return
const FITS := ["Own colors", "Second colors", "Gold and black"]
func fit_open(id: String, n: int) -> bool: return n < 2 or int(sv.fw.get(id, 0)) >= 3 or sv.all
# the weapon player n carries into an ordinary fight. the adventure keeps its own
func arm_of(n: int) -> String:
	if mode in ["adv", "daily"] or (n and mode != "two"): return ""
	var id := str(sv.we[n]) if sv.we.size() > n else ""
	return id if sv.wp.has(id) or sv.all else ""
func next_arm(n: int) -> void:
	var l := [""]
	for w in adv.A.weapons: if sv.wp.has(w.id) or sv.all: l.append(w.id)
	while sv.we.size() < 2: sv.we.append("")
	sv.we[n] = l[(l.find(str(sv.we[n])) + 1) % l.size()]
	save()
func fit_of(n: int) -> int:
	var id: String = roster[pick[n]].id
	if n == 0 or mode == "two":
		var k := int(sv.fit.get(id, 0))
		if n and pick[0] == pick[1]: k = 1 if int(sv.fit.get(id, 0)) != 1 else 0
		return k if fit_open(id, k) else 0
	return 0
# every fighter's second colors: how far to turn the hue, and the tint for gray, black and white cloth
func wear(i: int):
	if i > 1 or F3[i] == null or f.size() <= i: return
	var k := fit_of(i) if f[i].i < roster.size() and f[i].d.id == roster[pick[i]].id else 0
	paint_fit(F3[i], f[i].d.id, k)
func paint_fit(m: Fighter3, id: String, k: int):
	var h := hash(id)
	var turn: float = [2.1, 3.3, -1.9, 2.7, 1.5][h % 5]
	var tint: Color = [Color(.5, .75, 1.35), Color(.45, 1.15, .75), Color(1.3, .55, .5), Color(.95, .6, 1.3), Color(1.3, .95, .45)][h / 5 % 5]
	# people in dark suits get gold cloth and black trim instead of the other way round
	m.look_param("fit", 3 if k == 2 and id in ["blac", "crom", "curi", "doug", "gran", "ikee", "linc", "muss", "spar", "stal", "tedd", "tesl", "aris", "leon", "ruth"] else k)
	m.look_param("dye", Vector4(tint.r, tint.g, tint.b, turn))
func who(i: int) -> Dictionary: return roster[i] if i < roster.size() else D.extra[i - roster.size()]
func live() -> bool: return phase == "fight" or phase == "walk"
func foe_of(o: FS) -> FS: return (adv.tgt if o.n == 0 and phase == "walk" else f[1 if o.n == 0 else 0])
func human() -> bool: return mode in ["single", "arcade", "title", "daily", "adv"]
func climb() -> bool: return mode in ["arcade", "title"]
func top_rung() -> bool: return rung >= ladder.size() - 1
func day_key(o := 0) -> String:
	var d := Time.get_datetime_dict_from_unix_time(int(Time.get_unix_time_from_system()) + Time.get_time_zone_from_system().bias * 60 + o * 86400)
	return "%d-%02d-%02d" % [d.year, d.month, d.day]
var dh := 0
func dn(k: int) -> int:
	dh = ((dh ^ (dh >> 15)) * 2246822507) & 0xffffffff
	dh = dh ^ (dh >> 13)
	return dh % k
# the same sum as on the website, so everyone gets the same rival
func today() -> Dictionary:
	dh = 2166136261
	for c in day_key().to_ascii_buffer(): dh = ((dh ^ c) * 16777619) & 0xffffffff
	var i := dn(roster.size())
	var st: String = D.arenas[dn(D.arenas.size())][0]
	return {i = i, st = st, r = RULES[dn(RULES.size())]}
func streak() -> int: return int(sv.ds) if sv.day == day_key() or sv.day == day_key(-1) else 0

# ---------- loading ----------
func need(ids: Array, st: String) -> void:
	loading = true
	var l := []
	for id in ids: l.append_array(Fighter3.files(id))
	l.append("res://stages/%s.scn" % st)
	for p in l: ResourceLoader.load_threaded_request(p, "", true)
	var jobs := []
	while F3.size() > ids.size():
		var b = F3.pop_back()
		if b: b.queue_free()
	while F3.size() < ids.size(): F3.append(null)
	for i in ids.size():
		if F3[i] == null or F3[i].id != ids[i]:
			if not packs.has(ids[i]):
				packs[ids[i]] = null
				var id: String = ids[i]
				jobs.append(WorkerThreadPool.add_task(func(): packs[id] = Fighter3.unpack(id)))
	ui.load_bar(0.0)
	while true:
		var s := 0.0
		var done := true
		for p in l:
			var pr := []
			var q := ResourceLoader.load_threaded_get_status(p, pr)
			if q == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				done = false
				s += pr[0]
			else: s += 1
		for j in jobs:
			if WorkerThreadPool.is_task_completed(j): s += 3
			else: done = false
		ui.load_bar(s / (l.size() + jobs.size() * 3))
		if done: break
		await get_tree().process_frame
	for j in jobs: WorkerThreadPool.wait_for_task_completion(j)
	var keep := []
	for p in l: keep.append(ResourceLoader.load_threaded_get(p))
	arena.open(st, look)
	if st == "museum": arena.scene.position = Vector3(-150, 0, -13)
	for i in ids.size():
		if F3[i] == null or F3[i].id != ids[i]:
			if F3[i]: F3[i].queue_free()
			var b := Fighter3.new()
			add_child(b)
			b.setup(ids[i], D.cape.has(ids[i]), packs[ids[i]])
			F3[i] = b
		F3[i].look_param("stone", 0)
		F3[i].look_param("turn", 1.0)
		F3[i].look_param("dmg", 0.0)
		F3[i].visible = true
		F3[i].look_param("flash", 0)
	for k in packs.keys(): if not k in ids and packs.size() > 5: packs.erase(k)
	fxn.warm_for(self, ids)
	ui.load_bar(-1.0)
	loading = false
	acc = 0

func mk(i: int, n: int) -> FS:
	var q := FS.new()
	q.d = who(i)
	q.kit = D.kits[q.d.id]
	q.i = i
	q.n = n
	q.x = 800 if n else 500
	q.f = -1 if n else 1
	q.pose = q.kit.idle.duplicate()
	q.pv.resize(13)
	q.pv.fill(0.0)
	q.keep()
	return q

func menu():
	leave_room()
	if adv: adv.replay = false
	tale = {}
	look = ""
	adv.close()
	B0 = 45.0
	B1 = 1255.0
	phase = "select"
	paused = false
	dark = 0
	slo = 0
	ents = []
	fx = []
	fxn.clear()
	ladder = []
	rung = 0
	snd.theme("menu")
	ui.show_phase()
	await refresh()
var want_r := 0
func refresh():
	# the two picks stand in the arena behind the menu
	want_r += 1
	var me := want_r
	while loading: await get_tree().process_frame
	if me != want_r or phase != "select": return
	stage = place()
	await need([roster[pick[0]].id, roster[pick[1]].id], stage)
	if phase != "select": return
	f = [mk(pick[0], 0), mk(pick[1], 1)]
	for i in 2: wear(i)
	shown = false
	ui.redraw()
	if me != want_r: refresh()
func place(start := false) -> String:
	if mode == "daily" and start: return today().st
	if spot == "home": return roster[pick[1]].st
	if spot == "random": return D.arenas[randi() % D.arenas.size()][0] if start else roster[pick[1]].st
	return spot

# ---------- match ----------
func begin_match():
	look = ""
	var a: int = pick[0]
	rule = ""
	if mode == "title":
		if ladder.is_empty():
			cup = ui.world
			var ch: int = ix[D.champions[D.worlds[cup][0]]]
			var o := []
			for i in roster.size(): if i != a and i != ch and world_of(roster[i].id) == cup: o.append(i)
			o.shuffle()
			ladder = o.slice(0, 2)
			ladder.append(ch)
			rung = 0
		pick[1] = ladder[rung]
	if mode == "daily":
		var q := today()
		pick[1] = q.i
		rule = q.r[0]
	if mode == "arcade":
		if ladder.is_empty():
			var o := []
			var b := []
			for i in roster.size():
				if i == a: continue
				if D.bosses.has(roster[i].id): b.append(i)
				elif is_open(roster[i].id): o.append(i)
			o.shuffle()
			b.shuffle()
			ladder = o.slice(0, 6)
			var bb: int = b[0]
			for i in b:
				if not is_open(roster[i].id):
					bb = i
					break
			ladder.append(bb)
			rung = 0
		pick[1] = ladder[rung]
	while loading: await get_tree().process_frame
	phase = "load"
	ui.show_phase()
	stage = place(true)
	await need([roster[pick[0]].id, roster[pick[1]].id], stage)
	f = [mk(a, 0), mk(pick[1], 1)]
	if rule == "tough" or mode == "title" and top_rung(): f[1].champ = true
	rnd = 1
	shown = false
	begin_round()
	ui.show_phase()
	cc("music: " + D.music[stage], 200)
func begin_round():
	snd.theme(stage, 1.1 if rnd > 2 else 1.0)
	slo = 0
	for n in 2:
		var o := f[n]
		var q := mk(o.i, n)
		q.wins = o.wins
		q.en = o.en
		q.champ = o.champ
		q.x = 780 if n else 520
		q.pose = o.pose
		q.pw = adv.wd(arm_of(n))
		if n < F3.size(): F3[n].hold(arm_of(n), adv.wlv(arm_of(n)))
		q.I = {} if n and mode != "two" else inp[n]
		f[n] = q
	for b in F3:
		b.look_param("stone", 0)
		b.look_param("turn", 1.0)
	for i in 2: wear(i)
	rings = []
	ents = []
	fx = []
	phase = "intro"
	pt = 0
	time = 60 * (20 if rule == "quick" else 60)
	if rule == "half": f[0].hp = 50
	if rule == "sudden":
		f[0].hp = 25
		f[1].hp = 25
	if rule == "super": f[1].en = 100
	final = 0
	say("")
	t0 = 0 if mode == "practice" else (210 if rnd == 1 else 0)
func say(a: String, b := "", n := 80): ui.say(a, b, n)
func cc(a, n := 110): if a and sv.cap: ui.cc(a, n)
func buzz(ms: int): if sv.vib and OS.has_feature("mobile"): Input.vibrate_handheld(ms)
func end_round(w: FS):
	var l := f[1 - w.n]
	if human() and w.n == 0 and w.hp >= 100: unlock(["tomo"])
	w.wins += 1
	win = w
	pt = 0
	phase = "ko"
	final = 1 if w.wins > 1 and l.hp <= 0 else (2 if w.wins > 1 else 0)
# ---------- short scenes: rivals from history, and whoever holds a road ----------
var tale := {}
# l: lines [speaker, text]. sw: 1 when the two stand the other way round
func tell(l: Array, sw: int, head: String, small: String, cb: Callable, wide := true):
	tale = {l = l, sw = sw, head = head, small = small, cb = cb, i = -1, t = 99, o = f[0], wide = wide}
	for o in f:
		o.said = 0
		if o.st in FREE: o.vx = 0
	say("")
	ui.taleon(true)
	tale_next()
func tale_next(force := false):
	if tale.is_empty() or tale.t < 10 and not force: return
	tale.i += 1
	tale.t = 0
	for o in f: o.said = 0
	if tale.i >= tale.l.size(): return tale_end()
	var o: FS = f[int(tale.l[tale.i][0]) ^ int(tale.sw)]
	tale.o = o
	tale.s = tale.l[tale.i][1]
	o.said = 9999
	o.quote = [tale.s, ""]
	ui.taleon(true)
func tale_end():
	if tale.is_empty(): return
	var c: Callable = tale.cb
	tale = {}
	ui.taleon(false)
	for o in f:
		o.said = 0
		o.buf.clear()
	c.call()
func tale_tick():
	tale.t += 1
	if tale.t > 95 + 3.4 * String(tale.s).length(): tale_next()
func rival(a: String, b: String) -> Dictionary:
	for r in adv.A.rivals:
		if r.a == a and r.b == b: return {r = r, sw = 0}
		if r.a == b and r.b == a: return {r = r, sw = 1}
	return {}
# what you have seen of a story: 1 before the fight, 2 the first one won, 4 the second one won
func rkey(r: Dictionary) -> String: return r.a + "_" + r.b
func rseen(r: Dictionary) -> int: return int(sv.rv.get(rkey(r), 0))
func rfound() -> int: return adv.A.rivals.filter(func(r): return rseen(r) > 1).size()
func rival_before(cb: Callable) -> bool:
	var q := rival(f[0].d.id, f[1].d.id)
	if q.is_empty() or rseen(q.r) & 1 and not adv.replay: return false
	sv.rv[rkey(q.r)] = rseen(q.r) | 1
	save()
	tell(q.r.s, q.sw, q.r.t, "", cb)
	return true
func rival_after(w: FS, cb: Callable) -> bool:
	var q := rival(f[0].d.id, f[1].d.id)
	if q.is_empty(): return false
	var first: bool = w.d.id == q.r.a
	var bit := 2 if first else 4
	var old := rseen(q.r)
	if old & bit and not adv.replay: return false
	sv.rv[rkey(q.r)] = old | bit | 1
	var again: bool = adv.replay
	adv.replay = false
	var extra := ""
	if old < 2 and not again:
		sv.chip = int(sv.chip) + 2
		extra = " New story: %d of %d. +2 marble chips." % [rfound(), adv.A.rivals.size()]
	save()
	tell(q.r.wa if first else q.r.wb, q.sw, q.r.t, q.r.f + extra, cb, false)
	return true
func flow():
	var a := f[0]
	var b := f[1]
	pt += 1
	if phase == "intro" and pt == 2 and rnd == 1 and mode != "practice" and t0:
		var go := func():
			t0 = 0
			pt = 0
		if adv.before(go) if mode == "adv" else rival_before(go): return
	match phase:
		"intro":
			var z := t0
			if z and (a.buf.get("p", 0) or a.buf.get("k", 0) or a.buf.get("s", 0)) and pt < z:
				pt = z
				a.buf.clear()
				b.buf.clear()
				a.said = 0
				b.said = 0
			if z and pt == 12 and mode != "adv": talk(a, 98)
			if z and pt == 112 and mode != "adv": talk(b, 98)
			if pt == z + 1:
				var s := ""
				if mode == "daily": s = today().r[1]
				elif climb() and rnd == 1: s = "Champion of " + D.worlds[cup][1] if mode == "title" and top_rung() else "Fight %d of %d" % [rung + 1, ladder.size()]
				if mode == "adv": say(b.d.name, b.d.who, 66)
				else: say("Final round" if rnd > 2 else "Round %d" % rnd, s, 60)
			if pt == z + 70:
				say("Fight!", "", 40)
				snd.play("bell")
				snd.crowd()
				cc("bell rings, crowd cheers" if stage in Snd.HAS else "bell rings")
			if pt > z + 85: phase = "fight"
		"fight":
			if mode == "adv": adv.duel_tick()
			if mode == "practice":
				a.en = 100
				if b.st == "idle" and b.hp < 100: b.hp = minf(100, b.hp + 1)
				a.hp = minf(100, a.hp + .5)
				return
			time -= 1
			if time > 0 and time <= 600 and time % 60 == 0: snd.play("click")
			if a.hp <= 0 or b.hp <= 0:
				say("K.O.", "", 80)
				freeze = 22
				slo = 62 if sv.cine else 46
				koa = 0
				snd.play("ko")
				snd.hush(2.6)
				snd.crowd()
				cc("bell, crowd roars" if stage in Snd.HAS else "deep bell")
				buzz(140)
				end_round(a if a.hp > b.hp else b)
			elif time <= 0:
				var w := a if a.hp > b.hp or (a.hp == b.hp and randf() < .5) else b
				say("Time up", w.d.name + " takes the round", 90)
				end_round(w)
		"ko":
			if mode == "adv":
				if pt == 60 and win.st in FREE: set_(win, "win")
				if pt > 120: adv.duel_over(win.n == 0)
				return
			var w := win
			var l := f[1 - w.n]
			if final == 1:
				if pt > 75 and l.st == "down":
					phase = "finish"
					pt = 0
					ents = []
					set_(l, "daze")
					l.rot = 0
					l.f = int(signf(w.x - l.x)) if w.x != l.x else -w.f
					w.f = -l.f
					w.buf.clear()
					say("Make history!", "" if w.n and mode != "two" else "Land your Special to turn them to stone", 330)
			else:
				if pt == 60 and w.st in FREE:
					set_(w, "win")
					talk(w, 95, false)
				if pt > 150:
					if final: finish()
					else:
						rnd += 1
						begin_round()
		"finish":
			if pt > 330:
				var l := f[1 - win.n]
				set_(l, "fly")
				l.vy = -3
				l.y = -1
				say(win.d.name + " wins")
				phase = "end"
				pt = 0
		"end":
			var w := win
			var l := f[1 - w.n]
			if l.st == "statue" and w.y == 0:
				var s := signf(w.x - l.x) if w.x != l.x else float(-l.f)
				l.x += (clampf(l.x, 200, 1100) - l.x) * .08
				var gap := 138 - absf(w.x - l.x)
				if gap > 0: w.x += s * minf(3.4, gap * .12 + .3)
			if pt > 45 and w.st in FREE:
				set_(w, "win")
				talk(w, 110, false)
			if pt == 150: finish()
func finish():
	if rival_after(win, done_): return
	done_()
func done_():
	phase = "over"
	reward()
	say("")
	ui.show_phase()
func after_match():
	var me := win.n == 0 or mode == "two"
	var last := climb() and me and top_rung()
	if (last and mode == "title") or (mode == "daily" and me):
		menu()
		return
	if last:
		ui.ending(roster[pick[0]].id)
		return
	if climb() and me: rung += 1
	begin_match()
func reward():
	if not human(): return
	var w := win
	var boss: String = f[1].d.id
	if w.n:
		sv.st = 0
		save()
		return
	sv.w += 1
	sv.st += 1
	var id: String = w.d.id
	sv.fw[id] = int(sv.fw.get(id, 0)) + 1
	if sv.fw[id] == 3 and w.d.id == roster[pick[0]].id: ui.toast("", w.d.name + ", " + FITS[2].to_lower(), "New outfit")
	if sv.w >= 5: unlock(["nzin", "boud"])
	if sv.w >= 7: unlock(["eliz"])
	if sv.w >= 6: unlock(["kenn"])
	if sv.w >= 12: unlock(["nixo"])
	if stage == "berl": unlock(["reag"])
	if stage == "moon": unlock(["arms"])
	for q in [["tedd", "fdro"], ["ikee", "lbjo"], ["doug", "chis"], ["chis", "ruth"], ["eliz", "that"], ["cath", "qeii"]]: if f[0].d.id == q[0]: unlock([q[1]])
	for q in [["stal", "gorb"], ["muss", "ceau"], ["mans", "gadd"], ["nzin", "amin"], ["aman", "amin"], ["kenn", "cast"]]: if f[1].d.id == q[0]: unlock([q[1]])
	if sv.w >= 10: unlock(["cath"])
	if sv.st >= 3: unlock(["ikee"])
	for q in [["linc", "gran"], ["cleo", "rame"], ["tubm", "doug"], ["sunt", "wuze"]]: if id == q[0]: unlock([q[1]])
	for q in [["napo", "tous"], ["caes", "aman"]]: if boss == q[0]: unlock([q[1]])
	if stage == "lab": unlock(["adal"])
	if stage == "arena": unlock(["spar"])
	for k in sv.own: if sv.own[k] > 2: unlock(["mans"])
	sv.wl[str(world_of(boss))] = 1
	if sv.wl.size() >= 5: unlock(["alex"])
	if sv.own.size() >= 2: unlock(["aris"])
	if sv.own.size() >= 3: unlock(["jeff"])
	if w.hp < 15: unlock(["frid"])
	if mode == "arcade" and rung >= 6 and D.bosses.has(boss): unlock([boss])
	if mode == "title" and top_rung():
		sv.tr[D.worlds[cup][0]] = id
		next_in(D.worlds[cup][2][0])
	if mode == "daily" and sv.day != day_key():
		sv.ds = streak() + 1
		sv.day = day_key()
		if int(sv.ds) % 3 == 0:
			var c := roster.filter(func(q): return not is_open(q.id))
			if c.size(): unlock([c[randi() % c.size()].id])
	save()

# ---------- fighting ----------
func press(n: int, b: String): if n < f.size() and phase != "select": f[n].buf[b] = 9
func set_(o: FS, s: String):
	o.st = s
	o.t = 0
	o.seq += 1
func body(o: FS):
	if phase == "walk" and o.n in [1, 4]: return null
	if o.st in ["held", "down", "up", "statue", "gone"] or o.st == "dodge" and o.t < 17: return null
	var h := 106.0 if o.st == "crouch" or o.st == "block" and o.low or o.st == "atk" and o.mv.get("low") else 172.0
	return [o.x - 25, o.y - h, o.x + 25, o.y]
func hitbox(a, b) -> bool: return a != null and b != null and a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
# nobody repeats a line until all of their lines have been used. must = false: stay quiet instead of repeating
var used_q := {}
var last_talk := -999
func talk(o: FS, n := 95, must := true):
	var q: Array = o.d.q
	if not used_q.has(o.d.id): used_q[o.d.id] = []
	var u: Array = used_q[o.d.id]
	var l := range(q.size()).filter(func(j): return not u.has(j))
	if l.is_empty():
		if not must: return
		var z: int = u.back()
		u.clear()
		l = range(q.size()).filter(func(j): return j != z or q.size() < 2)
	var k: int = l[randi() % l.size()]
	u.append(k)
	o.quote = q[k]
	o.said = n
	last_talk = t
	var z2 := foe_of(o)
	if z2: z2.said = 0
func did(o: FS, k: String):
	if o.n: return
	if mode == "practice":
		ui.did[k] = 1
		if ui.did.size() >= 12: unlock(["leon"])
		return
	if not human(): return
	if k == "throw":
		sv.th += 1
		if sv.th >= 3: unlock(["tedd"])
		save()
	if k == "air" and phase == "fight": unlock(["newt"])
	if k == "combo5": unlock(["beet"])
func robot(o: FS) -> bool: return auto != "" or o.n > 0 and mode != "two"
func start(o: FS, name_: String):
	o.mv = o.kit.M[name_]
	if name_ == "punch":
		o.an_ = o.kit.hits[o.alt % o.kit.hits.size()]
		o.alt += 1
	else:
		o.alt = 0
		o.an_ = o.mv.get("an", o.mv.p)
	o.hit = false
	set_(o, "atk")
	snd.play("whoosh", 1, 1.15 if name_ == "punch" else .85)
func dust(x: float, n := 6, k := 1.0):
	var c := Color(D.floor[stage][1])
	for i in n: fx.append({x = x + randf_range(-26, 26) * k, y = randf_range(-10, 0), vx = randf_range(-3.4, 3.4) * k, vy = randf_range(-2, -.2), l = randf_range(18, 34), col = c, r = maxf(12.1, randf_range(12.1, 19) * k), star = false})
var rings := []
func ring(x: float, k := 1.0, c := Color.WHITE): rings.append([x / U, 0.0, k, c])
func chips(x: float, n := 8):
	if D.floor[stage][0] == "stone":
		for i in n: fx.append({x = x, y = -6.0, vx = randf_range(-8, 8), vy = randf_range(-9, -2), l = randf_range(12, 24), col = Color("#ffc060"), r = randf_range(2, 4), star = false})
	else: dust(x, n, 1.2)
func spark(x: float, y: float, col: Color, n := 9):
	for i in n: fx.append({x = x, y = y, vx = randf_range(-6, 6), vy = randf_range(-7, 3), l = randf_range(12, 22), col = col, r = randf_range(3, 8), star = false})
	fx.append({x = x, y = y, vx = 0.0, vy = 0.0, l = 9.0, col = col, r = 0.0, star = true})
func hurt(o: FS, a: FS, h: Dictionary, x: float, y: float) -> bool:
	if o.st in ["statue", "down", "up"] or o.inv > 0: return false
	if phase == "finish":
		if o.st != "daze": return false
		if h.get("sp"):
			set_(o, "statue")
			o.f = int(signf(a.x - o.x)) if a.x != o.x else -a.f
			spark(o.x, -100, Color("#fff6e6"), 34)
			F3[o.n].look_param("stone", 1)
			o.turn = 0.0
			snd.play("stone")
			snd.hush(2.4)
			snd.crowd()
			cc("stone cracks and hardens")
			buzz(120)
			say("Set in stone", a.d.name + " makes history")
			if a.n == 0 and human():
				sv.own[o.d.id] = sv.own.get(o.d.id, 0) + 1
				if not sv.by.has(o.d.id): sv.by[o.d.id] = a.d.id
				won = ix[o.d.id]
				next_in(o.d.id)
			shake = 16
		else:
			set_(o, "down")
			o.vy = -8
			o.vx = a.f * 6
			say(a.d.name + " wins", "")
		phase = "end"
		pt = 0
		return true
	if not live(): return false
	var push: float = h.get("push", 6)
	var facing: bool = signf(a.x - o.x) == o.f or h.get("sp", false)
	if o.st == "block" and facing and not (h.get("low") and not o.low):
		# a block raised at the very last moment turns the attack around
		if o.t <= 9 and o.pb > 26 and not h.get("sup") and (not robot(o) or randf() < [0.0, .05, .16][lvl]):
			o.en = minf(100, o.en + 14)
			o.bs = 0
			o.pb = 0
			o.flash = 5
			spark(x, y, Color("#fff6e6"), 22)
			ring(o.x + o.f * 30, .7, Color(.5, 1, 1))
			freeze = 11
			shake = 5
			if not h.get("sp") and a.st in ["atk", "dash"]:
				set_(a, "hit")
				a.hk = true
				a.stun = 38
				a.pv[0] -= 16
				a.pv[1] -= 12
				a.vx = o.f * 5.0
			snd.play("clang", 1.3, 1.25)
			cc("metal rings, sharp and bright")
			say("Counter!", "", 34)
			buzz(45)
			did(o, "counter")
			return true
		o.hp = maxf(1, o.hp - h.d * .12)
		o.vx = -o.f * push * .8
		a.en = minf(100, a.en + 3)
		o.bs = 12
		spark(x, y, Color("#36c5c0"), 5)
		snd.play("clang" if blade.has(o.d.id) else "block")
		if o.n == 0: buzz(12)
		return true
	if o.y < 0:
		o.jg += 1
		if o.jg > 5: return false
	var air := o.y < -12
	var n := a.combo + 1 if o.st in ["hit", "fly"] else 1
	a.combo = n
	a.top = maxi(a.top, n)
	a.ct = 70
	var dm: float = h.d * a.d.pow * a.pw * maxf(.45, 1 - (n - 1) * .13)
	o.hp = maxf(1 if mode == "practice" else 0, o.hp - dm * (.76 if o.champ else 1.0) * o.df)
	if n == 5: did(a, "combo5")
	if n == 3: did(a, "combo3")
	if air: did(a, "air")
	var sup: bool = h.get("sup", false)
	a.en = minf(100, a.en + (0.0 if sup else dm * 1.5))
	o.en = minf(100, o.en + dm * .9)
	var dir := signf(o.x - a.x) if o.x != a.x else float(a.f)
	o.f = int(-dir)
	o.vx = dir * push
	if (h.get("kd") or n == 3) and not sup and a.said <= 0 and t - last_talk > 600 and randf() < .35: talk(a, 95, false)
	if h.get("kd") or o.y < 0 or o.hp <= 0:
		set_(o, "fly")
		o.vy = h.get("vy", 0) if h.get("vy", 0) else -7
		if h.has("vy2"): o.vy = h.vy2
		if o.vy > 0: o.vy = -7
		o.y = minf(o.y, -1)
	else:
		set_(o, "hit")
		o.stun = h.get("st", 20)
	var w := minf(1.7, .6 + h.d / 11.0)
	var v := o.pv
	o.hk = y >= -116
	if not o.hk:
		v[1] -= 15 * w
		v[0] -= 7 * w
		v[11] -= 12 * w
	else:
		v[0] += 12 * w
		v[1] += 9 * w
		v[6] += 8 * w
		v[8] += 8 * w
	var big: bool = h.d > 8
	spark(x, y, Color("#ff7ad0") if sup else Color("#ffd02e"), 16 if big else 9)
	freeze = 7 if big else 4
	if big or n > 2: roar = 46 if big else 30
	var ap: String = a.mv.get("p", "") if a.st == "atk" else ""
	snd.play("blade" if blade.has(a.d.id) and ap in ["chop", "up"] else ("kick" if big or ap == "kick" else "punch"), clampf(.6 + h.d / 14.0, .6, 1.3))
	if big and ap == "chop": chips(o.x)
	if n == 4: snd.crowd()
	buzz(34 if big else 16)
	o.flash = 5
	shake = 9 if big else 4
	adv.struck(o, a, h)
	return true
func shot(o: FS, e: Dictionary):
	eid += 1
	var q := {id = eid, age = 0, o = o, n = o.n, f = o.f, x = o.x + o.f * 60, y = -100.0, vx = 0.0, vy = 0.0, g = 0.0, w = 20.0, h = 20.0, d = 8.0, life = 150, delay = 0, sp = true, push = 7.0, st = 22, sup = false, big = false, hs = {}}
	q.merge(e, true)
	q.hv = {d = q.d, sp = true, push = q.push, st = q.st, sup = q.sup, kd = q.get("kd", 0), low = q.get("low", 0)}
	if q.has("vy2"): q.hv.vy2 = q.vy2
	ents.append(q)
func do_special(o: FS):
	did(o, "special")
	snd.play("cast")
	if phase != "finish": o.en -= 25
	var k: String = o.d.id
	var r := foe_of(o)
	if k == "sunt":
		for i in 16: fx.append({x = o.x + randf_range(-26, 26), y = randf_range(-150, 0), vx = randf_range(-2, 2), vy = randf_range(-3, 0), l = 26.0, col = Color("#d8e4dc"), r = 14.0, star = false})
		var s := signf(r.x - o.x) if r.x != o.x else float(o.f)
		o.x = clampf(r.x + s * 74, B0, B1)
		o.f = int(signf(r.x - o.x)) if r.x != o.x else 1
		start(o, "chop")
		o.mv = o.mv.duplicate()
		o.mv.merge({sp = 1, s = 9, d = 11, w = 112}, true)
		return
	if k in ["linc", "tedd", "wash"]:
		start(o, "chop")
		o.mv = o.mv.duplicate()
		o.mv.sp = 1
		return
	if k in ["caes", "joan"]:
		set_(o, "dash")
		o.hit = false
		o.dash = {d = 12 if k == "caes" else 10, sp = 1, kd = 1, push = 9, vy = -8, n = 22, v = 12}
		return
	set_(o, "cast")
	o.fire = func():
		var s: Dictionary = D.sp[k].duplicate()
		var kn: String = D.kind.get(s.k, "whoosh")
		snd.play(kn, 1.4)
		if kn != "whoosh": cc(D.capt.get(kn))
		if s.get("delay"): dust(r.x, 10, 1.2)
		s.vx *= o.f
		if s.get("over"): s.x = r.x
		shot(o, s)
func do_super(o: FS, r: FS):
	o.en = 0
	did(o, "super")
	snd.play("superc")
	snd.hush(1.8)
	snd.crowd("gasp")
	buzz(60)
	dark = 64 if sv.cine else 46
	freeze = 58 if sv.cine else 40
	fz = freeze
	say(o.d.su, "", freeze + 2)
	talk(o, 95, false)
	set_(o, "cast")
	o.inv = 45
	var far := r.x
	o.fire = func():
		shake = 12
		ring(o.x, 1.5, Color(1, .6, .85))
		var sn: String = D.sup.get(o.d.id, "boom")
		snd.play(sn, 1.5)
		cc(D.capt.get(sn))
		for e in supers(o.d.id, o.f, o.x, far):
			e.sup = true
			shot(o, e)
func supers(k: String, d: int, x: float, far: float) -> Array:
	var r := []
	var vh: float = CM.w * U * 720 / 1280.0
	var wave := func(n, kind, v, x0, gap, y, w, h, dm, push, life, ex := {}):
		for i in n:
			var e := {k = kind, vx = d * float(v), x = x - d * float(x0 + i * gap), y = float(y), w = float(w), h = float(h), d = float(dm), push = float(push), life = life}
			e.merge(ex, true)
			r.append(e)
	var drop := func(kind, xs, vy, g, w, h, dm, gap, push, last := {}):
		for i in xs.size():
			var e := {k = kind, vy = float(vy), g = float(g), x = far + xs[i], y = -vh - 20.0, w = float(w), h = float(h), d = float(dm), delay = i * gap, life = 90, push = float(push)}
			if i == xs.size() - 1:
				e.kd = 1
				e.merge(last, true)
			r.append(e)
	match k:
		"fdro": wave.call(4, "flood", 9, 120, 110, -62, 70, 66, 8.2, 7, 210)
		"lbjo": wave.call(4, "bull", 10.4, 150, 165, -80, 80, 64, 8.8, 7, 220)
		"nixo": wave.call(5, "reel", 8.6, 90, 120, -56, 50, 56, 7.4, 6, 220, {big = true})
		"reag":
			r.append({k = "sat", vx = d * 5.4, x = far - d * 330, y = -320.0, w = 1.0, h = 1.0, d = 0.0, life = 150})
			for i in 5: r.append({k = "column", x = far + [0, -40, 40, -10, 10][i], y = -180.0, w = 36.0, h = 190.0, d = 7.0, delay = 14 + i * 11, life = 12, push = 1.0})
		"kenn": r.append({k = "saturn", vy = -1.2, g = -.16, x = far, y = -95.0, w = 44.0, h = 110.0, d = 29.0, kd = 1, delay = 22, life = 74, push = 4.0, vy2 = -15.0})
		"arms": r.append({k = "lander", vy = 4.6, g = .02, x = far, y = -vh - 60, w = 120.0, h = 64.0, d = 28.0, kd = 1, life = 130, push = 8.0})
		"ruth": drop.call("gavl", [-60, 40, -20, 60, 0, -40, 0], 10, .28, 26, 28, 6, 8, 1, {w = 64.0, h = 60.0, d = 12.0, big = true, delay = 58})
		"chis": drop.call("chair", [-60, 40, -20, 60, 0, -40, 0], 10, .28, 24, 26, 6, 8, 1, {w = 60.0, h = 60.0, d = 12.0, big = true, delay = 58})
		"that": drop.call("bag", [-60, 40, -20, 60, -40, 0], 10.5, .28, 26, 26, 6.4, 8, 1, {w = 64.0, h = 60.0, d = 14.0, big = true, delay = 52})
		"gorb": drop.call("wall", [-80, 60, -30, 90, 30, 0], 9, .26, 34, 50, 7, 9, 9, {d = 12.0})
		"qeii":
			for i in 6: r.append({k = "corgi", vx = d * (10.5 + i % 3 * .5), x = x - d * (110.0 + i * 88), y = -26.0, w = 40.0, h = 28.0, d = 6.4, life = 210, push = 4.0, low = 1})
		"cast": drop.call("missile", [0, -70, 60, -20, 40, 0], 10, .24, 20, 40, 7.6, 9, 3)
		"amin": drop.call("medl", [-64, 44, -24, 64, 0, -44, 24, 0, -10], 10, .25, 22, 34, 5.6, 6, 1)
		"gadd":
			wave.call(3, "tankm", 7.6, 330, 260, -62, 110, 60, 11, 9, 290)
			r[2].kd = 1
		"ceau": wave.call(4, "agent", 8.6, 60, 105, -74, 42, 70, 8.4, 8, 210)
		"cleo": wave.call(3, "flood", 9, 120, 110, -62, 70, 66, 10, 7, 190)
		"caes": wave.call(5, "legion", 9, 60, 95, -74, 40, 70, 7, 9, 200)
		"joan": for i in 7: r.append({k = "rain", vx = d * 2.0, vy = 13.0, x = far + (i - 3) * 46.0 - d * 50, y = -vh + 20, w = 12.0, h = 40.0, d = 7.5, delay = i * 6, life = 90, push = 2.0})
		"sunt": for i in 9: r.append({k = "rain", vx = d * 2.0, vy = 14.0, x = far + (i % 5 - 2) * 48.0 - d * 46, y = -vh + 20, w = 12.0, h = 40.0, d = 6.0, delay = i * 5, life = 90, push = 2.0})
		"shak": for i in 3: r.append({k = "tornado", vx = d * (4.6 + i * .8), x = x + d * (40.0 - i * 70), y = -112.0, w = 44.0, h = 108.0, d = 10.0, life = 200, push = 6.0})
		"beet": for i in 4: r.append({k = "note", vy = 15.0, x = far, y = -vh - 20, w = 46.0 if i > 2 else 26.0, h = 46.0 if i > 2 else 26.0, d = 17.0 if i > 2 else 5.0, big = i > 2, kd = 1 if i > 2 else 0, delay = i * 13 + (8 if i > 2 else 0), life = 90, push = 1.0})
		"blac": wave.call(1, "ship", 8.5, 430, 0, -112, 130, 110, 29, 11, 210, {kd = 1})
		"wash": wave.call(1, "boat", 8.5, 430, 0, -96, 140, 92, 29, 11, 210, {kd = 1})
		"tubm": wave.call(1, "train", 10, 480, 0, -98, 150, 92, 29, 12, 210, {kd = 1})
		"muss": wave.call(1, "train", 10, 480, 0, -98, 150, 92, 27, 12, 210, {kd = 1, delay = 64, m = "late"})
		"boud": wave.call(1, "chariot", 10, 440, 0, -84, 130, 80, 29, 11, 210, {kd = 1})
		"cath": wave.call(1, "bronze", 9, 400, 0, -124, 110, 118, 29, 11, 210, {kd = 1})
		"aman": wave.call(1, "elephant", 8, 430, 0, -110, 120, 106, 29, 11, 220, {kd = 1})
		"tedd": wave.call(4, "moose", 10, 150, 150, -76, 78, 62, 9, 6, 210)
		"crom": wave.call(4, "horse", 11, 150, 150, -84, 70, 66, 8.5, 6, 210)
		"nzin": wave.call(5, "guard", 9, 60, 95, -74, 40, 70, 7, 9, 200)
		"mans": wave.call(4, "camel", 8.6, 150, 170, -84, 76, 70, 8.6, 6, 230)
		"wuze": wave.call(3, "stallion", 11.5, 160, 190, -80, 72, 64, 11, 7, 210)
		"adal": wave.call(4, "gear", 8.2, 90, 135, -64, 54, 60, 8.6, 6, 220)
		"alex": wave.call(4, "phalanx", 7.6, 80, 120, -76, 70, 70, 8.4, 8, 220)
		"eliz":
			wave.call(2, "fireship", 8.6, 430, 400, -112, 130, 110, 15, 9, 280)
			r[1].kd = 1
		"rame":
			wave.call(2, "chariot", 10, 440, 330, -84, 130, 80, 15, 9, 260, {m = "chariote"})
			r[1].kd = 1
		"newt": drop.call("apple", [-60, 40, -20, 60, 0, 0], 9, .3, 20, 20, 5, 8, 1, {w = 60.0, h = 56.0, d = 15.0, big = true, delay = 48})
		"jeff": drop.call("book", [-60, 30, -20, 60, 0, -40, 40, 0], 9, .28, 24, 22, 6, 7, 1)
		"stal": drop.call("icicle", [-64, 44, -24, 64, 0, -44, 24, 0, -10], 11, .24, 16, 40, 5.6, 6, 1)
		"napo": drop.call("ball", [0, -70, 60, -20, 40, 0], 11, .2, 20, 20, 8, 9, 2)
		"spar":
			drop.call("lava", [-60, 40, -20, 60, 0, -40, 20, 0], 9, .24, 22, 22, 5, 8, 1, {w = 44.0, h = 44.0, d = 13.0, big = true, delay = 64})
			for e in r:
				e.vx = -d * 1.6
				e.x += d * 30
		"gran":
			drop.call("ball", [0, -50, 50, -20, 30, -60, 60, 10, 0], 10, .22, 20, 20, 5.5, 8, 2)
			for e in r:
				e.vx = d * 2.5
				e.x -= d * 60
		"ikee":
			for i in 3: r.append({k = "plane", vx = d * 11.0, x = x - d * (300.0 + i * 170), y = -330.0 - (i % 2) * 46, w = 1.0, h = 1.0, d = 0.0, life = 200})
			var xs := [-60, 40, -20, 60, 0, -40, 10]
			for i in 7: r.append({k = "ball", vx = d * 2.0, vy = 9.0, g = .24, x = far - d * 50 + xs[i], y = -vh, w = 20.0, h = 20.0, d = 6.5, delay = 22 + i * 8, life = 90, push = 2.0, kd = 1 if i > 5 else 0})
		"leon":
			r.append({k = "tank", vx = d * 5.0, x = x - d * 60, y = -62.0, w = 88.0, h = 56.0, d = 14.0, kd = 1, life = 260, push = 9.0})
			for i in 3: r.append({k = "ball", vx = d * 13.0, x = x + d * 50, y = -96.0, w = 17.0, h = 17.0, d = 6.0, delay = 10 + i * 14, life = 120, push = 3.0})
		"nero": for i in 5: r.append({k = "flame", x = far + [0, -40, 40, -10, 10][i], y = -90.0, w = 36.0, h = 90.0, d = 6.6, delay = 6 + i * 11, life = 18, push = 1.0})
		"tesl": for i in 5: r.append({k = "column", x = far + [0, -40, 40, -10, 10][i], y = -180.0, w = 36.0, h = 190.0, d = 7.0, delay = 6 + i * 11, life = 12, push = 1.0})
		"doug": for i in 5: r.append({k = "wave", vx = d * 8.0, x = x + d * 40, y = -92.0, w = 26.0, h = 70.0, d = 11.0 if i > 3 else 6.0, delay = i * 9, life = 150, push = 3.0, kd = 1 if i > 3 else 0})
		"tous": for i in 5: r.append({k = "libtree", x = x + d * (110.0 + i * 88), y = -82.0, w = 52.0, h = 84.0, d = 8.4, delay = i * 8, life = 40, push = 2.0, kd = 1 if i > 3 else 0})
		"aris": for i in 8: r.append({k = "swallow", vx = d * (11.0 + i % 3), x = x - d * (120.0 + i * 74), y = -[128.0, 70.0, 104.0, 40.0, 132.0, 86.0, 116.0, 60.0][i], w = 28.0, h = 20.0, d = 5.2, life = 200, push = 3.0, kd = 1 if i > 6 else 0})
		"frid": for i in 6: r.append({k = "flora", x = x + d * (90.0 + i * 78), y = -60.0, w = 48.0, h = 70.0, d = 7.4, delay = i * 6, life = 26, push = 2.0, kd = 1 if i > 4 else 0})
		"tomo": for i in 5: r.append({k = "slash", vx = d * 13.0, x = x + d * 40, y = -60.0 - i % 3 * 42, w = 44.0, h = 30.0, d = 7.0, delay = i * 7, life = 100, push = 4.0})
		"linc": for i in 4: r.append({k = "crack", x = x + d * (90.0 + i * 120), y = -46.0, w = 62.0, h = 58.0, d = 12.0, delay = i * 7, life = 22, push = 5.0, kd = 1, vy2 = -12.0})
		"cura": drop.call("plinth", [-70, 60, -30, 90, 0, 30], 10, .26, 30, 34, 7, 8, 9, {d = 12.0})
		"curi": for i in 4: r.append({k = "glow", vx = d * 2.4, x = x + d * 170, y = -95.0, w = 120.0, h = 100.0, d = 9.0, delay = i * 13, life = 20, push = 2.0})
	return r
func take(b: Dictionary, k: String) -> bool:
	if b.get(k, 0) > 0:
		b[k] = 0
		return true
	return false
func leap(o: FS, vy: float, vx: float):
	set_(o, "jump")
	o.vy = vy
	o.vx = vx
	o.y = -1
	o.mv = {}
	o.used = false
	o.an = 0
func step(o: FS, r: FS):
	if mode != "adv": adv.reach(o)
	var I := o.I
	var b := o.buf
	if o.n == 0 and rule == "noblock": I.b = 0
	if o.n == 0 and rule == "nospecial" and live():
		b.s = 0
		b.x = 0
	if o.champ and t % 4 == 0 and o.st != "statue": fx.append({x = o.x + randf_range(-34, 34), y = o.y + randf_range(-150, -4), vx = randf_range(-.3, .3), vy = randf_range(-1.6, -.6), l = randf_range(18, 30), col = Color("#ffd76a"), r = randf_range(1.6, 3.2), star = false})
	o.t += 1
	if o.inv > 0: o.inv -= 1
	if o.ct > 0:
		o.ct -= 1
		if o.ct == 0: o.combo = 0
	if live(): o.en = minf(100, o.en + .035)
	var act := live() or phase == "finish" and o.st != "daze"
	var near := int(signf(r.x - o.x)) if r.x != o.x else o.f
	var L: bool = I.get("l", 0)
	var Rr: bool = I.get("r", 0)
	var Uu: bool = I.get("u", 0)
	var Dn: bool = I.get("d", 0)
	var Bk: bool = I.get("b", 0)
	var el := L and not o.il
	var er := Rr and not o.ir
	o.il = L
	o.ir = Rr
	if o.dc > 0: o.dc -= 1
	o.rl += 1
	if o.y == 0 and not o.st in ["fly", "held"]: o.jg = 0
	var fight := live()
	if o.st in FREE and act:
		o.f = near
		o.low = Dn
		if o.bs > 0:
			o.bs -= 1
			o.vx *= .85
		elif b.get("x", 0) > 0 and o.en >= 100 and fight:
			take(b, "x")
			do_super(o, r)
		elif b.get("s", 0) > 0 and (o.en >= 25 or phase == "finish"):
			take(b, "s")
			do_special(o)
		elif b.get("t", 0) > 0 and not Uu:
			take(b, "t")
			set_(o, "grab")
			snd.play("whoosh", 1, .7)
		elif o.st == "block" and Bk and (el or er) and o.dc <= 0 and fight:
			set_(o, "dodge")
			o.dd = 1 if er else -1
			o.inv = 16
			o.dc = 46
			snd.play("dodge")
			dust(o.x, 4)
			did(o, "dodge")
		elif take(b, "p"): start(o, "up" if Dn else "punch")
		elif take(b, "k"): start(o, "low" if Dn else "kick")
		elif Bk:
			if o.st != "block":
				set_(o, "block")
				o.pb = o.rl
			o.rl = 0
			o.vx = 0
			if o.t == 14: did(o, "block")
		elif Uu:
			leap(o, -16.5, (1 if Rr else (-1 if L else 0)) * 5.6)
			snd.play("jump")
		elif Dn:
			if o.st != "crouch": set_(o, "crouch")
			o.vx = 0
		else:
			if o.st != "idle": set_(o, "idle")
			o.vx = (int(Rr) - int(L)) * (o.go if o.go else o.d.spd)
			if o.vx and o.t % 19 == 9 and fight:
				var q: String = D.floor[stage][0]
				snd.play("step_" + q)
				if q in ["sand", "snow", "soil"]: dust(o.x - signf(o.vx) * 14, 2, .55)
			if o.vx * o.f < 0: o.vx *= .82
	elif o.st in FREE:
		o.vx = 0
		o.f = near
		if o.st != "idle": set_(o, "idle")
	else: match o.st:
		"atk":
			var m := o.mv
			o.vx *= .8
			if m.get("id") == "kick" and o.t < 8: o.vx = o.f * 2
			if not o.hit and o.t > m.s and o.t <= m.s + m.n:
				var x1: float = o.x + o.f * m.w
				if hitbox([minf(o.x, x1), m.y[0], maxf(o.x, x1), m.y[1]], body(r)) and hurt(r, o, m, r.x - o.f * 14, clampf((m.y[0] + m.y[1]) / 2, -150, -20) + r.y * .5):
					o.hit = true
					if m.get("id") and not m.get("sp"): did(o, m.id)
			if o.hit and o.t > m.s + 2 and act:
				if b.get("x", 0) > 0 and o.en >= 100 and fight:
					take(b, "x")
					do_super(o, r)
				elif b.get("s", 0) > 0 and o.en >= 25 and m.rank < 3:
					take(b, "s")
					do_special(o)
				elif b.get("k", 0) > 0 and m.rank < 2:
					take(b, "k")
					start(o, "low" if Dn else "kick")
					o.vx = o.f * 6
				elif b.get("p", 0) > 0 and Dn and m.p != "up" and m.rank < 3:
					take(b, "p")
					start(o, "up")
					o.vx = o.f * 11
				elif b.get("p", 0) > 0 and m.rank < 2 and o.combo < 4:
					take(b, "p")
					start(o, "punch")
					o.vx = o.f * 4
				elif m.p == "up" and Uu and not m.get("sp"): leap(o, -17.5, o.f * 3.4)
			if o.st == "atk" and o.mv == m and o.t > m.s + m.n + m.r: set_(o, "idle")
		"jump":
			if not o.used and act and (take(b, "k") or take(b, "p")):
				o.used = true
				o.hit = false
				o.at = o.t
			if o.used and not o.hit and o.t - o.at > 4 and o.t - o.at < 22:
				var x1 := o.x + o.f * 92
				if hitbox([minf(o.x, x1), o.y - 115, maxf(o.x, x1), o.y + 10], body(r)) and hurt(r, o, D.moves.air, r.x - o.f * 14, o.y - 60):
					o.hit = true
					did(o, "jumpk")
			if o.used and o.hit and o.an < 1 and o.t - o.at > 9 and act and (take(b, "k") or take(b, "p")):
				o.an += 1
				o.at = o.t
				o.hit = false
				o.vy = minf(o.vy, -5)
		"cast":
			o.vx = 0
			if o.t == 12 and o.fire.is_valid():
				var c := o.fire
				o.fire = Callable()
				c.call()
			if o.t > 32: set_(o, "idle")
		"dash":
			var m := o.dash
			o.vx = o.f * m.v
			if not o.hit and o.t > 4 and absf(r.x - o.x) < 88 and body(r) != null and r.y > -110 and hurt(r, o, m, r.x, -95 + r.y):
				o.hit = true
				o.t = m.n + 1 if r.st == "statue" else m.n - 3
			if o.t > m.n:
				o.vx *= .6
				set_(o, "atk")
				o.an_ = "rush"
				o.mv = D.moves.punch.duplicate()
				o.mv.merge({p = "rush", s = -1, n = 0, r = 13, rank = 3}, true)
				o.hit = true
		"grab":
			o.vx = o.f * 3.4 if o.t < 7 else 0.0
			if o.t > 4 and o.t < 11 and absf(r.x - o.x) < o.kit.grab and r.y == 0 and r.st in ["idle", "crouch", "block", "atk", "cast", "grab"] and r.inv <= 0 and fight:
				if r.buf.get("t", 0) > 0 or r.st == "grab" or (mode != "two" and r.n and mode != "practice" and randf() < [.04, .16, .34][lvl]):
					r.buf.t = 0
					for q in [o, r]:
						set_(q, "idle")
						q.bs = 14
					o.vx = -o.f * 9
					r.vx = o.f * 9
					spark((o.x + r.x) / 2, -110, Color("#fff6e6"), 7)
					snd.play("block")
					say("", "Throw escaped", 40)
				else:
					set_(o, "toss")
					set_(r, "held")
					r.f = -o.f
					r.buf.clear()
					snd.play("grab")
			if o.st == "grab" and o.t > 26: set_(o, "idle")
		"toss":
			o.vx = 0
			o.inv = 3
			if r.st == "held":
				if o.t < 13:
					r.x += (o.x + o.f * 50 - r.x) * .4
					r.y = -o.t * 1.2
				elif o.t < 23:
					var a := (o.t - 12) / 11.0 * PI
					r.x = o.x + o.f * 50 * cos(a)
					r.y = -16 - 150 * sin(a)
				else:
					r.x = clampf(o.x - o.f * 50, B0, B1)
					r.y = -14
					r.hp = maxf(1 if mode == "practice" else 0, r.hp - o.d.pow * 12 * o.kit.toss)
					o.en = minf(100, o.en + 16)
					r.en = minf(100, r.en + 10)
					set_(r, "fly")
					r.vx = -o.f * 6
					r.vy = 3
					r.jg = 9
					o.f = -o.f
					shake = 10
					freeze = 6
					snd.play("kick", 1.1)
					chips(r.x, 7)
					buzz(45)
					did(o, "throw")
			if o.t > 38: set_(o, "idle")
		"held":
			o.vx = 0
			o.vy = 0
			if r.st != "toss":
				set_(o, "fly")
				o.vy = 0
			for k in b: if b[k] > 0: b[k] -= 1
			return
		"dodge":
			o.vx = o.dd * (9.6 if o.t < 15 else 3.0)
			if o.t > 19: set_(o, "idle")
		"daze", "win":
			o.vx = 0
			if r.st != "held" and absf(r.x - o.x) > 8: o.f = near
		"hit":
			o.vx *= .86
			if o.t > o.stun: set_(o, "idle")
		"down":
			o.vx *= .85
			if o.t > 24 and o.hp > 0: set_(o, "up")
		"up":
			o.inv = 14
			if o.t > 26: set_(o, "idle")
		"fly": pass
		_: o.vx = 0
	if o.y < 0 or o.vy < 0:
		o.vy += .78 * (.6 if stage == "moon" else 1.0)
		o.y += o.vy
		if o.y >= 0 and o.st == "fly" and o.vy > 7 and not o.bnc:
			# a hard fall bounces once before the body settles
			o.bnc = true
			o.y = -1
			o.vy = -minf(4.6, o.vy * .34)
			o.vx *= .7
			shake = maxf(shake, 7)
			dust(o.x, 7, 1.1)
			snd.play("fall", .8, 1.1)
		elif o.y >= 0:
			o.y = 0
			o.vy = 0
			o.bnc = false
			if o.st == "fly":
				set_(o, "down")
				shake = maxf(shake, 6)
				dust(o.x, 9, 1.25)
				ring(o.x, .8, Color(1, .9, .7))
				snd.play("fall")
				if phase == "ko": cc("body hits the ground")
			elif o.st == "jump":
				set_(o, "idle")
				dust(o.x, 3, .8)
				snd.play("land")
	o.x += o.vx
	for k in b: if b[k] > 0: b[k] -= 1

# ---------- body language ----------
const LG := [1.0, .7, 1.0, 1.0, 1.0, 1.0, .85, .8, .9, .9, .75, 1.1, 1.0]
func wob(o: FS, a: float, b: float) -> float: return sin(t * a + o.n * 2.3 + b)
# a real step: legs swing from the hip, knees bend on the way forward, arms swing the other way
func stride(o: FS, p: Array, run: float, arms: bool):
	var amp := lerpf(25, 41, run)
	var len := lerpf(176, 330, run)
	o.ph = wrapf(o.ph + o.vx * o.f * TAU / len, 0, TAU)
	for q in [[4, 5, 0.0], [2, 3, PI]]:
		var a: float = o.ph + q[2]
		var th := lerpf(4, 12, run) + amp * sin(a)
		p[q[0]] = th
		p[q[1]] = th - 7 - lerpf(46, 88, run) * maxf(0, cos(a + .25)) - 8 * run
	p[12] = 0.0
	if arms:
		p[0] = lerpf(2, 15, run)
		p[1] = -lerpf(1, 9, run)
		for q in [[8, 9, PI], [6, 7, 0.0]]:
			var a := lerpf(3, -4, run) + lerpf(24, 44, run) * sin(o.ph + q[2])
			p[q[0]] = a
			p[q[1]] = a + lerpf(22, 84, run)
		p[10] = 48 + 14 * sin(o.ph) + 40 * run
		p[11] = 9 * sin(o.ph)
# ---------- recorded movement: which clip, which frame, how much of it ----------
const REAL := {jab = "jab", punch = "cross", hook = "hook", body = "body", haymaker = "over", palm = "reverse", palm2 = "jab2", flick = "cut2", stab = "cross", thrust = "cross", bash = "hook", slash = "cut", swing = "over", sweepArm = "hookr", lunge = "oi", twoCut = "cut2", chop = "over", kick = "round", snap = "front", side = "side", stomp = "push", low = "sweep", up = "upr"}
func real(o: FS):
	var c := ""
	var w := 1.0
	var u := 1.0
	var z := 0.0
	var T := float(o.t)
	Fighter3.moves()
	match o.st:
		"atk":
			var j := o.an_ if o.an_ else String(o.mv.p)
			if o.mv.p == "up" or o.mv.p == "low": j = o.mv.p
			c = REAL.get(j, "")
			if c:
				var m: Array = Fighter3.MV[c]
				var tc: float = o.mv.s + 2
				var te: float = o.mv.s + o.mv.n + o.mv.r
				var a0 := maxf(0, m[2] - tc * 3.0)
				if T <= tc: o.mf = lerpf(a0, m[2], pow(T / tc, 1.25))
				else: o.mf = lerpf(m[2], minf(m[1] - 1, m[2] + (te - tc) * 2.4), (T - tc) / (te - tc))
				w = clampf((te + 1 - T) / 6.0, 0, 1)
				# step in or lean away, so the fist or foot stops at the body and not behind it
				var e: FS = foe_of(o)
				var gap := absf(e.x - o.x) / 12.4 if e else 9.0
				z = clampf(gap - 1.1 - m[4] * 8.3, -3.4, 2.6) * (smoothstep(0, tc, T) if T <= tc else 1 - smoothstep(tc + 3, te, T))
		"jump":
			if o.used and T - o.at < 26:
				c = "fly"
				o.mf = clampf(12 + (T - o.at) * 2.0, 0, 50)
				w = clampf((26 - T + o.at) / 7.0, 0, 1)
		"fly":
			if o.mc != "slip" and o.mc != "rug" or T <= 1: c = "slip" if o.vy < -6.5 and o.hp > 0 else "rug"
			else: c = o.mc
			var b: float = {slip = 38.0, rug = 6.0}[c]
			o.mf = minf(b + T * {slip = 1.15, rug = .8}[c], {slip = 74.0, rug = 27.0}[c])
		"down":
			c = "rug" if o.mc != "slip" else "slip"
			o.mf = {slip = 76.0, rug = 28.0}[c] + T * 1.6
		"up":
			c = "getup"
			o.mf = lerpf(18, 214, T / 26.0)
			w = clampf((28 - T) / 6.0, 0, 1)
		"idle":
			if absf(o.vx) > .5 and phase != "select":
				var fwd := o.vx * o.f > 0
				c = "run" if absf(o.vx) > 5.8 else ("walk" if fwd else "wback")
				var m: Array = Fighter3.MV[c]
				if o.mc != c: o.mf = 0.0
				o.mf = fmod(o.mf + absf(o.vx) / (12.4 * 8.3 * m[3]) * 60.0, m[1])
				u = 1.0 if o.go > 0 else .12
	o.mz += (z - o.mz) * .6
	if c == "":
		o.mw = maxf(0, o.mw - .2)
		return
	o.mu = u
	if o.mc != c or o.mw < .01:
		o.mc = c
		if o.st == "idle": o.seq += 1
	o.mw = w if o.st in ["fly", "down", "up"] else move_toward(o.mw, w, .34)
func target(o: FS):
	real(o)
	if o.st == "gone" or o.st == "statue" and o.turn > .5: return
	# everyone but the fencers stands with the left foot in front, like a boxer
	var lead: bool = D.styleOf.get(o.d.id, "") != "fence"
	var p: Array = o.kit.idle
	var s := .13
	var c := .72
	var rot := 0.0
	var rs := .25
	var plant := true
	var lz := 0.0
	var dip := 0.0
	var T := o.t
	match o.st:
		"idle":
			p = p.duplicate()
			var w := absf(o.vx) > .5 and phase != "select"
			var d := signf(o.vx * o.f)
			var b := wob(o, .09, 0)
			var q := wob(o, .047, 1)
			var z := wob(o, .031, 2)
			p[0] += 1.6 * b + (d * 7 if w else 0.0)
			p[1] += 1.2 * q - (d * 4 if w else 0.0)
			p[6] += 3 * q
			p[7] += 5 * b + 3 * z
			p[8] += 3 * z
			p[9] += 5 * wob(o, .09, .8)
			p[10] += 6 * wob(o, .07, 1.4)
			p[11] += 3.5 * q + (6 * sin(T / 5.0) if w else 0.0)
			lz = .45 * z + (d * .5 if w else 0.0)
			dip = .12 + .12 * b
			var free_ := not tale.is_empty() or o.go > 0
			if w:
				lead = false
				stride(o, p, clampf((absf(o.vx) - 4.6) / 2.6, 0, 1), free_)
				s = .5
				c = .42
				plant = false
				dip = 0.0
			elif free_:
				# nobody to fight: stand like a person, not like a fencer
				lead = false
				p = [1.5 * b, 1.0 * q, -8.0, -13.0, 10.0, -3.0, 4 + 2 * q, 18 + 3 * b, 6 + 2 * q, 22 + 3 * b, 40 + 4 * z, 3.0 * q, 0.0]
				dip = 0.0
		"drive":
			# standing in a racing cart, leaning into the reins
			var w := sin(T * .8)
			p = [13 + 3 * w, -2.0 - 2 * w, 8.0, -20.0, -10.0, -30.0, 50 + 3 * w, 86 + 4 * w, 56 - 3 * w, 92 - 4 * w, 150.0, 0.0, 0.0]
			s = .4
			plant = false
			lead = false
			dip = 0.0
		"ride":
			# up in the saddle, moving with the animal
			var w := sin(T * .21)
			p = adv.SIT.duplicate()
			p[0] += 5 * w - o.vy * .8
			p[1] += 4 * w
			p[6] += 8 * w
			p[8] += 8 * w
			s = .5
			plant = false
			lead = false
			dip = 0.0
		"crouch":
			p = P.crouch
			s = .2
		"block":
			p = P.block
			if o.low:
				p = P.crouch.duplicate()
				for i in range(6, 12): p[i] = P.block[i]
			s = .3
			c = .6
			lz = -.4
			dip = .35
		"atk":
			var m := o.mv
			var j := o.an_ if o.an_ else String(m.p)
			var a := "rush" if j == "rush" else j + "0"
			var e: float = m.s + m.n
			var wind: bool = T <= m.s - 2
			p = P[a] if wind else (P[j] if T <= e + 1 else (P[j + "2"] if T <= e + 7 and P.has(j + "2") else p))
			var hit: bool = not wind and T <= e + 1
			s = .42 if wind else (.58 if hit else .16)
			c = .5 if hit or wind else .68
			if m.p in ["kick", "low"]:
				plant = T > e + 6
				lead = lead and T > e + 7
			lz = -.7 if wind else ({punch = 1.5, chop = 1.9, up = .7, kick = .5}.get(m.p, .4) if T <= e + 5 else 0.0)
			dip = .3 if wind else (.45 if hit and m.p != "up" else .15)
		"jump":
			p = P.air if o.used and T - o.at < 24 else P.jump
			s = .3
			c = .6
			plant = false
		"cast":
			p = P.chop0 if T < 9 else P.cast
			s = .34
			c = .6
			lz = -.8 if T < 9 else 1.0
			dip = .3
		"dash":
			p = P.rush.duplicate()
			var q := sin(T * .75) * 46
			p[2] = -10 - q
			p[3] = -50 - maxf(0, q) * .8
			p[4] = 20 + q
			p[5] = -34 + minf(0, q) * .6
			s = .45
			c = .5
			plant = false
		"hit":
			p = P.gut if o.hk else (P.hit if T < 9 else P.stagger)
			s = .3
			c = .66
			lz = -1
			dip = .3
		"fly":
			p = P.fly.duplicate()
			for i in range(6, 10): p[i] += 16 * sin(T * .5 + i * 1.3)
			rot = .42 if o.vy < 0 else .8
			s = .2
			plant = false
		"down":
			p = P.down.duplicate()
			if T < 14: for i in range(2, 10): p[i] += (14 - T) * 1.8 * sin(i * 2 + T * .5)
			rot = 1
			rs = .4
			s = .22
			c = .62
			plant = false
		"up":
			p = P.crouch
			s = .2
			plant = false
		"grab":
			p = P.grab
			s = .45
			c = .5
			lz = 1.6 if T < 12 else .3
			dip = .35
		"toss":
			p = P.grab if T < 13 else (P.heave if T < 23 else (P.slam if T < 33 else p))
			s = .4
			c = .55
			lz = -.2 if T < 23 else .8
			dip = .4
		"held":
			p = P.held.duplicate()
			for i in range(2, 10): p[i] += 14 * sin(T * .5 + i * 1.7)
			rot = clampf((T - 10) / 12.0, 0, 1) * .7
			rs = .4
			s = .3
			plant = false
		"dodge":
			p = P.dodge
			s = .42
			c = .55
			plant = false
			lz = o.dd * o.f * 1.2
		"win":
			p = P[o.kit.wins[(rnd + o.i) % o.kit.wins.size()]].duplicate()
			p[0] += 1.5 * wob(o, .08, 0)
			p[9] += 5 * wob(o, .1, 1)
			p[10] += 6 * wob(o, .1, 0)
			s = .07
			c = .8
		"daze", "statue":
			p = P.daze.duplicate()
			p[0] += wob(o, .08, 0) * 13
			p[1] += wob(o, .08, 1) * 9
			p[11] = wob(o, .05, 0) * 14
			lz = wob(o, .06, 2) * 1.1
			s = .09
			c = .8
			dip = .6
	var v := o.pv
	if lead and not o.st in ["dash", "jump", "daze"]: p = [p[0], p[1], p[4], p[5], p[2], p[3]] + p.slice(6)
	for i in 13:
		v[i] = (v[i] + (p[i] - o.pose[i]) * s * LG[i]) * (minf(.86, c + .12) if i == 10 else c)
		o.pose[i] += v[i]
	# an elbow only bends one way
	for i in [6, 8]:
		if o.pose[i + 1] < o.pose[i]:
			o.pose[i + 1] = o.pose[i]
			v[i + 1] = maxf(v[i + 1], v[i])
	o.rot += (rot - o.rot) * rs
	if o.y < 0: o.air = true
	elif o.air:
		o.air = false
		if o.st != "down": o.vd += .42
		v[0] += 5
		v[6] -= 6
		v[8] -= 6
	o.vz = (o.vz + (lz - o.lz) * .2) * .68
	o.lz += o.vz
	o.vd = (o.vd + (dip - o.dip) * .18) * .7
	o.dip += o.vd
	o.pk += ((1.0 if plant and o.y >= 0 else 0.0) - o.pk) * (.3 if plant else .6)
	if F3[o.n]: F3[o.n].steps(o.x, o.f, o.vx, o.pk > .08)

# ---------- computer opponent ----------
func cpu(o: FS, r: FS):
	var I := o.I
	var L := lvl
	var d := absf(r.x - o.x)
	var fw := "r" if r.x > o.x else "l"
	var bk := "l" if fw == "r" else "r"
	if phase == "finish":
		for k in ["b", "d", "u", "l", "r"]: I[k] = 0
		if r.st == "daze" and pt > 50:
			if d > 90 and o.d.id in ["caes", "joan", "linc", "tedd", "wash"] or d > 340: I[fw] = 1
			else: o.buf.s = 5
		return
	if o.st == "held": return
	if d < 90 and r.st == "block" and o.st in FREE and randf() < [.008, .03, .07][L]:
		o.buf.t = 6
		I.b = 0
		return
	var threat := r.st in ["atk", "dash"] and d < 175 and not r.hit or r.st == "jump" and r.used and d < 150
	if not threat: for e in ents: if e.n != o.n and e.delay <= 0 and absf(e.x - o.x) < 150: threat = true
	if threat:
		if not o.thr:
			o.thr = true
			o.will = randf() < [.18, .5, .82][L]
			o.lowb = bool(r.mv.get("low", 0)) and randf() < [.2, .6, .9][L]
		if o.will:
			I.l = 0
			I.r = 0
			I.u = 0
			if o.st == "block" and o.t > 2 and o.dc <= 0 and randf() < [.004, .02, .05][L]: I[fw if randf() < .5 else bk] = 1
			I.b = 1
			I.d = int(o.lowb)
			return
	else:
		if o.thr:
			I.b = 0
			I.d = 0
		o.thr = false
	if o.st == "atk" and o.hit and randf() < [.03, .1, .22][L]:
		var q: String = o.mv.get("p", "")
		if q in ["kick", "punch"] and randf() < [.1, .3, .5][L]:
			I.d = 1
			o.buf.p = 6
		elif q == "up":
			I.u = 1
			o.buf.k = 9
		else: o.buf["x" if o.en >= 100 else ("s" if o.en >= 25 and randf() < .4 else "k")] = 6
	o.cd -= 1
	if o.cd > 0: return
	var cr: Array = [[20, 42], [10, 24], [5, 14]][L]
	o.cd = randi_range(cr[0], cr[1])
	for k in ["l", "r", "u", "d", "b"]: I[k] = 0
	var r_ := randf()
	if o.en >= 100 and d < 420 and r_ < .5:
		o.buf.x = 8
		return
	if d > 250:
		if r_ < .62: I[fw] = 1
		elif r_ < .8 and o.en >= 25: o.buf.s = 8
		elif r_ < .9:
			I[fw] = 1
			I.u = 1
		else: I.b = 1
	elif d > 112:
		if r_ < .55: I[fw] = 1
		elif r_ < .67:
			I[fw] = 1
			I.u = 1
		elif r_ < .8 and o.en >= 25: o.buf.s = 8
		elif r_ < .9: o.buf.k = 8
		else: I[bk] = 1
	else:
		if d < 90 and r_ < .09: o.buf.t = 8
		elif r_ < .34: o.buf.p = 8
		elif r_ < .58: o.buf.k = 8
		elif r_ < .72:
			I.d = 1
			o.buf.k = 8
		elif r_ < .82:
			I.d = 1
			o.buf.p = 8
		elif r_ < .9: I[bk] = 1
		else: I.b = 1
	if o.st == "jump" and d < 140: o.buf.k = 8

# ---------- clock ----------
func tick():
	t += 1
	if roar > 0: roar -= 1
	shake *= .86
	if dark > 0: dark -= 1
	ui.tick()
	for o in f: o.keep()
	if mode != "adv" and phase == "fight": adv.scorch()
	for o in f:
		if o.st == "statue" and o.turn < 1: o.turn = minf(1, o.turn + .011)
		o.dm += ((clampf(1.05 - o.hp / 100.0, 0, 1) if phase != "select" else 0.0) - o.dm) * .04
	if tale:
		tale_tick()
		for i in mini(2, f.size()):
			var o := f[i]
			if o.st in ["gone", "statue"]: continue
			o.t += 1
			if o.st in ["down", "fly", "hit"]: o.t = mini(o.t, 60)
			target(o)
			F3[i].spring(0, t + i * 40)
		return
	if phase in ["walk", "scene"]:
		if freeze > 0:
			freeze -= 1
			return
		adv.tick()
		move_ents()
		return
	if phase in ["select", "over", "ending"]:
		dark = 0
		for o in f: target(o)
		return
	for o in f:
		if o.said > 0: o.said -= 1
		if o.flash > 0: o.flash -= 1
	if freeze > 0:
		freeze -= 1
		return
	var a := f[0]
	var b := f[1]
	if mode != "two" and phase in ["fight", "finish"] and (mode != "practice" or ui.dummy_fights): cpu(b, a)
	if auto: cpu(a, b)
	step(a, b)
	step(b, a)
	if body(a) != null and body(b) != null and absf(a.x - b.x) < 76 and absf(a.y - b.y) < 120:
		var s := 1 if a.x <= b.x else -1
		var q := (76 - absf(a.x - b.x)) / 2
		a.x -= s * q
		b.x += s * q
	var mx := 672.0
	if absf(a.x - b.x) > mx:
		var m := (a.x + b.x) / 2
		var s := signf(a.x - b.x)
		a.x = m + s * mx / 2
		b.x = m - s * mx / 2
	for o in f: o.x = clampf(o.x, B0, B1)
	move_ents()
	for o in f: target(o)
	flow()
	for i in 2:
		var o := f[i]
		if o.st != "statue": F3[i].spring(o.vx * o.f * .6 + (2 if o.st == "jump" else 0), t + i * 40)
		else: o.t += 1

func move_ents():
	for e in ents:
		if e.delay > 0:
			e.delay -= 1
			continue
		e.life -= 1
		e.age += 1
		e.vy += e.g
		e.x += e.vx
		e.y += e.vy
		for o in (f.slice(0, 2) if e.get("all") else ([f[0]] if e.n else f.slice(1)) if phase != "walk" else ([f[0]] if e.n else f.slice(2, 4))):
			if e.hs.has(o.n) or e.d <= 0 or not hitbox([e.x - e.w, e.y - e.h, e.x + e.w, e.y + e.h], body(o)) or not hurt(o, e.o, e.hv, o.x, clampf(e.y, -150, -20)): continue
			e.hs[o.n] = 1
			if not e.k in ["flood", "legion", "column", "crack", "glow", "tornado", "ship", "moose", "train", "tank", "boat", "horse", "flame", "plane", "guard", "chariot", "bronze", "flora", "obelisk", "phalanx", "libtree", "camel", "elephant", "stallion", "fireship", "gear"]: e.life = 0
		if e.y > -8 and e.vy > 0:
			spark(e.x, -8, Color("#fff6e6"), 6)
			shake = maxf(shake, 5)
			e.life = 0
		for q in ents:
			if q.n != e.n and not q.sup and not e.sup and q.life > 0 and e.life > 0 and absf(q.x - e.x) < 40 and absf(q.y - e.y) < 40:
				q.life = 0
				e.life = 0
				spark(e.x, e.y, Color.WHITE, 12)
	ents = ents.filter(func(e): return e.life > 0 and e.x > -900 and e.x < 2200)
	for p in fx:
		p.l -= 1
		if not p.star:
			p.x += p.vx
			p.y += p.vy
			if p.r > 12:
				p.vx *= .93
				p.vy = p.vy * .93 - .03
			else: p.vy += .4
	fx = fx.filter(func(p): return p.l > 0)

func jaw_of(o: FS) -> float:
	if o.st in ["hit", "fly"]: return .7
	if o.st == "atk" and o.t < 16 or o.st == "dash": return .75
	if o.st == "cast": return .9
	if o.said > 8: return maxf(0, sin(t * .55) * .55 + sin(t * .93) * .4)
	return .4 if o.st == "daze" else .02
func shot_for() -> Dictionary:
	var a := f[0]
	var b := f[1]
	var vs := get_viewport().get_visible_rect().size
	var vw := clampf(440 * vs.x / vs.y, 480, 1000)
	if phase == "select": return {x = 650 / U, w = vw * 1.22 / U, y = 0.0, k = .1}
	if phase == "ending": return {x = (a.x + 90) / U, w = 34.0, y = 9.0, k = .06}
	var mid := (a.x + b.x) / 2
	var far := maxf(0, -minf(a.y, b.y) - 60) * .5
	var zw := clampf(absf(a.x - b.x) + 430 + far, vw * .76, vw * 1.06)
	var cx := clampf(mid, B0 - 105 + zw / 2, B1 + 105 - zw / 2)
	var wide := {x = cx / U, w = zw / U, y = 0.0, k = .05 if zw / U < CM.w else .16}
	var near := func(o: FS, z: float, h: float, k: float): return {x = o.x / U + o.f * 1.6, w = vw / U / z, y = h, k = k}
	if mode == "adv" and phase in ["walk", "scene"]: return adv.shot(vw, near)
	if phase == "intro" and t0 and pt < t0 - 14:
		if mode == "adv": return near.call(b, 1.9, 15.6, .09)
		if pt < 104: return near.call(a, 2.2, 17.2, .07)
		if pt < 204: return near.call(b, 2.2, 17.2, .07)
	if dark > 4 and freeze > 0: return near.call(a if a.st == "cast" else b, 1.75, 11.0, .16)
	if (phase == "end" or phase == "over" or phase == "ko" and final) and pt > 40 and win:
		for o in f: if o.st == "statue" and pt < 95: return near.call(o, 1.22, 13.5, .06)
		return near.call(win, 1.75, 12.5, .05)
	if slo > 0: return {x = mid / U, w = wide.w / 1.22, y = 9.5, k = .12}
	return wide
# ---------- statue room ----------
const GAP := 27.0
const SPOSE := ["win", "win1", "up", "win1", "win", "up", "win1", "chop0"]
var gi := 0
var ga := 0.0
var gheld := false
var gwait := 0.0
var won := -1
var stat := {}
var gtok := 0
static func tier(n: int) -> int: return 3 if n >= 5 else (2 if n >= 3 else 1)
func enter_room(i := -1):
	while loading: await get_tree().process_frame
	phase = "gallery"
	paused = false
	ents = []
	fx = []
	fxn.clear()
	dark = 0
	slo = 0
	freeze = 0
	shake = 0
	roar = 0
	say("")
	for b in F3: if b: b.visible = false
	if i < 0:
		i = 0
		for k in roster.size():
			if sv.own.has(roster[k].id):
				i = k
				break
	gi = i
	stage = "museum"
	var p := "res://stages/museum.scn"
	ResourceLoader.load_threaded_request(p, "", true)
	ui.load_bar(.3)
	while ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: await get_tree().process_frame
	arena.open(stage)
	arena.scene.position = Vector3.ZERO
	if not arena.scene.has_node("More"):
		# the hall goes on past the first thirty-nine pedestals
		var more: Node3D = load(p).instantiate()
		more.name = "More"
		more.position = Vector3(39 * GAP, -.03, -.04)
		arena.scene.add_child(more)
	ui.load_bar(-1)
	snd.theme("museum")
	cc("music: " + D.music.museum, 160)
	shown = false
	ui.show_phase()
	visit(i)
func visit(i: int):
	gi = posmod(i, roster.size())
	ga = 0
	ui.gallery()
	gtok += 1
	var me := gtok
	var want := []
	for k in [gi, gi - 1, gi + 1]: if k >= 0 and k < roster.size() and sv.own.has(roster[k].id): want.append(k)
	for k in stat.keys():
		if not k in want:
			stat[k].queue_free()
			stat.erase(k)
	for k in want:
		if stat.has(k): continue
		var id: String = roster[k].id
		var out := []
		var j := WorkerThreadPool.add_task(func(): out.append_array(Fighter3.unpack(id)))
		while not WorkerThreadPool.is_task_completed(j): await get_tree().process_frame
		WorkerThreadPool.wait_for_task_completion(j)
		if me != gtok or phase != "gallery": return
		if stat.has(k): continue
		var m := Fighter3.new()
		add_child(m)
		m.setup(id, D.cape.has(id), out)
		m.look_param("stone", tier(sv.own[id]))
		m.pose(P[SPOSE[k % SPOSE.size()]], {rot = 0.0, jaw = 0.0, breath = 0.0, look = -6.0, plant = 0.0, dip = 0.0, sz = 0.0})
		stat[k] = m
func items_off():
	for b in F3: if b: b.visible = false
	ents = []
	fx = []
	fxn.clear()
func leave_room():
	gtok += 1
	for k in stat: stat[k].queue_free()
	stat.clear()
	packs.clear()
func room_frame(dt: float):
	t += 1
	ui.tick()
	if gheld: gwait = 2.5
	else:
		gwait -= dt
		if gwait < 0: ga = wrapf(ga, -PI, PI) * pow(.04, dt)
	for k in stat: stat[k].transform = Transform3D(Basis(Vector3.UP, .42 + (ga if k == gi else 0.0)), Vector3(Arena.CX + k * GAP, 4.9, 0))
	var vs := get_viewport().get_visible_rect().size
	var x := Arena.CX + gi * GAP
	var H := 34.0
	var w := H * vs.x / vs.y
	var k := 1.0 if not shown else 1 - pow(.0025, dt)
	shown = true
	CM.x += (x - CM.x) * k
	CM.w += (w - CM.w) * k
	CM.y = 0
	var dist: float = CM.w / 2 / .325
	cam.position = Vector3(CM.x, 12, dist)
	var q := 2 / dist
	cam.set_frustum(CM.w * vs.y / vs.x * q, Vector2(0, (-7.5 - 12 + H / 2) * q), 2, 1800)
	arena.pt.position.x = CM.x
	arena.env.tonemap_exposure += (arena.ex * .74 - arena.env.tonemap_exposure) * .2
	arena.tick(0)
func fight_statue():
	var i := gi
	leave_room()
	mode = "single"
	if pick[0] == i:
		for k in roster.size():
			if k != i and is_open(roster[k].id):
				pick[0] = k
				break
	pick[1] = i
	ladder = []
	begin_match()

func _process(dt: float):
	if phase == "gallery":
		if not loading: room_frame(dt)
		return
	if phase == "camp":
		ui.tick()
		return
	if f.size() < 2 or F3[0] == null or loading: return
	var n := 0
	if not paused:
		acc += minf(100, dt * 1000)
		while acc >= 16.6 and n < 6:
			tick()
			n += 1
			acc -= 50.0 if slo > 0 else 16.667
			if slo > 0: slo -= 1
	render(n)
func mood_of(o: FS) -> String:
	if o.mood: return o.mood
	match o.st:
		"atk", "dash": return "fierce"
		"cast", "grab", "toss": return "angry"
		"hit", "fly", "down", "held": return "hurt"
		"up", "block", "dodge": return "brace"
		"daze": return "dizzy"
		"statue": return "shock"
		"win": return "proud" if o.i % 3 == 0 else "glad"
	if phase in ["select", "ending"]: return "calm"
	if o.said > 0: return "proud"
	return "brace" if o.hp < 30 else "grim"
func render(n: int):
	var sel := phase == "select"
	# screens that draw faster than 60 pictures a second get true in-between positions
	var al := clampf(acc / (50.0 if slo > 0 else 16.667), 0, 1) if is_processing() and not paused else 1.0
	var dt := get_process_delta_time()
	for i in f.size():
		var o := f[i]
		var m: Fighter3 = F3[i]
		if m == null: continue
		if m.id != o.d.id: return
		if o.st == "gone" or i and phase in ["walk", "scene"] and absf(o.x / U - CM.x) > CM.w * .62 + 8:
			m.visible = false
			continue
		m.look_param("flash", .32 * o.flash / 5.0 if o.flash > 0 else 0.0)
		var st := o.st == "statue"
		if o.st in ["statue"] or o.turn < 1: m.look_param("turn", o.turn)
		m.look_param("dmg", 0.0 if o.kind else o.dm)
		if n and (not st or o.turn < .6):
			var talks: bool = o.said > 8
			m.face(mood_of(o), [4, 0] if o.said > 0 or o.st == "win" or sel or o.mood else ([8 * sin(t / 9.0), 6] if o.st == "daze" else [27, 0]), 1.0 if talks else 0.0, .3 if o.st in ["hit", "atk"] else .14)
		var q: Array = o.P0
		var p := o.pose
		var x := o.x
		var y := o.y
		var rot := o.rot
		var lz := o.lz
		var dip := o.dip
		var mf := o.mf
		var mw := o.mw
		if al < 1 and q.size() and absf(q[0] - o.x) < 60:
			x = lerpf(q[0], x, al)
			y = lerpf(q[1], y, al)
			rot = lerpf(q[3], rot, al)
			lz = lerpf(q[4], lz, al)
			dip = lerpf(q[5], dip, al)
			mw = lerpf(q[8], mw, al)
			if q[6] == o.mc and q[9] == o.seq and absf(q[7] - mf) < 12: mf = lerpf(q[7], mf, al)
			p = p.duplicate()
			for k in 13: p[k] = lerpf(q[2][k], p[k], al)
		if freeze > 0 and o.flash > 0 and o.st in ["hit", "fly"]: x += randf_range(-1, 1) * minf(7, freeze * 1.1)
		m.yaw += ((.5 if phase == "scene" and o.st == "idle" else 0.0) - m.yaw) * (.06 if n else 0.0)
		m.fs = (o.x - x) / U * o.f
		m.pose(p, {rot = rot, jaw = 0.0 if st else jaw_of(o), breath = 0.0 if st else 1 + sin(t / 22.0 + i) * (1.0 + 1.6 * o.dm), look = -14.0 if o.said > 0 or sel or a_win(o) else 0.0, sit = .3 if o.st == "ride" else 0.0, plant = o.pk * (1 - mw), dip = maxf(0, dip), sz = lz, cl = [o.mc, mf, mw, o.mu, o.mz] if o.mc else null, seq = o.seq, dn = n})
		m.place(x, -y + (adv.MOUNT.get(adv.run.get("m", ""), [0.0])[0] * U if o.st == "ride" else 0.0), o.f)
		if phase == "walk" and adv.stops.on(): adv.stops.seat(i, m)
		m.visible = not (phase == "ending" and i)
	var w := shot_for()
	var k: float = 1.0 if not shown else 1 - pow(1 - w.k, (clampf(dt * 60, 0, 6) * (0.0 if paused else 1.0)) if is_processing() else float(maxi(1, n) if n else 0))
	shown = true
	CM.x += (w.x - CM.x) * k
	CM.w += (w.w - CM.w) * k
	CM.y += (w.y - CM.y) * k
	var vs := get_viewport().get_visible_rect().size
	var H: float = CM.w * vs.y / vs.x
	var z := clampf(1 - CM.w / 63.0, 0, 1)
	var c := 9.5 + z * 4
	var dist: float = CM.w / 2 / .325
	var yb0 := (-H * .515 if sel else -3.9)
	var yb: float = yb0 + (CM.y - H * .56 - yb0) * clampf(CM.y / 12, 0, 1)
	var sh := shake * .03
	var q := 2 / dist
	var P0 := Vector3(CM.x + sin(t / 60.0 * .7) * .12 + randf_range(-1, 1) * sh, c, dist)
	film(P0, H * q, (yb - c + H / 2) * q, dt, n)
	arena.tick(1.0 if phase in ["ko", "end"] else (.75 if roar > 0 else 0.0))
	arena.env.tonemap_exposure += (arena.ex * .68 * ((.5 if cw > .5 else .32) if dark > 0 else 1.0) - arena.env.tonemap_exposure) * .2
	for e in ents:
		if e.delay <= 0 and D.fl.has(e.k):
			arena.fxl.light_color = Color(D.fl[e.k])
			arena.fxl.light_energy = 3.0
			arena.fxl.position = Vector3(e.x / U, -e.y / U + 2, 7)
			break
	fxn.update(self, t / 60.0, F3, n > 0)
	ui.frame()
# ---------- camera shots: the big moments leave the side view ----------
var cw := 0.0
var cs := {}
var cn := ""
var fz := 1
var koa := 0
var att := CameraAttributesPractical.new()
func shot3() -> Dictionary:
	if f.size() and phase in ["walk", "scene"] and adv.stops.on(): return adv.stops.cam()
	if tale and f.size() > 1:
		# whoever speaks gets the picture. the first line shows them both
		var o: FS = tale.o
		if o.st in ["statue", "down", "fly", "daze"]: o = f[1 - o.n]
		var hd: Vector3 = F3[o.n].at(Fighter3.HEAD)
		var s := float(o.f)
		var e := 1 - pow(1 - clampf(tale.t / 200.0, 0, 1), 2)
		if tale.i == 0 and tale.wide:
			var m := (a_x() + b_x()) / 2 / U
			var w := absf(a_x() - b_x()) / U
			return {k = "tale0", p = Vector3(m + (4 - 8 * e), 10.5, 30 + w * .75), l = Vector3(m, maxf(9.0, maxf(F3[0].at(Fighter3.HEAD).y, F3[1].at(Fighter3.HEAD).y) * .56), 0), v = 34.0, cut = true}
		var side := 13.0 if tale.i % 2 else 8.0
		return {k = "tale%d" % tale.i, p = Vector3(hd.x + s * (side - 2 * e), hd.y - 1.2, 19 - 2.5 * e), l = Vector3(hd.x + s * 1.5, hd.y - 2.2, 0), v = 32.0, cut = true}
	if not sv.cine or f.size() < 2 or phase in ["select", "walk", "scene", "ending", "load"]: return {}
	var a := f[0]
	var b := f[1]
	var pos := func(o: FS) -> Vector3: return Vector3(o.x / U, maxf(0, F3[o.n].at(Fighter3.HEAD).y), 0)
	if phase == "intro" and t0 and pt < t0 - 10:
		var o := a if mode != "adv" and pt < 106 else b
		var e := clampf((pt - (0 if mode == "adv" or pt < 106 else 106)) / 100.0, 0, 1)
		e = 1 - pow(1 - e, 2.2)
		var h: Vector3 = pos.call(o)
		var s := float(o.f)
		# from the boots up to the face
		return {k = "in%d" % o.n, p = Vector3(h.x + s * (15 - 5 * e), 2.2 + (h.y - 1.6) * e, 29 - 6 * e), l = Vector3(h.x + s * 2.6, 4.6 + (h.y - 5.6) * e, 0), v = 28.0, cut = true}
	if dark > 4 and freeze > 0 and (a.st == "cast" or b.st == "cast"):
		var o := a if a.st == "cast" else b
		var e := 1 - freeze / float(maxi(1, fz))
		e = e * e * (3 - 2 * e)
		var h: Vector3 = pos.call(o)
		var s := float(o.f)
		return {k = "su", p = Vector3(h.x + s * (17 - 8 * e), h.y - 5.5 + 5 * e, 21 - 6 * e), l = Vector3(h.x + s * (2.0 - .9 * e), h.y - 1.6 + 1.1 * e, 0), v = 31 - 5 * e, cut = true}
	if phase == "ko" and win and (slo > 0 or freeze > 0 and pt < 2) or phase == "fight" and freeze > 0 and slo > 0:
		var l := f[1 - win.n] if win else (a if a.hp <= 0 else b)
		var w := f[1 - l.n]
		var s := signf(l.x - w.x) if l.x != w.x else 1.0
		var e := clampf(1 - slo / 62.0, 0, 1)
		var an := s * lerpf(-.12, -.72, e)
		var m := Vector3((l.x * .55 + w.x * .45) / U, 9.0 + maxf(0, -l.y / U) * .4, 0)
		var R := 38 + absf(l.x - w.x) / U * 1.15 + 5 * e
		return {k = "ko", p = m + Vector3(sin(an) * R, -2.6, cos(an) * R), l = m, v = 32.0, cut = false}
	if phase in ["end", "over"] or phase == "ko" and pt > 62:
		if win == null: return {}
		var st := f[1 - win.n]
		var o := win
		if st.st == "statue" and pt < 95 and phase == "end": o = st
		elif win.st != "win": return {}
		var h: Vector3 = pos.call(o)
		var e := clampf(pt / 260.0, 0, 1) if phase != "over" else 1.0
		var s := float(o.f)
		return {k = "win%d" % o.n, p = Vector3(h.x + s * (13 - 9 * e), h.y - 4.6 + 2.2 * e, 24 + 2 * e), l = Vector3(h.x + s * .6, h.y - 2.6, 0), v = 33.0, cut = false}
	return {}
func film(p0: Vector3, size0: float, off0: float, dt: float, n: int):
	var s := shot3()
	var st: float = clampf(dt * 60, 0, 6) if is_processing() else float(maxi(1, n))
	if paused: st = 0.0
	if s:
		if s.cut and s.k != cn: cw = 1.0
		cw = minf(1, cw + st * .06)
		cn = s.k
		cs = s
	else:
		cw = maxf(0, cw - st * .075)
		if cw == 0: cn = ""
	# a soft lamp near the camera, so a face never gets lost in the dark
	arena.face.light_energy = 1.5 * cw * (3.4 if dark > 0 else 1.0) * (0.0 if cn == "ko" else 1.0)
	if cs: arena.face.position = cs.l + (cs.p - cs.l) * .55 + Vector3(0, 5, 0)
	att.dof_blur_far_enabled = cw > .5 and Arena.hq and not adv.stops.on()
	if cw <= 0 or cs.is_empty():
		cam.rotation = Vector3.ZERO
		cam.position = p0
		cam.set_frustum(size0, Vector2(0, off0), 2, 1800)
		return
	var e := cw * cw * (3 - 2 * cw)
	var sh := shake * .02
	var vs := get_viewport().get_visible_rect().size
	# tall or square screens step back so nobody is cut off
	var far: float = 1.0 if cs.has("near") else maxf(1, 1.5 / (vs.x / vs.y))
	# near: whatever stands between the camera and the cart is left out
	var nr: float = cs.get("near", 2.0)
	var p: Vector3 = cs.l + (cs.p - cs.l) * far + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * sh
	p.y = maxf(p.y, 1.0)
	var qt := Basis.looking_at(cs.l - p).get_rotation_quaternion()
	cam.quaternion = Quaternion.IDENTITY.slerp(qt, e)
	cam.position = p0.lerp(p, e)
	cam.set_frustum(lerpf(size0, 4 * tan(deg_to_rad(cs.v / 2)), e) * nr / 2, Vector2(0, off0 * (1 - e) * nr / 2), nr, 1800)
	att.dof_blur_far_distance = p.distance_to(cs.l) + 14
	att.dof_blur_far_transition = 22
	att.dof_blur_amount = .055
func a_x() -> float: return f[0].x
func b_x() -> float: return f[1].x
func a_win(o: FS) -> bool: return o.st == "win"
