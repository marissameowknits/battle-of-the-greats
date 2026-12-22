extends Node
# the adventure: walk through a place, fight the Unfinished, meet a great, win them over, move on
const U := 12.4
const MOBS := ["unfa", "unfb"]
const EDGE := {hall = [-130, 1430], lab = [-130, 1430], stage = [-90, 1390], patio = [-190, 1490], arena = [-230, 1530], ship = [-430, 1730], museum = [-330, 1830]}
const SAYS_WRONG := ["No. You had the page in your hand.", "Wrong. I thought you knew me.", "That’s not it. We do this the other way, then."]
var G: Game
var A: Dictionary
var S: Dictionary
var tgt
var ghost := Game.FS.new()
var items := []
var area := {}
var evs := []
var ei := 0
var lo := 45.0
var hi := 1255.0
var gate := []
var groups := []
var pause_n := 0
var look := 1
var all_f: Array[Game.FS] = []
var all_b := []
var lines := []
var li := 0
var after := Callable()
var who_talks
var melt
var half := false
var got_page := false
var safe_x := 0.0
var go_t := 0
var tok := 0

func _ready():
	A = JSON.parse_string(FileAccess.get_file_as_string("res://data/adventure.json"))
	build()
func ui(): return G.ui
func chd() -> Dictionary: return A.ch[int(S.ch)]
func fresh() -> Dictionary: return {ch = 0, ar = 0, free = [], tyr = {}, hero = A.start, pages = {}, runs = 0, on = true}
func load_run():
	S = G.sv.adv
	if S.is_empty() or not S.get("on", false):
		var n: int = S.get("runs", 0)
		S = fresh()
		S.runs = n
		G.sv.adv = S
func progress() -> String:
	var s: Dictionary = G.sv.adv
	if s.is_empty() or not s.get("on", false): return "Walk through eighteen places, meet the greats, and find out who the Curator is." if s.get("runs", 0) == 0 else "You finished it. Start again and choose differently."
	return "Chapter %d: %s. Next stop: %s." % [int(s.ch) + 1, A.ch[int(s.ch)].name, A.ch[int(s.ch)].areas[int(s.ar)].name]
func close():
	tok += 1
	items = []
	gate = []
	groups = []
	lines = []
	melt = null
	for c in [talkp, camp, card]: c.visible = false
	if all_f.size():
		all_f = []
		all_b = []

# ---------- places ----------
func open_area():
	tok += 1
	var me := tok
	camp.visible = false
	area = chd().areas[int(S.ar)]
	G.mode = "adv"
	G.rule = ""
	G.phase = "load"
	ui().show_phase()
	G.stage = area.st
	var ids := [S.hero, area.who, MOBS[0], MOBS[1]]
	if area.who != "cura" and (area.has("end") or area.intro.any(func(l): return l.w == "cura")): ids.append("cura")
	await G.need(ids, area.st)
	if me != tok: return
	var e: Array = EDGE.get(area.st, [-480, 1780])
	lo = e[0]
	hi = e[1]
	G.B0 = lo
	G.B1 = hi
	G.f = []
	for i in ids.size():
		var o := G.mk(G.ix[ids[i]], i)
		if i: o.st = "gone"
		G.f.append(o)
	var a := G.f[0]
	a.x = lo + 90
	a.f = 1
	a.I = G.inp[0]
	var g := G.f[1]
	g.x = lo + (hi - lo) * .86
	g.f = -1
	g.st = "idle"
	if area.st == "museum": G.arena.scene.position = Vector3(-150, 0, -13)
	evs = []
	var n: int = area.waves.size()
	for i in n: evs.append({x = lo + (hi - lo) * (.2 + .5 * i / maxf(1, n - 1)), k = "wave", v = area.waves[i]})
	evs.append({x = g.x - 175, k = "meet"})
	evs.append({x = hi - 24, k = "exit"})
	ei = 0
	items = []
	got_page = S.pages.has(area.who)
	if not got_page: item("scroll", lo + (hi - lo) * (.2 + .5 * area.page), -78, "page")
	G.ents = []
	G.fx = []
	G.fxn.clear()
	gate = []
	groups = []
	half = false
	melt = null
	safe_x = a.x
	G.shown = false
	G.freeze = 0
	G.slo = 0
	G.dark = 0
	G.rnd = 1
	G.time = 0
	G.snd.theme(area.st)
	walk_on()
	G.say(area.name, chd().name, 130)
	G.cc("music: " + G.D.music[area.st], 150)
	if area.intro.size():
		if ids.size() > 4 and area.intro.any(func(l): return l.w == "cura"):
			var c := G.f[4]
			c.st = "idle"
			c.x = a.x + 250
			c.f = -1
		get_tree().create_timer(1.8).timeout.connect(func(): if me == tok and G.phase == "walk": talk(area.intro, func():
			vanish()
			walk_on()))
func walk_on():
	G.phase = "walk"
	for o in G.f:
		o.mood = ""
		o.said = 0
	talkp.visible = false
	card.visible = false
	who_talks = null
	ui().show_phase()
func item(k: String, x: float, y: float, what: String):
	G.eid += 1
	items.append({id = G.eid, k = k, x = x, y = y, y0 = y, f = 1, age = 0, big = false, sup = false, delay = 0, vx = 0.0, vy = 0.0, what = what})
func vanish():
	if G.f.size() < 5 or G.f[4].st == "gone": return
	var c := G.f[4]
	for i in 26: G.fx.append({x = c.x + randf_range(-30, 30), y = randf_range(-165, 0), vx = randf_range(-2, 2), vy = randf_range(-3, 0), l = randf_range(20, 34), col = Color("#d8d0c0"), r = randf_range(12.1, 18), star = false})
	G.snd.play("dodge")
	c.st = "gone"

# ---------- walking and fighting the Unfinished ----------
func tick():
	if G.phase == "scene": return scene_tick()
	var f := G.f
	var a := f[0]
	var ms := f.slice(2, 4)
	var busy: bool = a.st in ["toss", "grab", "dash", "cast"] and tgt in ms and tgt.st != "gone"
	if not busy:
		tgt = null
		for m in ms: if m.st != "gone" and m.hp > 0 and (tgt == null or absf(m.x - a.x) < absf(tgt.x - a.x)): tgt = m
		if tgt == null:
			if a.I.get("r", 0): look = 1
			elif a.I.get("l", 0): look = -1
			ghost.x = a.x + look * 3000
			ghost.st = "idle"
			ghost.d = a.d
			ghost.n = 1
			tgt = ghost
	for o in f:
		if o.said > 0: o.said -= 1
		if o.flash > 0: o.flash -= 1
	G.step(a, tgt)
	if a.st == "atk" and a.hit and a.t == a.mv.s + a.mv.n + 1 and not a.mv.get("swept"):
		# a swing that lands also catches anyone else standing in it
		var x1: float = a.x + a.f * a.mv.w
		for m in ms: if m != tgt and m.st != "gone" and G.hitbox([minf(a.x, x1), a.mv.y[0], maxf(a.x, x1), a.mv.y[1]], G.body(m)): G.hurt(m, a, a.mv, m.x - a.f * 14, -100)
	for m in ms:
		if m.st == "gone": continue
		mob(m, a, ms)
		G.step(m, a)
		if m.hp <= 0 and m.st == "down" and m.t > 9: crumble(m)
	for q in [[a, ms[0]], [a, ms[1]], [ms[0], ms[1]]]:
		if G.body(q[0]) != null and G.body(q[1]) != null and absf(q[0].x - q[1].x) < 58 and absf(q[0].y - q[1].y) < 120:
			var s := 1 if q[0].x <= q[1].x else -1
			var z: float = (58 - absf(q[0].x - q[1].x)) / 2
			q[0].x -= s * z
			q[1].x += s * z
	a.x = clampf(a.x, gate[0] if gate else lo + 20, gate[1] if gate else hi)
	for m in ms: if m.st != "gone": m.x = clampf(m.x, lo - 60, hi + 60)
	for i in f.size():
		var o := f[i]
		if o.st == "gone": continue
		if i in [1, 4]:
			o.t += 1
			o.f = 1 if a.x > o.x else -1
		G.target(o)
		G.F3[i].spring(o.vx * o.f * .6, G.t + i * 40)
	things(a)
	if a.hp <= 0:
		if a.st == "down" and a.t > 70: lost()
		return
	# waves come one group after another, then the way opens
	if gate:
		if ms.all(func(m): return m.st == "gone"):
			pause_n -= 1
			if pause_n <= 0:
				if groups.is_empty():
					gate = []
					go_t = 200
					safe_x = a.x
					ei += 1
				else: spawn(groups.pop_front(), a)
		return
	if go_t > 0: go_t -= 1
	if ei < evs.size() and a.x >= evs[ei].x and a.y == 0 and a.st in Game.FREE:
		var e: Dictionary = evs[ei]
		match e.k:
			"wave":
				gate = [clampf(a.x - 330, lo + 20, hi), clampf(a.x + 330, lo, hi)]
				groups = [e.v]
				if int(S.ch) >= 2: groups.append(["b"] if randf() < .5 else ["a"])
				if int(S.ch) >= 4: groups.append(["a", "b"])
				pause_n = 12
				if int(S.ch) == 0 and int(S.ar) == 0 and ei == 0: G.say("The Unfinished", "Hit them until they crumble", 120)
			"meet":
				ei += 1
				meet()
			"exit": leave()
func spawn(g: Array, a: Game.FS):
	var side := 1 if randf() < .7 else -1
	for k in g.size():
		var i := 2 if g[k] == "a" else 3
		if G.f[i].st != "gone": i = 5 - i
		var m := G.mk(G.ix[MOBS[i - 2]], i)
		m.x = clampf(a.x + side * (190 + 40 * k), lo + 60, hi - 40)
		m.f = -side
		m.st = "jump"
		m.y = -620.0 - 120 * k
		m.vy = 4
		m.df = maxf(1.5, 3.0 - .22 * S.ch) * [1.25, 1.0, .85][G.lvl]
		m.wait = 60 + 40 * k
		G.f[i] = m
		G.F3[i].look_param("stone", 1)
		G.F3[i].look_param("turn", 1.0)
		side = -side
	pause_n = 24
	G.snd.play("whoosh", 1, .6)
	G.cc("something falls from above", 70)
func mob(o: Game.FS, a: Game.FS, ms: Array):
	var I := o.I
	for k in ["l", "r", "u", "d", "b"]: I[k] = 0
	if o.y < 0 and o.st == "jump":
		if o.y > -30: G.shake = maxf(G.shake, 7)
		return
	var d := absf(a.x - o.x)
	var fw := "r" if a.x > o.x else "l"
	var other = ms[0] if ms[1] == o else ms[1]
	var taken: bool = other.st in ["atk", "grab"] or other.st != "gone" and other.hp > 0 and absf(other.x - a.x) < d - 10 and other.wait < 25
	o.wait -= 1
	if d > (210 if taken else 104): I[fw] = 1
	elif taken and d < 150: I["l" if fw == "r" else "r"] = 1
	elif o.wait <= 0 and not taken and not a.st in ["down", "up", "fly"] and o.st in Game.FREE:
		var r := randf()
		if r < .5: o.buf.p = 6
		elif r < .8: o.buf.k = 6
		else:
			I.d = 1
			o.buf.k = 6
		o.flash = 5
		o.wait = randi_range(48, 105) - 5 * int(S.ch) - 12 * G.lvl
	elif a.st == "atk" and randf() < .012 * S.ch: I.b = 1
func crumble(m: Game.FS):
	m.st = "gone"
	for i in 30: G.fx.append({x = m.x + randf_range(-60, 60), y = randf_range(-40, 0), vx = randf_range(-5, 5), vy = randf_range(-9, -1), l = randf_range(16, 34), col = Color("#8f8a80"), r = randf_range(3, 7), star = false})
	for i in 12: G.fx.append({x = m.x + randf_range(-60, 60), y = randf_range(-30, 0), vx = randf_range(-2, 2), vy = randf_range(-2, 0), l = randf_range(22, 36), col = Color("#c9c2b4"), r = randf_range(12.1, 20), star = false})
	G.snd.play("stone", .8, 1.2)
	G.cc("stone breaks apart", 60)
	G.shake = maxf(G.shake, 6)
	G.buzz(26)
	var a := G.f[0]
	if randf() < (.55 if a.hp < 45 else .28): item("nugget", clampf(m.x, lo + 40, hi - 60), -40, "heal")
func things(a: Game.FS):
	for e in items:
		e.age += 1
		e.y = e.y0 + sin(e.age * .06) * 7
		if e.age % 5 == 0: G.fx.append({x = e.x + randf_range(-16, 16), y = e.y + randf_range(-16, 16), vx = 0.0, vy = -.5, l = 9.0, col = Color("#ffd76a"), r = 2.4, star = false})
		if absf(e.x - a.x) < 46 and absf(e.y - (a.y - 80)) < 120 and a.hp > 0:
			e.age = -9999
			if e.what == "heal":
				a.hp = minf(100, a.hp + 22)
				G.snd.play("unlock", .7, 1.3)
				G.cc("bright chime", 50)
				G.spark(a.x, -90, Color("#ffd76a"), 10)
			else:
				got_page = true
				S.pages[area.who] = 1
				G.save()
				G.snd.play("paper")
				var d: Dictionary = G.who(G.ix[area.who])
				show_card("Memory page", d.name, d.fact, "Keep walking", walk_on)
	items = items.filter(func(e): return e.age > -5000)

# ---------- meeting someone ----------
func meet():
	face_off()
	talk(area.meet, func():
		if area.ask == null: duel()
		else: choose("", ["Answer a question", "Fight"], func(i):
			if i: duel()
			else: quiz()))
func face_off():
	var a := G.f[0]
	var g := G.f[1]
	G.phase = "scene"
	for q in [a, g]:
		q.vx = 0
		q.y = 0
		q.vy = 0
		q.rot = 0
		G.set_(q, "idle")
	a.x = clampf(a.x, g.x - 190, g.x - 130)
	a.f = 1
	g.f = -1
func quiz():
	var o := []
	for i in 3: o.append(i)
	o.shuffle()
	choose(area.ask[0], o.map(func(i): return area.ask[1][i]), func(i):
		if o[i] == int(area.ask[2]):
			G.snd.play("unlock")
			talk(area.right, joined)
		else:
			G.snd.play("sour")
			G.cc("sour note", 60)
			talk([{w = "them", t = SAYS_WRONG[randi() % 3], m = "grim"}], duel), "" if got_page else "You walked past the page about them.")
func duel():
	talkp.visible = false
	all_f = G.f
	all_b = G.F3
	for i in range(2, all_b.size()): all_b[i].visible = false
	var g := all_f[1]
	G.f = [all_f[0], g]
	G.F3 = all_b.slice(0, 2)
	for i in 2:
		var o := G.f[i]
		var q := G.mk(o.i, i)
		q.x = o.x
		q.f = o.f
		q.pose = o.pose
		q.en = 40.0
		q.dm = o.dm
		G.f[i] = q
	G.f[0].I = G.inp[0]
	G.f[0].hp = maxf(75, all_f[0].hp)
	if area.who == "cura":
		G.f[1].hp = 100 - 7 * S.tyr.size()
		G.f[1].df = .8
	else: G.f[1].df = 1.3 - .06 * S.ch
	G.B0 = clampf(g.x - 760, lo, hi)
	G.B1 = hi
	G.ents = []
	G.pt = 0
	G.t0 = 0
	G.time = 60 * 99
	G.final = 0
	G.phase = "intro"
	ui().show_phase()
func duel_tick():
	var g := G.f[1]
	if area.who == "cura" and not half and g.hp < 55 and g.st in Game.FREE:
		half = true
		g.champ = true
		g.turn = .5
		G.F3[1].look_param("stone", 1)
		g.en = 100
		g.inv = 50
		G.snd.play("stone")
		G.cc("stone cracks and spreads")
		G.say("The stone wakes", "He takes less damage now", 100)
func duel_over(won: bool):
	all_f[0] = G.f[0]
	all_f[1] = G.f[1]
	G.f = all_f
	G.F3 = all_b
	all_f = []
	all_b = []
	G.B0 = lo
	G.B1 = hi
	G.ents = []
	if not won: return lost()
	G.f[0].hp = maxf(G.f[0].hp, 60)
	G.f[1].hp = maxf(G.f[1].hp, 12)
	face_off()
	if area.choice != null:
		var g := G.f[1]
		G.F3[1].look_param("stone", 1)
		g.turn = maxf(.3, g.turn if g.turn < 1 else 0.0)
		G.snd.play("stone", .7)
	talk(area.win, func():
		if area.choice == null: joined()
		else: choose(area.choice.q, area.choice.get("ask", ["Free him", "Leave him in stone"]), func(i): decide(i == 0)))
func decide(free: bool):
	var g := G.f[1]
	var id: String = area.who
	if free:
		melt = g
		G.snd.play("unlock")
		if id != "cura": S.tyr[id] = 1
		talk(area.choice.free, func():
			if id == "cura": finale(true)
			else: joined())
	else: talk(area.choice.leave, func():
		G.set_(g, "statue")
		g.mood = ""
		G.snd.play("stone")
		G.cc("stone cracks and hardens")
		G.buzz(90)
		G.sv.own[id] = G.sv.own.get(id, 0) + 1
		if not G.sv.by.has(id): G.sv.by[id] = S.hero
		G.save()
		var me := tok
		talkp.visible = false
		who_talks = g
		get_tree().create_timer(2.6).timeout.connect(func():
			if me != tok: return
			if id == "cura": finale(false)
			else: then_end()))
func joined():
	var id: String = area.who
	if not S.free.has(id): S.free.append(id)
	G.sv.own[id] = G.sv.own.get(id, 0) + 1
	if not G.sv.by.has(id): G.sv.by[id] = S.hero
	G.unlock([id])
	G.save()
	G.say("", G.who(G.ix[id]).name + " joins you. Statue collected.", 150)
	then_end()
func then_end():
	if area.has("end") and G.f.size() > 4:
		var c := G.f[4]
		c.st = "idle"
		c.x = clampf(G.f[0].x + 330, lo, hi)
		if absf(c.x - G.f[1].x) < 90: c.x = G.f[0].x - 210
		c.f = 1 if G.f[0].x > c.x else -1
		G.f[0].f = -c.f
		talk(area.end, func():
			vanish()
			go_t = 260
			walk_on())
	else:
		go_t = 260
		walk_on()
func leave():
	S.ar += 1
	if int(S.ar) >= chd().areas.size():
		S.ar = 0
		S.ch += 1
	G.save()
	show_camp()
func lost():
	G.phase = "scene"
	who_talks = G.f[0]
	G.F3[0].look_param("stone", 1)
	G.f[0].turn = 0.0
	G.set_(G.f[0], "statue")
	G.f[0].rot = 0
	G.f[0].y = 0
	G.snd.play("stone")
	G.cc("stone cracks and hardens")
	var me := tok
	get_tree().create_timer(2.0).timeout.connect(func(): if me == tok: show_card("Set in stone", "", "The Curator adds you to the collection. Someone you freed is already looking for the keys.", "Try again", func():
		var a := G.mk(G.f[0].i, 0)
		a.x = safe_x
		a.I = G.inp[0]
		G.f[0] = a
		G.F3[0].look_param("stone", 0)
		G.F3[0].look_param("turn", 1.0)
		for i in [2, 3]: G.f[i].st = "gone"
		if G.f[1].st != "statue":
			G.F3[1].look_param("stone", 0)
			G.F3[1].look_param("turn", 1.0)
			G.f[1].turn = 1.0
			G.f[1].hp = 100
			G.f[1].rot = 0
			G.f[1].y = 0
			G.set_(G.f[1], "idle")
		half = false
		gate = []
		groups = []
		if ei and evs[ei - 1].k == "meet" and not S.free.has(area.who): ei -= 1
		walk_on(), true))
func finale(free: bool):
	var n: int = S.tyr.size()
	var k := ("free" if free else "leave") + ("0" if n == 0 else ("3" if n > 2 else "1"))
	S.on = false
	S.runs = int(S.get("runs", 0)) + 1
	if not G.sv.adv.has("seen"): S.seen = {}
	S.seen[k] = 1
	if free:
		G.sv.own.cura = G.sv.own.get("cura", 0) + 1
		if not G.sv.by.has("cura"): G.sv.by.cura = S.hero
	G.unlock(["cura"])
	G.save()
	show_card("The doors open", "", A.end[k] + "\n\nMemory pages: %d of 18.  Greats at your side: %d." % [S.pages.size(), S.free.size()], "The end", func(): G.menu())

# ---------- talking ----------
func talk(l: Array, then: Callable):
	lines = []
	for q in l:
		if q.has("by"):
			if q.by != S.hero: continue
			if lines.size() and lines.back().w == "me" and not lines.back().has("by"): lines.pop_back()
		lines.append(q)
	after = then
	li = -1
	G.phase = "scene"
	G.say("", "", 0)
	for o in G.f: o.vx = 0
	ui().show_phase()
	next()
func speaker(w: String) -> Game.FS:
	if w == "me": return G.f[0]
	if w == "cura" and area.who != "cura": return G.f[4]
	return G.f[1]
func next():
	li += 1
	if li >= lines.size():
		who_talks = null
		for o in G.f: o.said = 0
		var c := after
		talkp.visible = false
		c.call()
		return
	var q: Dictionary = lines[li]
	var o := speaker(q.w)
	who_talks = o
	for z in G.f: z.said = 0
	o.mood = q.m
	o.said = 8 + mini(240, int(q.t.length() * 2.2))
	o.quote = []
	tn.text = o.d.name
	tn.visible = true
	tx.text = q.t
	for b in opts.get_children(): b.queue_free()
	qn.visible = false
	more.visible = true
	sk.visible = true
	talkp.visible = true
func choose(q: String, o: Array, cb: Callable, hint := ""):
	who_talks = G.f[1] if q else null
	for z in G.f: z.said = 0
	tn.text = G.f[1].d.name if area.ask != null and q == area.ask[0] else ("" if q else "What do you do?")
	tn.visible = tn.text != ""
	tx.text = q
	tx.visible = q != ""
	qn.text = hint
	qn.visible = hint != ""
	more.visible = false
	sk.visible = false
	for b in opts.get_children():
		opts.remove_child(b)
		b.queue_free()
	for i in o.size():
		var b: Button = ui().btn(o[i], func():
			tx.visible = true
			cb.call(i), i == 0 and o.size() == 2)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		opts.add_child(b)
		if i == 0: foc.call_deferred(b)
	talkp.visible = true
func scene_tick():
	for i in G.f.size():
		var o := G.f[i]
		if o.st == "gone": continue
		if o.said > 0: o.said -= 1
		if o.flash > 0: o.flash -= 1
		o.t += 1
		if o.st in ["down", "fly", "hit"]: o.t = mini(o.t, 60)
		if o == melt:
			o.turn = maxf(0, o.turn - .006)
			if o.turn <= 0:
				melt = null
				G.F3[i].look_param("stone", 0)
				G.F3[i].look_param("turn", 1.0)
				o.turn = 1.0
		G.target(o)
		G.F3[i].spring(0, G.t + i * 40)
func shot(vw: float, near: Callable) -> Dictionary:
	var a := G.f[0]
	if G.phase == "scene":
		if who_talks and G.f.has(who_talks):
			var h: Vector3 = G.F3[G.f.find(who_talks)].at(4, Vector3(0, .6, 0))
			var vs := get_viewport().get_visible_rect().size
			var z := vw / U / 2.75
			return {x = h.x + who_talks.f * .9, w = z, y = maxf(12.1, h.y - .13 * z * vs.y / vs.x), k = .085}
		var g := G.f[1]
		var m := (a.x + g.x) / 2 if absf(a.x - g.x) < 500 else a.x
		return {x = m / U, w = vw / U / 1.25, y = 7.0, k = .08}
	var w := vw * 1.04
	var x: float = (gate[0] + gate[1]) / 2 * .25 + a.x * .75 if gate else a.x + look * 70
	return {x = clampf(x, lo - 250 + w / 2, hi + 250 - w / 2) / U, w = w / U, y = 0.0, k = .055}

# ---------- panels ----------
var talkp := Control.new()
var tn: Label
var tx: Label
var qn: Label
var more: Label
var opts: HBoxContainer
var sk: Button
var card := Control.new()
var camp := Control.new()
func full(c: Control):
	c.visible = false
	ui().root.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
func build():
	var u = ui()
	full(talkp)
	var tap := Button.new()
	tap.flat = true
	tap.focus_mode = Control.FOCUS_NONE
	tap.add_theme_stylebox_override("hover", StyleBoxEmpty.new())
	tap.add_theme_stylebox_override("pressed", StyleBoxEmpty.new())
	tap.pressed.connect(func(): if more.visible: tapped())
	talkp.add_child(tap)
	tap.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_theme_stylebox_override("panel", u.box(Color(u.INK, .9), 16, 3, u.SUN, 28))
	talkp.add_child(p)
	u.place(p, [.5, 1, .5, 1], [-500, -24, 500, -24])
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 6)
	p.add_child(v)
	tn = u.lab(Label.new(), u.ft, 27, u.SUN, 0)
	tx = u.lab(Label.new(), u.fc, 33, u.WHITE, 0)
	qn = u.lab(Label.new(), u.fx_, 22, u.SKY, 0)
	for l in [tn, tx, qn]:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	opts = HBoxContainer.new()
	opts.add_theme_constant_override("separation", 12)
	v.add_child(opts)
	more = u.lab(Label.new(), u.fx_, 20, u.SKY, 0)
	more.text = "Tap to go on"
	more.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(more)
	sk = u.btn("Skip talking", func():
		if more.visible:
			li = lines.size()
			next())
	sk.focus_mode = Control.FOCUS_NONE
	talkp.add_child(sk)
	u.place(sk, [1, 0, 1, 0], [-198, 18, -18, 76])
	full(card)
	full(camp)
func foc(b):
	if is_instance_valid(b) and b.is_inside_tree(): b.grab_focus()
func tapped():
	var o = who_talks
	G.snd.play("click", .5)
	if o: o.said = 0
	next()
func clear(c: Control):
	for q in c.get_children():
		c.remove_child(q)
		q.queue_free()
func show_card(a: String, b: String, t: String, go: String, cb: Callable, out := false):
	var u = ui()
	clear(card)
	G.phase = "scene"
	u.show_phase()
	who_talks = null
	talkp.visible = false
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", u.box(Color(u.INK, .94), 16, 3, u.SUN, 32))
	card.add_child(p)
	u.place(p, [.5, .5, .5, .5], [-430, 0, 430, 0])
	p.grow_vertical = Control.GROW_DIRECTION_BOTH
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 14)
	p.add_child(v)
	for q in [[a, u.ft, 38, u.SUN], [b, u.fb, 28, u.SKY], [t, u.fc, 29, u.WHITE]]:
		if q[0] == "": continue
		var l: Label = u.lab(Label.new(), q[1], q[2], q[3], 0)
		l.text = q[0]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 12)
	v.add_child(h)
	var b1: Button = u.btn(go, func():
		card.visible = false
		cb.call(), true)
	b1.custom_minimum_size.x = 220
	h.add_child(b1)
	if out: h.add_child(u.btn("Leave", func():
		card.visible = false
		G.menu()))
	card.visible = true
	foc.call_deferred(b1)
func show_camp():
	load_run()
	tok += 1
	var u = ui()
	clear(camp)
	G.phase = "camp"
	G.items_off()
	u.show_phase()
	var bg := ColorRect.new()
	bg.color = Color(u.INK, .93)
	camp.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var c := chd()
	var ar: Dictionary = c.areas[int(S.ar)]
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 10)
	camp.add_child(v)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 24)
	var first: bool = int(S.ch) == 0 and int(S.ar) == 0
	for q in [["Chapter %d" % (int(S.ch) + 1), u.fb, 24, u.SKY], [c.name, u.ft, 46, u.SUN], [c.sub, u.fc, 27, u.WHITE], ["Next: %s.  Place %d of %d." % [ar.name, int(S.ar) + 1, c.areas.size()], u.fb, 24, u.WHITE], ["Who walks?", u.fb, 26, u.SUN]]:
		var l: Label = u.lab(Label.new(), q[1], q[2], q[3], 0)
		l.text = q[0]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	if S.hero == ar.who: S.hero = A.start
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	v.add_child(u.scroll(row, 150))
	var seen := {}
	var picks: Array = [A.start] + S.free
	for d in G.roster: if G.is_open(d.id): picks.append(d.id)
	var bs := {}
	var paint := func():
		for id in bs:
			var on: bool = id == S.hero
			for k in ["normal", "hover", "pressed"]: bs[id].add_theme_stylebox_override(k, u.box(Color(G.who(G.ix[id]).bg), 10, 5 if on else 2, u.SUN if on else u.INK))
	for id in picks:
		if seen.has(id) or id == ar.who: continue
		seen[id] = 1
		var b := Button.new()
		b.custom_minimum_size = Vector2(128, 146)
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		b.add_theme_stylebox_override("focus", u.box(Color(0, 0, 0, 0), 10, 4, u.WHITE))
		var t: TextureRect = u.pic("res://faces/%s.jpg" % id, TextureRect.STRETCH_KEEP_ASPECT_COVERED)
		b.add_child(t)
		u.place(t, [0, 0, 1, 1], [6, 6, -6, -6])
		var l: Label = u.lab(Label.new(), u.fb, 18, u.WHITE, 7)
		l.text = G.who(G.ix[id]).name
		l.clip_text = true
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.add_child(l)
		u.place(l, [0, 1, 1, 1], [4, -34, -4, -6])
		b.pressed.connect(func():
			G.snd.play("click")
			S.hero = id
			paint.call())
		bs[id] = b
		row.add_child(b)
	paint.call()
	var n: Label = u.lab(Label.new(), u.fx_, 21, u.WHITE, 0)
	n.text = "The story is made up. The facts on the memory pages are real, and the greats will ask you about them." if first else "Freed so far: %d.  Memory pages: %d of 18." % [S.free.size(), S.pages.size()]
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.autowrap_mode = TextServer.AUTOWRAP_WORD
	v.add_child(n)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 12)
	v.add_child(h)
	h.add_child(u.btn("Back", func(): G.menu()))
	if not first: h.add_child(u.btn("Start over", func():
		if sure:
			sure = false
			var r: int = S.get("runs", 0)
			G.sv.adv = fresh()
			G.sv.adv.runs = r
			G.save()
			show_camp()
		else:
			sure = true
			show_camp()))
	if sure and not first: h.get_child(1).text = "Tap again to erase this run"
	var go: Button = u.btn("Go", func():
		sure = false
		G.save()
		open_area(), true)
	go.custom_minimum_size.x = 220
	h.add_child(go)
	camp.visible = true
	foc.call_deferred(go)
var sure := false
func _input(e: InputEvent):
	if not talkp.visible or not more.visible: return
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_ENTER, KEY_SPACE, KEY_F, KEY_G] or e is InputEventJoypadButton and e.pressed and e.button_index in [JOY_BUTTON_A, JOY_BUTTON_X]:
		tapped()
		get_viewport().set_input_as_handled()
