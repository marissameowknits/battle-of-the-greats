extends Node
# the adventure: the Curator throws you into the past, and you walk home through time.
# a map of seven eras. every stop on it is a fight, a ride, an escape, a vault, a riddle or a market
const U := 12.4
const MOBS := ["unfa", "unfb"]
const EDGE := {hall = [-130, 1430], lab = [-130, 1430], stage = [-90, 1390], patio = [-190, 1490], arena = [20, 1275], ship = [-430, 1730], museum = [-330, 1830]}
const KINDS := {f = "Fight", r = "Ride", e = "Escape", v = "Vault", q = "Riddle", m = "Market", c = "Chariot race", s = "Sea battle", h = "Night watch"}
var stops = load("res://stops.gd").new()
var G: Game
var A: Dictionary
var S: Dictionary
var tgt
var ghost := Game.FS.new()
var items := []
var area := {}
var node := {}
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
var who_talks
var melt
var half := false
var pro := false
var got_page := false
var safe_x := 0.0
var go_t := 0
var tok := 0
var won_him := false
var purse := 0

func _ready():
	A = JSON.parse_string(FileAccess.get_file_as_string("res://data/journey.json"))
	stops.V = self
	stops.G = G
	add_child(stops)
	build()
func ui(): return G.ui
func era() -> Dictionary: return A.eras[mini(int(S.era), A.eras.size() - 1)]
func lv() -> int: return int(S.era)
func fresh() -> Dictionary: return {v = 2, pro = 0, era = 0, at = "", done = {}, free = [], tyr = {}, hero = A.start, pages = {}, runs = 0, on = true, coin = 0, mp = {}, wep = [], eq = "", perk = {}, stars = {}}
func load_run():
	S = G.sv.adv
	if int(S.get("v", 1)) != 2 or not S.get("on", false):
		var o: Dictionary = S
		S = fresh()
		S.runs = o.get("runs", 0)
		if o.has("seen"): S.seen = o.seen
		if int(o.get("v", 1)) != 2 and o.get("on", false):
			# someone was half way through the old adventure: keep the people, pages and upgrades
			S.free = o.get("free", []).duplicate()
			S.pages = o.get("pages", {})
			S.perk = o.get("perk", {})
			S.coin = 60 * S.free.size()
			for e in A.eras: for n in e.nodes: if S.free.has(n.who): S.done[n.id] = 1.0
		G.sv.adv = S
func progress() -> String:
	var s: Dictionary = G.sv.adv
	if int(s.get("v", 1)) != 2 or not s.get("on", false): return "The Curator throws you into the past. Fight, ride and riddle your way home through seven eras." if s.get("runs", 0) == 0 else "You finished it. Start again and choose differently."
	var e: Dictionary = A.eras[mini(int(s.era), A.eras.size() - 1)]
	return "%s, %s. %d greats with you." % [e.name, e.years, s.free.size()] if s.pro else "It starts in the museum."
func close():
	stops.reset()
	G.tale = {}
	if ui() and ui().talev: ui().talev.visible = false
	tok += 1
	items = []
	gate = []
	groups = []
	run = {}
	pro = false
	melt = null
	purse_l.visible = false
	for c in [talkp, camp, card]: c.visible = false
	if all_f.size():
		all_f = []
		all_b = []

# ---------- the map's rules ----------
func find(id: String) -> Dictionary:
	for e in A.eras: for n in e.nodes: if n.id == id: return n
	return {}
func open_n(n: Dictionary, e: Dictionary) -> bool:
	if S.done.has(n.id) or e.nodes[0].id == n.id: return true
	for q in e.nodes: if S.done.has(q.id) and q.to.has(n.id): return true
	return false
func finish(v: int):
	if not S.done.has(node.id) or v == 1: S.done[node.id] = v
	S.at = node.id
	if node.get("boss") and S.done[node.id] == 1:
		for i in A.eras.size() - 1: if A.eras[i].nodes.any(func(q): return q.id == node.id): S.era = maxi(int(S.era), i + 1)
	G.save()
func pay(n: int):
	S.coin = int(S.coin) + n
	purse = 40
func wdat(id: String) -> Dictionary:
	for w in A.weapons: if w.id == id: return w
	return {}
func arm():
	var w := wdat(S.get("eq", ""))
	G.F3[0].hold(w.get("id", ""), wlv(w.get("id", "")))
	for i in range(1, G.F3.size()): G.F3[i].hold("")
	power()
# how far a weapon has been improved, and what it adds
func wlv(id: String) -> int: return clampi(int(G.sv.wx.get(id, 0)), 0, 3) if id else 0
func wd(id: String) -> float: return wdat(id).get("d", 1.0) + A.up.d[wlv(id)]
# what someone is fighting with, in the adventure or in an ordinary fight
func arm_id(a: Game.FS) -> String:
	if G.mode == "adv": return S.get("eq", "") if a.n == 0 else ""
	return G.arm_of(a.n) if a.n < 2 else ""
# weapons stay with you: the ones you own are there in every run
func owned():
	for w in G.sv.wp: if not S.wep.has(w): S.wep.append(w)
	for w in S.wep: if not G.sv.wp.has(w): G.sv.wp.append(w)
func wname(id: String) -> String: return (A.up.names[wlv(id)] + " " + wdat(id).name.to_lower()).strip_edges().capitalize() if wlv(id) else wdat(id).get("name", "their own")
func next_arm():
	owned()
	var l := [""]
	for w in A.weapons: if S.wep.has(w.id): l.append(w.id)
	S.eq = l[(l.find(S.eq) + 1) % l.size()]
	arm()
	G.save()
func power():
	var a := G.f[0]
	a.pw = (1 + .15 * pk("fist")) * wd(S.get("eq", "")) * (1.0 + .35 * pk("rage") * float(a.hp < 40))
# a better weapon reaches further, and some of them do more than cut
func reach(a: Game.FS):
	var w := wdat(arm_id(a))
	if w and a.st == "atk" and a.t <= 2 and not a.mv.has("lw") and not a.mv.get("p", "") in ["kick", "low"]:
		a.mv = a.mv.duplicate()
		a.mv.w += w.r + A.up.r[wlv(w.id)]
		a.mv.lw = 1
func struck(o: Game.FS, a: Game.FS, h: Dictionary):
	if arm_id(a) == "" or h.get("sp") or h.get("sup") or a.mv.get("p", "") in ["kick", "low"]: return
	var top := 2.0 if wlv(arm_id(a)) == 3 else 1.0
	match wdat(arm_id(a)).fx:
		"zeal": a.en = minf(100, a.en + 4 * top)
		"heal": if h.d > 6: a.hp = minf(100, a.hp + 1.5 * top)
		"burn":
			o.burn = int(150 * top)
			for i in 6: G.fxn.smoke(Vector3(o.x / U + randf_range(-1, 1), randf_range(4, 11), .5), Vector3(0, .2, 0), 2.4, 18, Color(.1, .09, .09, .8), 1.1)
		"push": o.vx *= 1.4 + .3 * top
		"bolt": if h.d > 8:
			G.snd.play("bolt")
			G.shot(a, {k = "column", x = o.x, y = -180.0, vx = 0.0, w = 1.0, h = 1.0, d = 0.0, life = 9})
			o.hp = maxf(1, o.hp - 4 * top)
func scorch():
	for o in G.f:
		if o.burn <= 0: continue
		o.burn -= 1
		if o.st == "gone" or o.hp <= 0: o.burn = 0
		if o.hp > 2: o.hp -= .055
		if G.t % 3 == 0: G.fxn.smoke(Vector3(o.x / U + randf_range(-1.2, 1.2), -o.y / U + randf_range(3, 12), randf_range(-.6, .9)), Vector3(0, .24, 0), randf_range(1.4, 2.4), 16, Color(.1, .09, .09, .75), 1.1)
# a piece of someone's statue. three pieces, and they stand up
func piece(ids := []) -> String:
	G.sv.chip = int(G.sv.chip) + 1
	var c := []
	for n in era().nodes: if n.who and not n.get("boss") and not S.free.has(n.who) and not S.tyr.has(n.who) and not n.who in A.tyr: c.append(n.who)
	if ids: c = ids
	if c.is_empty():
		pay(40)
		return "Every statue here is whole. The marble sells for 40 coins."
	c.sort_custom(func(a, b): return int(S.mp.get(a, 0)) > int(S.mp.get(b, 0)))
	var id: String = c[0] if randf() < .6 else c.pick_random()
	S.mp[id] = int(S.mp.get(id, 0)) + 1
	var nm: String = G.who(G.ix[id]).name
	if S.mp[id] >= A.pieces:
		recruit(id)
		return "%s’s statue is whole. %s joins you." % [nm, nm]
	return "A piece of %s’s statue. %d of %d." % [nm, S.mp[id], A.pieces]
func recruit(id: String):
	if not S.free.has(id): S.free.append(id)
	G.sv.own[id] = G.sv.own.get(id, 0) + 1
	if not G.sv.by.has(id): G.sv.by[id] = S.hero
	G.unlock([id])
	G.save()

# ---------- places ----------
func go(n: Dictionary):
	node = n
	run = {}
	stops.reset()
	G.look = str(n.who) if n.get("boss") else ""
	match n.t:
		"m":
			finish(1)
			show_market(true)
		"f", "q", "v": open_area()
		"r", "e": open_run()
		"c", "s", "h": stops.open(n)
func set_place(ids: Array, st: String) -> bool:
	tok += 1
	var me := tok
	bt = 0
	if ban: ban.visible = false
	camp.visible = false
	G.mode = "adv"
	G.rule = ""
	G.phase = "load"
	ui().show_phase()
	G.stage = st
	await G.need(ids, st)
	if me != tok: return false
	var e: Array = EDGE.get(st, [-480, 1780])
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
	if st == "museum": G.arena.scene.position = Vector3(-150, 0, -13)
	evs = []
	ei = 0
	items = []
	G.ents = []
	G.fx = []
	G.fxn.clear()
	gate = []
	groups = []
	half = false
	melt = null
	won_him = false
	safe_x = a.x
	G.shown = false
	G.freeze = 0
	G.slo = 0
	G.dark = 0
	G.rnd = 1
	G.time = 0
	G.snd.theme(st)
	a.df = pow(.87, pk("skin"))
	a.en = 40.0 + 30 * pk("spark")
	arm()
	return true
func open_area():
	area = {st = node.st, name = node.name, who = node.who, waves = range(int(node.get("w", 0))), page = .5, choice = A.choice.get(node.who)}
	if not await set_place([S.hero, node.who if node.who else MOBS[0], MOBS[0], MOBS[1]], node.st): return
	var a := G.f[0]
	var g := G.f[1]
	g.x = lo + (hi - lo) * .86
	g.f = -1
	var n: int = area.waves.size()
	for i in n: evs.append({x = lo + (hi - lo) * (.18 + .5 * i / maxf(1, n - 1)), k = "wave"})
	if node.t == "f":
		evs.append({x = lo + (hi - lo) * (.8 if n > 1 else .62), k = "meet"})
		evs.append({x = hi - 24, k = "exit"})
	if node.t == "q": evs.append({x = lo + 420, k = "ask"})
	got_page = S.pages.has(area.who) or node.who == ""
	if node.t != "v":
		for i in 5: item("wbox" if randf() < .66 else "wkeg", lo + (hi - lo) * (.09 + .17 * i + randf_range(-.03, .05)), -20, "box")
	if not got_page: item("scroll", lo + (hi - lo) * .48, -78, "page")
	if node.t == "v": vault_start()
	walk_on()
	G.say(node.name, node.sub, 130)
	G.cc("music: " + G.D.music[node.st], 150)
	if first_hint(): banner_("How it works", "Keep moving right. Break crates for coins and marble.")
	elif node.t == "v": banner_("The vault", "Break everything you can in 30 seconds. One crate has marble in it.")
	power()
func first_hint() -> bool: return node.id == "a1" and not S.done.has("a1")
func pk(k: String) -> int: return int(S.get("perk", {}).get(k, 0))
func walk_on():
	G.phase = "walk"
	G.f[0].top = 0
	for o in G.f:
		o.mood = ""
		o.said = 0
	talkp.visible = false
	card.visible = false
	who_talks = null
	purse_l.visible = true
	ui().show_phase()
func item(k: String, x: float, y: float, what: String, vx := 0.0, vy := 0.0):
	G.eid += 1
	items.append({id = G.eid, k = k, x = x, y = y, y0 = y, f = 1, age = 0, big = false, sup = false, delay = 0, vx = vx, vy = vy, what = what})
func spill(x: float, y: float, n: int):
	for i in n: item("coin", clampf(x, lo + 30, hi - 40), y, "coin", randf_range(-4.5, 4.5), randf_range(-11, -6))

# ---------- the opening: he is too strong ----------
func prologue():
	node = {id = "p", t = "p", name = "The museum", sub = "", st = "museum", who = "cura"}
	area = {st = "museum", name = "The museum", who = "cura", waves = [], choice = null}
	if not await set_place([S.hero, "cura"], "museum"): return
	pro = true
	G.f[0].x = 520
	enter(1)
func thrown():
	var me := tok
	pro = false
	S.pro = 1
	G.save()
	var a := G.f[0]
	var g := G.f[1]
	G.phase = "scene"
	who_talks = null
	for o in [a, g]:
		o.vx = 0
		o.y = 0
		o.vy = 0
		o.rot = 0
	G.set_(g, "cast")
	G.set_(a, "hit")
	G.say("", "Then see it all. From the beginning.", 170)
	G.snd.play("superc")
	G.snd.play("wind", 1.4)
	G.cc("wind howls")
	G.shake = 16
	G.buzz(160)
	run = {k = "fall", t = 0}
	get_tree().create_timer(2.6).timeout.connect(func():
		if me != tok: return
		run = {}
		show_card("Thrown out of time", "", "He couldn’t turn you to stone, so he dropped you into the past. The museum is still there, a few thousand years from here. Walk home. Bring people.", "Get up", func(): show_camp()))

# ---------- walking and fighting the Unfinished ----------
func tick():
	purse = maxi(0, purse - 1)
	purse_l.text = str(int(S.get("coin", 0)) + (int(run.got) if run.get("k", "") in ["r", "e", "c"] else 0))
	purse_l.add_theme_color_override("font_color", Color.WHITE if purse % 10 > 4 else ui().SUN)
	if G.phase == "scene": return scene_tick()
	if run.get("k", "") in ["r", "e"]: return run_tick()
	if stops.on(): return stops.tick()
	if run.get("k", "") == "v": vault_tick()
	scorch()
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
	a.go = 7.4 if tgt == ghost else 0.0
	ally_t = maxi(0, ally_t - 1)
	power()
	reach(a)
	if pk("spark") and G.t % 3 == 0 and gate: a.en = minf(100, a.en + .05 * pk("spark"))
	G.step(a, tgt)
	smash(a)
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
				groups = wave(lv() * 2 + ei + int(S.done.size() > 2))
				pause_n = 12
				if first_hint(): G.say("The Unfinished", "Hit them until they crumble", 120)
			"meet":
				ei += 1
				meet()
			"ask":
				ei += 1
				ask()
			"exit": leave()
# how hard a wave is grows with the journey: r runner, t thrower, b brute, g gold
func wave(lv: int) -> Array:
	var o := []
	var left := 2 + lv / 4
	while left > 0 and o.size() < 4:
		var g := []
		for k in mini(2, left):
			var c := ["x", "x"]
			if lv > 1: c.append("r")
			if lv > 3: c.append("t")
			if lv > 5: c.append_array(["b", "r"])
			if lv > 7: c.append("t")
			g.append("g" if randf() < .07 + .02 * pk("luck") else c[randi() % c.size()])
		o.append(g)
		left -= g.size()
	return o
const KIND := {x = [1.0, 1.0, 1.0, 1, ""], r = [.9, 1.7, .8, 1, ""], t = [1.0, 1.25, 1.0, 1, ""], b = [1.28, .42, 1.7, 2, "A brute"], g = [1.05, .7, 1.1, 3, "A golden one"]}
func spawn(g: Array, a: Game.FS):
	var side := 1 if randf() < .7 else -1
	for k in g.size():
		var i := 3 if g[k] in ["r", "t"] else 2
		if G.f[i].st != "gone": i = 5 - i
		var m := G.mk(G.ix[MOBS[i - 2]], i)
		var q: Array = KIND[g[k]]
		m.kind = g[k]
		m.x = clampf(a.x + side * (190 + 40 * k), lo + 60, hi - 40)
		m.f = -side
		m.st = "jump"
		m.y = -620.0 - 120 * k
		m.vy = 4
		m.df = maxf(1.5, 3.0 - .2 * lv()) * [1.25, 1.0, .85][G.lvl] * q[1]
		m.pw = q[2] * (1 + .06 * lv())
		m.go = {r = 5.6, b = 1.9}.get(g[k], 0.0)
		m.wait = 60 + 40 * k
		G.f[i] = m
		G.F3[i].sc = q[0]
		G.F3[i].look_param("stone", q[3])
		G.F3[i].look_param("turn", 1.0)
		if q[4]: G.say("", q[4], 60)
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
	if o.kind == "t":
		# throwers keep their distance
		if d < 230 and o.x > lo + 60 and o.x < hi - 60: I["l" if fw == "r" else "r"] = 1
		elif d > 420: I[fw] = 1
		elif o.wait <= 0 and o.st in Game.FREE:
			G.start(o, "punch")
			G.shot(o, {k = "shard", vx = o.f * 7.0, y = -100.0, w = 22.0, h = 20.0, d = 9.0, st = 18})
			o.wait = randi_range(95, 150)
		return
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
		o.wait = randi_range(48, 105) - 5 * lv() - 12 * G.lvl
	elif a.st == "atk" and randf() < .012 * lv(): I.b = 1
func crumble(m: Game.FS):
	m.st = "gone"
	for i in 30: G.fx.append({x = m.x + randf_range(-60, 60), y = randf_range(-40, 0), vx = randf_range(-5, 5), vy = randf_range(-9, -1), l = randf_range(16, 34), col = Color("#8f8a80"), r = randf_range(3, 7), star = false})
	for i in 12: G.fx.append({x = m.x + randf_range(-60, 60), y = randf_range(-30, 0), vx = randf_range(-2, 2), vy = randf_range(-2, 0), l = randf_range(22, 36), col = Color("#c9c2b4"), r = randf_range(12.1, 20), star = false})
	G.snd.play("stone", .8, 1.2)
	G.cc("stone breaks apart", 60)
	G.shake = maxf(G.shake, 6)
	G.buzz(26)
	var a := G.f[0]
	if pk("wind"): a.hp = minf(100, a.hp + 4 * pk("wind"))
	spill(m.x, -60, (6 if m.kind == "g" else randi_range(1, 2)) + int(wdat(S.get("eq", "")).get("fx", "") == "coin"))
	if m.kind == "g":
		for k in 3: item("nugget", clampf(m.x - 40 + 40 * k, lo + 40, hi - 60), -40, "heal")
	elif randf() < (.5 if a.hp < 45 else .22) + .12 * pk("luck"): item("nugget", clampf(m.x, lo + 40, hi - 60), -40, "heal")
func drop_one(x: float):
	if randf() < .6: item("nugget", x, -40, "heal")
	else: item("star", x, -50, "power")
func smash(a: Game.FS):
	var on: bool = a.st == "atk" and a.t > a.mv.s and a.t <= a.mv.s + a.mv.n or a.st in ["dash"] or a.st == "jump" and a.used
	for e in items:
		if e.what != "box" or e.age < 0: continue
		var hit: bool = on and (e.x - a.x) * a.f > -20 and absf(e.x - a.x) < 96
		for q in G.ents: if q.n == 0 and q.delay <= 0 and absf(q.x - e.x) < q.w + 24: hit = true
		if hit: burst(e)
func burst(e: Dictionary):
	e.age = -9999
	G.freeze = 3
	for i in 16: G.fx.append({x = e.x + randf_range(-20, 20), y = randf_range(-50, -5), vx = randf_range(-6, 6), vy = randf_range(-9, -1), l = randf_range(14, 28), col = Color("#8a5a2a"), r = randf_range(3, 6), star = false})
	if e.k == "wkeg":
		G.spark(e.x, -50, Color("#ff9a30"), 24)
		G.shake = 14
		G.snd.play("boom")
		G.cc("barrel explodes", 70)
		G.buzz(70)
		for m in G.f.slice(2, 4): if m.st != "gone" and absf(m.x - e.x) < 190: G.hurt(m, G.f[0], {d = 26, sp = true, kd = 1, push = 9, vy = -9}, m.x, -90)
		for q in items: if q != e and q.what == "box" and q.age >= 0 and absf(q.x - e.x) < 150: burst(q)
	else:
		G.snd.play("kick", .8, 1.3)
		G.cc("wood breaks", 40)
		if e.get("gift"): item("marb", e.x, -70, "marb")
		elif randf() < .07 + .03 * pk("luck"): item("marb", e.x, -70, "marb")
		if run.get("k", "") == "v": run.n += 1
		spill(e.x, -50, randi_range(2, 4) + int(pk("luck") > 0))
		if randf() < .3 and run.is_empty(): drop_one(e.x)
	items = items.duplicate()
func things(a: Game.FS):
	for e in items:
		if e.age < -5000: continue
		e.age += 1
		if e.what == "box":
			if e.y < -20:
				e.vy += .8
				e.y = minf(-20, e.y + e.vy)
				if e.y == -20: G.shake = maxf(G.shake, 3)
			continue
		if e.what in ["gate", "mount"]: continue
		if e.what == "coin":
			# coins jump out, land, and come to you
			var dx: float = a.x - e.x
			if e.age > 16 and absf(dx) < 190 and a.hp > 0:
				e.x += clampf(dx, -1, 1) * minf(absf(dx), 7 + e.age * .1)
				e.y += clampf((a.y - 70) - e.y, -9, 9)
			elif not e.get("still"):
				e.vy += .7
				e.x = clampf(e.x + e.vx, lo + 20, hi - 20)
				e.y += e.vy
				if e.y > -16:
					e.y = -16
					e.vy *= -.45
					e.vx *= .6
		else:
			e.y = e.y0 + sin(e.age * .06) * 7
			if e.age % 5 == 0: G.fx.append({x = e.x + randf_range(-16, 16), y = e.y + randf_range(-16, 16), vx = 0.0, vy = -.5, l = 9.0, col = Color("#ffd76a") if e.what != "power" else Color("#7fd8ff"), r = 2.4, star = false})
		if absf(e.x - a.x) < 46 and absf(e.y - (a.y - 80)) < 120 and a.hp > 0 and e.age > 8: take(e, a)
	items = items.filter(func(e): return e.age > -5000)
func take(e: Dictionary, a: Game.FS):
	e.age = -9999
	match e.what:
		"coin":
			if run.get("k", "") in ["r", "e"]: purse = 40
			else: pay(1)
			if run: run.got = int(run.get("got", 0)) + 1
			G.snd.play("click", .5, 1.7 + randf() * .3)
			G.spark(e.x, e.y, Color("#ffd76a"), 3)
		"marb":
			G.spark(a.x, -90, Color("#fff4dc"), 12)
			G.snd.play("unlock")
			banner_("Marble", piece())
			G.save()
		"page":
			G.spark(a.x, -90, Color("#ffd76a"), 10)
			got_page = true
			S.pages[area.who] = 1
			G.save()
			G.snd.play("paper")
			var d: Dictionary = G.who(G.ix[area.who])
			a.en = minf(100, a.en + 50)
			banner(d.name, d.fact)
		_:
			G.spark(a.x, -90, Color("#ffd76a"), 10)
			G.snd.play("unlock", .7, 1.3)
			G.cc("bright chime", 50)
			if e.what == "heal": a.hp = minf(100, a.hp + 22)
			else: a.en = minf(100, a.en + 35)

# ---------- rides and escapes ----------
# r: on an animal, up jumps. e: on foot with something big behind you
const MOUNT := {steed = [7.0, .25], stallion = [6.7, .25], camel = [11.6, -.6], moose = [8.6, .2]}
const SIT := [14, -4, 72, -10, 72, -10, 60, 96, 52, 104, 120, 20, 0]
var run := {}
func open_run():
	var ride: bool = node.t == "r"
	area = {st = node.st, name = node.name, who = "", waves = [], choice = null}
	var mt: String = node.get("m", "horse" if ride else "roller")
	if mt == "horse": mt = "steed"
	if not await set_place([S.hero, MOBS[0]], node.st): return
	run = {k = node.t, m = mt, lap = 0, laps = ceili((8600.0 if ride else 7600.0) / (hi - lo)), v = 9.4 if ride else 8.0, hearts = 3, got = 0, tot = 0, gap = 380.0, inv = 0, wipe = 0, t = 0, jb = 0}
	G.fxn.warm([mt, "hurdle", "coin"])
	lap()
	walk_on()
	G.cc("music: " + G.D.music[node.st], 150)
	banner_(node.name, ("Tap Jump" if ui().pad.touch else "Press Space") + (" at the red and white fences. Three falls and you’re off." if ride else " to clear what’s in your way, or punch the crates."))
	run.told = true
func lap():
	var a := G.f[0]
	a.x = lo + 40
	a.y = 0
	a.vy = 0
	items = []
	var ride: bool = run.k == "r"
	if ride:
		item(run.m, a.x, 0, "mount")
		items[-1].lift = 0.0
		items[-1].still = true
	else:
		item(run.m if run.m != "fire" else "roller", a.x - run.gap - 340, 0, "mount")
	var x := lo + (560 if run.lap == 0 else 330)
	while x < hi - 170:
		var sp: float = run.v
		if randf() < .72:
			item("hurdle" if ride or randf() < .5 else "wbox", x, -20 if not ride else 0, "gate")
			for i in 5: coin_at(x + (i - 2) * sp * 5.2, -112 - 52 * (1 - pow((i - 2) / 2.0, 2)))
		else: for i in 5: coin_at(x + i * 44, -64)
		x += sp * randf_range(46, 66) * (1.0 - .035 * run.lap)
func coin_at(x: float, y: float):
	item("coin", x, y, "coin")
	items[-1].still = true
	items[-1].age = 9
	run.tot += 1
# the Jump button: a tap just before landing still counts
func jump(on: bool):
	G.inp[0].u = int(on)
	if on and run: run.jb = 10
# true while the next fence is close enough to jump
func jump_now() -> bool:
	if not run or G.f.is_empty() or G.f[0].y < 0: return false
	for e in items: if e.what == "gate" and e.age >= 0 and e.x - G.f[0].x > 60 and e.x - G.f[0].x < 190: return true
	return false
func run_tick():
	var a := G.f[0]
	run.t += 1
	run.inv = maxi(0, run.inv - 1)
	if a.flash > 0: a.flash -= 1
	if run.wipe > 0:
		run.wipe += 1
		shade.color.a = clampf(1 - absf(run.wipe - 14) / 11.0, 0, 1)
		if run.wipe == 14:
			lap()
			G.shown = false
		if run.wipe > 26:
			run.wipe = 0
			shade.color.a = 0
	var ride: bool = run.k == "r"
	var v: float = run.v + run.lap * .32
	run.jb = maxi(0, run.jb - 1)
	var up: bool = a.I.get("u", 0) or run.jb > 0 or a.buf.get("p", 0) > 0 or a.buf.get("k", 0) > 0
	if ride:
		a.st = "ride"
		a.t += 1
		if up and a.y == 0:
			a.vy = -12.8
			run.jb = 0
			G.snd.play("whoosh")
		for k in a.buf: a.buf[k] = 0
		if a.y < 0 or a.vy < 0:
			a.vy += .74
			a.y = minf(0, a.y + a.vy)
			if a.y == 0:
				a.vy = 0
				G.shake = 4
				G.dust(a.x, 8, 1.3)
		if a.y == 0 and run.t % 15 == 0: G.snd.play("kick", .35, 1.5)
		a.vx = v
		a.x += v
		var m = items.filter(func(e): return e.what == "mount")
		if m:
			m[0].x = a.x
			m[0].lift = -a.y
			m[0].vx = v
			m[0].age += 1 if a.y == 0 else 0
	else:
		for k in ["l", "d", "b"]: a.I[k] = 0
		a.I.r = 1
		ghost.x = a.x + 3000
		ghost.st = "idle"
		ghost.d = a.d
		ghost.n = 1
		tgt = ghost
		a.go = v
		var u0: int = a.I.get("u", 0)
		if run.jb > 0: a.I.u = 1
		G.step(a, ghost)
		a.I.u = u0
		if a.y < 0: run.jb = 0
		smash(a)
		run.gap = minf(420, run.gap + .16)
		for e in items:
			if e.what != "mount": continue
			e.x = a.x - run.gap - (330 if run.m in ["train", "late"] else 60) + sin(run.t * .05) * 16
			e.age += 1
			e.vx = v
		if run.t % 12 == 0: G.shake = maxf(G.shake, 5 - run.gap / 110.0)
		if run.t % 46 == 0: G.snd.play("quake" if run.m in ["roller", "fire"] else "train", clampf(1.3 - run.gap / 420.0, .3, 1))
	for e in items:
		if e.what != "gate" or e.age < 0: continue
		if absf(e.x - a.x) < (38 if ride else 30) and a.y > -52 and run.inv == 0 and not (a.st == "atk" and e.k == "wbox"): trip(e, a)
		elif not ride and e.k == "wbox" and a.st == "atk" and a.t > a.mv.s and e.x > a.x - 10 and e.x - a.x < 110:
			e.what = "box"
			burst(e)
	things(a)
	G.target(a)
	G.F3[0].spring(a.vx * .6, G.t)
	if a.x > hi - 70 and run.wipe == 0:
		run.lap += 1
		if run.lap >= run.laps: return run_end(true)
		run.wipe = 1
func trip(e: Dictionary, a: Game.FS):
	e.age = -9999
	run.inv = 50
	run.hearts -= 1
	run.gap -= 125
	a.flash = 6
	G.freeze = 5
	G.shake = 12
	G.buzz(80)
	G.snd.play("kick")
	G.cc("wood breaks", 50)
	G.fxn.rubble(Vector3(e.x / U, 2, 0), 12, .7, Color(.3, .18, .09), 1.0)
	G.fxn.poof(Vector3(e.x / U, 1.5, 0), 4, 1.3, Color(.6, .55, .48, .5))
	if run.k == "r" and run.hearts <= 0 or run.k == "e" and run.gap < 60: run_end(false)
	elif run.k == "r": G.say("", ["Last chance", "Two left"][run.hearts - 1], 50)
func run_end(ok: bool):
	var r := run
	run = {}
	shade.color.a = 0
	var a := G.f[0]
	a.go = 0
	a.vx = 0
	a.st = "idle"
	a.y = 0
	if not ok:
		items = []
		G.set_(a, "down")
		a.t = 20
		return show_card("Thrown off" if r.k == "r" else "Caught", "", "It was going so well." if r.k == "r" else "Turns out it was faster than it looked.", "Try again", func(): open_run(), true)
	var all: bool = r.got >= r.tot * .75
	var t := "You kept %d of %d coins." % [r.got, r.tot]
	pay(20 + int(r.got))
	if all: t += "\n" + piece()
	else: t += "\nCatch three quarters of them for a piece of marble."
	finish(1)
	items = []
	G.set_(a, "win")
	show_card("Made it", "+20 coins", t, "Back to the map", func(): show_camp())

# ---------- the vault ----------
func vault_start():
	run = {k = "v", t = 60 * 30, n = 0, got = 0, gift = randi_range(5, 11), made = 0}
	for i in 9: crate(lo + 260 + i * (hi - lo - 380) / 8.0, -20)
func crate(x: float, y: float):
	item("wbox" if randf() < .84 else "wkeg", x, y, "box")
	run.made += 1
	if run.made == run.gift:
		items[-1].k = "wbox"
		items[-1].gift = true
func vault_tick():
	run.t -= 1
	if run.t % 60 == 0 and run.t > 0 and (run.t <= 300 or run.t % 600 == 0): G.say("", "%d" % (run.t / 60), 40)
	if items.filter(func(e): return e.what == "box" and e.age >= 0).size() < 8 and run.t % 14 == 0 and run.t > 120:
		var a := G.f[0]
		var x := clampf(a.x + randf_range(150, 520) * (1 if randf() < .5 else -1), lo + 60, hi - 60)
		crate(x, -520)
	if run.t <= 0:
		var r := run
		run = {}
		finish(1)
		for e in items.duplicate(): if e.what == "marb": banner_("Marble", piece())
		items = []
		show_card("Time", "%d broken" % r.n, "You carried out %d coins." % r.got, "Back to the map", func(): show_camp())

# ---------- the riddle door ----------
func ask():
	var q: Array = node.ask
	face_off()
	var o: Array = q[1].duplicate()
	o.shuffle()
	choose(q[0], o, func(i):
		talkp.visible = false
		if o[i] == q[1][int(q[2])]:
			G.snd.play("unlock")
			pay(40)
			var t := piece()
			finish(1)
			show_card("The door opens", "+40 coins", q[1][int(q[2])] + ". " + t, "Back to the map", func(): show_camp())
		else:
			G.snd.play("quake")
			walk_on()
			banner_("Wrong", "It was " + q[1][int(q[2])] + ". The guards heard you.")
			var a := G.f[0]
			gate = [clampf(a.x - 330, lo + 20, hi), clampf(a.x + 330, lo, hi)]
			groups = wave(lv() * 2 + 1)
			groups.append(["b"])
			pause_n = 12
			ei = 0
			evs = [{x = lo, k = "wave0"}, {x = lo, k = "exit"}])
# ---------- meeting someone ----------
# no walking past: whoever stands on the road wants a fight
func meet():
	enter(1)
# someone steps in and the fight starts. their first line shows as a bubble while they walk up
func enter(i: int):
	var a := G.f[0]
	var g := G.f[i]
	a.vx = 0
	a.y = 0
	a.vy = 0
	a.rot = 0
	G.set_(a, "idle")
	a.go = 0
	a.x = clampf(a.x, lo + 60, hi - 330)
	a.f = 1
	g.st = "idle"
	g.y = 0
	g.x = a.x + 300
	g.f = -1
	duel(i)
var di := 1
var stash := []
func duel(who_i := 1):
	talkp.visible = false
	all_f = G.f
	all_b = G.F3
	di = who_i
	for i in range(2, all_b.size()): all_b[i].visible = false
	for b in all_b: b.visible = false
	var g := all_f[di]
	G.f = [all_f[0], g]
	G.F3 = [all_b[0], all_b[di]]
	for i in 2:
		var o := G.f[i]
		var q := G.mk(o.i, i)
		q.x = o.x
		q.f = o.f
		q.pose = o.pose
		q.en = o.en if i == 0 else 40.0
		q.pw = o.pw
		q.df = o.df
		q.top = o.top
		q.dm = o.dm
		G.f[i] = q
	G.f[0].I = G.inp[0]
	G.f[0].hp = maxf(75, all_f[0].hp)
	G.f[0].burn = 0
	if pro:
		G.f[1].df = .3
		G.f[1].pw = 1.25
		G.f[0].df = .8
	elif area.who == "cura":
		G.f[1].hp = 100 - 7 * S.tyr.size()
		G.f[1].df = .8
	else: G.f[1].df = 1.35 - .05 * lv() - (.12 if node.get("boss") else 0.0)
	var d: Dictionary = G.f[1].d
	G.f[1].quote = ["So you’re awake. I liked you better asleep." if pro else A.say.get(area.who, ""), ""]
	G.f[1].said = 230
	G.B0 = clampf(g.x - 760, lo, hi)
	G.B1 = hi
	G.ents = []
	stash = items
	items = []
	G.pt = 0
	G.t0 = 120
	G.time = 60 * 99
	G.final = 0
	G.phase = "intro"
	ui().show_phase()
var told := {}
# before a big fight: rivals first, then whoever holds the road
func before(cb: Callable) -> bool:
	if pro: return false
	if G.rival_before(cb): return true
	var b: Dictionary = stops.boss()
	if b.is_empty() or told.has(node.id): return false
	told[node.id] = 1
	G.tell(b.s, 0, b.n, "", cb)
	return true
func after(cb: Callable):
	if pro: return cb.call()
	if G.rival_after(G.f[0], cb): return
	var b: Dictionary = stops.boss()
	if b.is_empty() or S.done.get(node.id, 0) == 1: return cb.call()
	G.tell(b.w, 0, b.n, "", cb, false)
func duel_tick():
	stops.boss_tick()
	var g := G.f[1]
	ally_t = maxi(0, ally_t - 1)
	reach(G.f[0])
	power()
	scorch()
	if pro and G.phase == "fight" and (G.f[0].hp < 45 or g.hp < 72 or G.pt > 60 * 26):
		G.f[0].hp = maxf(G.f[0].hp, 20)
		pro_end()
		return
	if area.who == "cura" and not pro and not half and g.hp < 55 and g.st in Game.FREE:
		half = true
		g.champ = true
		g.turn = .5
		G.F3[1].look_param("stone", 1)
		g.en = 100
		g.inv = 50
		G.snd.play("stone")
		G.cc("stone cracks and spreads")
		G.say("The stone wakes", "He takes less damage now", 100)
func pro_end():
	duel_over(true)
func duel_over(won: bool):
	all_f[0] = G.f[0]
	all_f[di] = G.f[1]
	all_f[di].n = di
	G.f = all_f
	G.F3 = all_b
	all_f = []
	all_b = []
	G.B0 = lo
	G.B1 = hi
	G.ents = []
	items = stash
	stash = []
	if pro: return thrown()
	if not won: return lost()
	won_him = true
	spill(G.f[1].x, -80, 10 + 4 * lv() + (20 if node.get("boss") else 0))
	var rv := G.rival(S.hero, area.who)
	if rv: spill(G.f[1].x, -80, 10 + 4 * lv())
	if node.get("boss") and S.done.get(node.id, 0) != 1: G.sv.chip = int(G.sv.chip) + 2
	stops.marks = []
	G.f[0].hp = maxf(G.f[0].hp, 40)
	var g := G.f[1]
	g.hp = maxf(g.hp, 12)
	face_off()
	ui().show_phase()
	after(settle)
func settle():
	var g := G.f[1]
	if area.choice == null: return joined()
	G.F3[1].look_param("stone", 1)
	g.turn = maxf(.3, g.turn if g.turn < 1 else 0.0)
	G.snd.play("stone", .7)
	ui().show_phase()
	choose(area.choice.q, area.choice.get("ask", ["Free him", "Leave him in stone"]), func(i): decide(i == 0))
func face_off():
	var a := G.f[0]
	var g := G.f[1]
	G.phase = "scene"
	for q in [a, g]:
		q.vx = 0
		q.y = 0
		q.vy = 0
		q.rot = 0
		q.said = 0
		q.go = 0
		G.set_(q, "idle")
	if absf(a.x - g.x) < 120: a.x = clampf(g.x - 150, lo + 40, hi) if g.x > lo + 260 else g.x + 150
	a.f = 1 if g.x > a.x else -1
	g.f = -a.f
func decide(free: bool):
	var g := G.f[1]
	var id: String = area.who
	if free:
		melt = g
		G.snd.play("unlock")
		if id != "cura": S.tyr[id] = 1
		talkp.visible = false
		who_talks = g
		var me2 := tok
		get_tree().create_timer(2.4).timeout.connect(func():
			if me2 != tok: return
			if id == "cura": finale(true)
			else: joined())
	else:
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
			else: then_end())
func joined():
	recruit(area.who)
	G.say("", G.who(G.ix[area.who]).name + " joins you. You can play as them now.", 170)
	then_end()
func then_end():
	go_t = 260
	walk_on()
func leave():
	if node.t == "q":
		finish(1)
		return show_card("Through the door", "", "The hard way still counts.", "Back to the map", func(): show_camp())
	var hp := G.f[0].hp
	if not won_him:
		finish(2)
		return show_camp()
	var n := 1 + int(deaths == 0) + int(hp >= 50)
	G.sv.chip = int(G.sv.chip) + maxi(0, n - int(S.stars.get(node.id, 0)))
	S.stars[node.id] = maxi(n, int(S.stars.get(node.id, 0)))
	deaths = 0
	finish(1)
	show_perks(n)
var deaths := 0
func lost():
	deaths += 1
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
		for i in [2, 3]: if i < G.f.size(): G.f[i].st = "gone"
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
		if ei and evs[ei - 1].k == "meet" and not won_him: ei -= 1
		G.f[1].st = "gone" if G.f[1].st != "statue" and not won_him else G.f[1].st
		arm()
		a.df = pow(.87, pk("skin"))
		walk_on(), true))
func finale(free: bool):
	var n: int = S.tyr.size()
	var k := ("free" if free else "leave") + ("0" if n == 0 else ("3" if n > 3 else "1"))
	S.on = false
	S.runs = int(S.get("runs", 0)) + 1
	if not G.sv.adv.has("seen"): S.seen = {}
	S.seen[k] = 1
	if free:
		G.sv.own.cura = G.sv.own.get("cura", 0) + 1
		if not G.sv.by.has("cura"): G.sv.by.cura = S.hero
	G.unlock(["cura"])
	G.save()
	show_card("The doors open", "", A.end[k] + "\n\nMemory pages: %d of 38.  Greats at your side: %d." % [S.pages.size(), S.free.size()], "The end", func(): G.menu())

# ---------- choices ----------
func choose(q: String, o: Array, cb: Callable, hint := ""):
	who_talks = G.f[1] if node.t == "f" else null
	for z in G.f: z.said = 0
	tn.text = G.f[1].d.name if node.t == "f" else ("Riddle" if node.t == "q" else "")
	tn.visible = tn.text != ""
	tx.text = q
	tx.visible = q != ""
	qn.text = hint
	qn.visible = hint != ""
	more.visible = false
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
	if run.get("k", "") == "fall":
		run.t += 1
		var a := G.f[0]
		for i in 5:
			var w := randf() * TAU
			var R := randf_range(6, 13)
			G.fxn.ember(Vector3(a.x / U + cos(w) * R, 7 + sin(w) * R, randf_range(-3, 3)), Vector3(-cos(w) - sin(w) * .8, -sin(w) + cos(w) * .8, 0) * .5, 20, Color(3.4, 2.4, .9))
		if run.t > 40: a.y = -minf(1, (run.t - 40) / 70.0) * 130
		shade.color = Color(1, .95, .82, clampf((run.t - 110) / 40.0, 0, 1))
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
			var z := vw / U / 2.0
			return {x = h.x + who_talks.f * .9, w = z, y = maxf(12.1, h.y - .13 * z * vs.y / vs.x), k = .085}
		var g := G.f[mini(1, G.f.size() - 1)]
		var m := (a.x + g.x) / 2 if absf(a.x - g.x) < 500 else a.x
		return {x = m / U, w = vw / U / 1.25, y = 7.0, k = .08}
	if run.get("k", "") in ["r", "e"]:
		var z := maxf(vw * 1.16, 900)
		return {x = clampf(a.x + (150 if run.k == "r" else 10), lo - 250 + z / 2, hi + 250 - z / 2) / U, w = z / U, y = 0.0, k = .16}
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
var shade := ColorRect.new()
var purse_l: Label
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
	tap.mouse_filter = Control.MOUSE_FILTER_IGNORE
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
	full(card)
	full(camp)
	shade.color = Color(0, 0, 0, 0)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	u.root.add_child(shade)
	u.root.move_child(shade, 0)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	purse_l = u.lab(Label.new(), u.fb, 34, u.SUN, 9)
	purse_l.visible = false
	u.root.add_child(purse_l)
	u.place(purse_l, [0, 0, 0, 0], [84, 116, 260, 162])
	var ci: Control = Coin.new()
	purse_l.add_child(ci)
	ci.position = Vector2(-26, 25)
func foc(b):
	if is_instance_valid(b) and b.is_inside_tree(): b.grab_focus()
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
	shade.color.a = 0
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
		if S.pro: show_camp()
		else: G.menu()))
	card.visible = true
	foc.call_deferred(b1)
# ---------- the map ----------
class Coin extends Control:
	func _draw():
		draw_circle(Vector2.ZERO, 15, Color("#6b430c"))
		draw_circle(Vector2.ZERO, 13, Color("#e7a92c"))
		draw_arc(Vector2.ZERO, 9, 0, TAU, 24, Color("#fbdc7a"), 2.5, true)
class Chip extends Control:
	func _draw():
		draw_colored_polygon([Vector2(-14, 4), Vector2(-6, -13), Vector2(9, -11), Vector2(15, 5), Vector2(3, 14)], Color("#8d8577"))
		draw_colored_polygon([Vector2(-10, 3), Vector2(-4, -9), Vector2(7, -8), Vector2(1, 5)], Color("#f4eee2"))
		draw_colored_polygon([Vector2(1, 5), Vector2(7, -8), Vector2(12, 4), Vector2(3, 11)], Color("#cfc7b8"))
class MapView extends Control:
	var V
	var e: Dictionary
	var sel := ""
	var tex: Texture2D
	var faces := {}
	var r := Rect2()
	var R := 40.0
	func at(n: Dictionary) -> Vector2: return Vector2((n.x - r.position.x) / r.size.x * size.x, (n.y - r.position.y) / r.size.y * size.y)
	func fit():
		if e.is_empty() or size.y < 10: return
		R = clampf(size.y * .072, 30, 42)
		var xs: Array = e.nodes.map(func(n): return n.x)
		var ys: Array = e.nodes.map(func(n): return n.y)
		var asp := size.x / size.y
		# one step across the picture is twice as long as one step down it
		var w := .3
		for k in 6:
			var pad := R * 2.0 / size.x * w
			w = maxf(.3, maxf(xs.max() - xs.min() + pad * 2, (ys.max() - ys.min() + pad * 4.4) * asp / 2))
		w = minf(w, minf(1.0, asp / 2))
		var h := w / asp * 2
		r = Rect2(clampf((xs.max() + xs.min()) / 2 - w / 2, 0, 1 - w), clampf((ys.max() + ys.min()) / 2 - h * .5, 0, 1 - h), w, h)
	func _ready():
		tex = load("res://sup/map.jpg")
		resized.connect(func():
			fit()
			queue_redraw())
	func face(id: String) -> Texture2D:
		if not faces.has(id): faces[id] = load("res://faces/%s.jpg" % id)
		return faces[id]
	func disc(c: Vector2, q: float, t: Texture2D, m: Color):
		var p := PackedVector2Array()
		var u := PackedVector2Array()
		var a := float(t.get_width()) / t.get_height()
		for i in 40:
			var v := Vector2(cos(i / 40.0 * TAU), sin(i / 40.0 * TAU))
			p.append(c + v * q)
			u.append(Vector2(.5 + v.x * .5 * minf(1, 1 / a), (.5 if a >= 1 else .5 * a) + v.y * .5 * minf(1, a)))
		draw_colored_polygon(p, m, u, t)
	func icon(k: String, c: Vector2, s: float, col: Color):
		match k:
			"r":
				draw_arc(c + Vector2(0, -s * .1), s * .5, PI * .82, PI * 2.18, 24, col, s * .2, true)
				for i in 5:
					var w := PI + i / 4.0 * PI
					draw_circle(c + Vector2(cos(w), sin(w)) * s * .5 + Vector2(0, -s * .1), s * .045, Color(0, 0, 0, .6))
			"e":
				draw_circle(c + Vector2(-s * .28, 0), s * .34, col)
				for i in 3: draw_line(c + Vector2(s * .18, (i - 1) * s * .26), c + Vector2(s * (.62 - .1 * absi(i - 1)), (i - 1) * s * .26), col, s * .1, true)
			"v":
				draw_rect(Rect2(c - Vector2(s, s) * .45, Vector2(s, s) * .9), col, false, s * .13)
				draw_line(c - Vector2(s, s) * .42, c + Vector2(s, s) * .42, col, s * .12, true)
				draw_line(c + Vector2(-s, s) * .42, c + Vector2(s, -s) * .42, col, s * .12, true)
			"q": draw_string(V.ui().ft, c + Vector2(-s * .5, s * .42), "?", HORIZONTAL_ALIGNMENT_CENTER, s, int(s * 1.25), col)
			"c":
				for d in [-1, 1]:
					draw_arc(c + Vector2(d * s * .34, s * .14), s * .27, 0, TAU, 20, col, s * .1, true)
					for i in 3: draw_line(c + Vector2(d * s * .34, s * .14) - Vector2.from_angle(i * PI / 3) * s * .25, c + Vector2(d * s * .34, s * .14) + Vector2.from_angle(i * PI / 3) * s * .25, col, s * .045, true)
				draw_colored_polygon([c + Vector2(-s * .6, -s * .1), c + Vector2(-s * .45, -s * .5), c + Vector2(s * .1, -s * .42), c + Vector2(s * .5, -s * .1)], col)
			"s":
				draw_colored_polygon([c + Vector2(-s * .62, s * .16), c + Vector2(s * .62, s * .16), c + Vector2(s * .4, s * .5), c + Vector2(-s * .42, s * .5)], col)
				draw_line(c + Vector2(0, s * .16), c + Vector2(0, -s * .62), col, s * .09, true)
				draw_colored_polygon([c + Vector2(s * .08, -s * .56), c + Vector2(s * .52, s * .04), c + Vector2(s * .08, s * .04)], col)
				draw_colored_polygon([c + Vector2(-s * .08, -s * .4), c + Vector2(-s * .44, s * .04), c + Vector2(-s * .08, s * .04)], col)
			"h":
				draw_arc(c + Vector2(0, s * .3), s * .62, PI * 1.17, PI * 1.83, 24, col, s * .1, true)
				draw_arc(c + Vector2(0, -s * .3), s * .62, PI * .17, PI * .83, 24, col, s * .1, true)
				draw_circle(c, s * .19, col)
			"m":
				for i in 3:
					var o := c + Vector2(0, s * (.3 - i * .27))
					draw_circle(o + Vector2(0, s * .07), s * .42, Color(0, 0, 0, .35))
					draw_circle(o, s * .42, col)
					draw_arc(o, s * .3, 0, TAU, 20, Color(0, 0, 0, .4), s * .05, true)
			"home":
				draw_colored_polygon([c + Vector2(-s * .62, -s * .12), c + Vector2(0, -s * .55), c + Vector2(s * .62, -s * .12)], col)
				for i in 4: draw_rect(Rect2(c + Vector2(-s * .5 + i * s * .29, -s * .06), Vector2(s * .13, s * .42)), col)
				draw_rect(Rect2(c + Vector2(-s * .6, s * .38), Vector2(s * 1.2, s * .12)), col)
	func _draw():
		if tex == null or e.is_empty(): return
		var S: Dictionary = V.S
		var ts := tex.get_size()
		draw_texture_rect_region(tex, Rect2(Vector2.ZERO, size), Rect2(r.position * ts, r.size * ts))
		var u = V.ui()
		for n in e.nodes:
			var a := at(n)
			var t := Vector2((n.tx - r.position.x) / r.size.x * size.x, (n.ty - r.position.y) / r.size.y * size.y)
			if a.distance_to(t) > R * .8:
				draw_line(a, t, Color(.16, .09, .04, .6), 2, true)
				draw_circle(t, 4, Color(.16, .09, .04, .8))
		for n in e.nodes:
			for q in n.to:
				var o: Dictionary = V.find(q)
				var a := at(n)
				var b := at(o)
				var on: bool = S.done.has(n.id)
				var d := b - a
				var m := (a + b) / 2 + Vector2(-d.y, d.x) * .14 * (1 if n.id < q else -1)
				var L := maxi(4, int(d.length() / 15))
				for i in range(1, L):
					var k := i / float(L)
					var p := a.lerp(m, k).lerp(m.lerp(b, k), k)
					if p.distance_to(a) < R + 5 or p.distance_to(b) < R + 7: continue
					draw_circle(p, 4.4 if on else 3.2, Color("#7a1f14") if on else Color(.22, .13, .07, .5))
		for n in e.nodes:
			var c := at(n)
			var op: bool = V.open_n(n, e)
			var dn := int(S.done.get(n.id, 0))
			var q := R * (1.28 if n.get("boss") else (1.0 if n.t == "f" else .82))
			if n.id == sel: draw_circle(c, q + 11 + 2 * sin(Time.get_ticks_msec() * .005), Color(1, .84, .35, .5))
			draw_circle(c + Vector2(2, 5), q + 4, Color(0, 0, 0, .35))
			draw_circle(c, q + 4, Color("#e7a92c") if dn == 1 else (Color("#b9b2a2") if dn == 2 else (Color("#a32a1b") if n.get("boss") and op else (Color("#3a2413") if op else Color("#54493c")))))
			if n.t == "f":
				if op or n.get("boss"): disc(c, q, face(n.who), Color.WHITE if op else Color(.3, .27, .25))
				else:
					draw_circle(c, q, Color("#7d7060"))
					icon("home" if n.who == "cura" else "q", c, q * .9, Color(.2, .15, .1, .7))
			else:
				draw_circle(c, q, Color("#efe0bb") if op else Color("#8d806c"))
				icon(n.t, c, q * 1.05, Color("#5a2414") if op else Color(.25, .2, .15, .6))
			if n.get("boss"):
				# a crown for whoever holds the road
				var h := c + Vector2(0, -q - 3)
				var w := q * .46
				draw_colored_polygon([h + Vector2(-w, 2), h + Vector2(-w * 1.15, -w * .95), h + Vector2(-w * .5, -w * .4), h + Vector2(0, -w * 1.25), h + Vector2(w * .5, -w * .4), h + Vector2(w * 1.15, -w * .95), h + Vector2(w, 2)], Color("#e7a92c") if op else Color("#8d806c"))
			if dn:
				var b := c + Vector2(q * .72, q * .72)
				draw_circle(b, 13, Color("#1d140c"))
				if dn == 1: draw_polyline([b + Vector2(-6, 0), b + Vector2(-1.5, 5), b + Vector2(7, -5)], Color("#ffd76a"), 3.5, true)
				else: draw_line(b + Vector2(-6, 0), b + Vector2(6, 0), Color("#d8d0c0"), 3.5, true)
		# where you are
		var h: Dictionary = V.find(S.at) if S.at else {}
		if h and e.nodes.has(h):
			var c := at(h) + Vector2(-R * .95, -R * .95)
			draw_circle(c, 23, Color("#fff4dc"))
			disc(c, 20, face(S.hero), Color.WHITE)
	func _process(_d): if visible: queue_redraw()
	func _gui_input(ev: InputEvent):
		if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
			var best := {}
			for n in e.nodes:
				if at(n).distance_to(ev.position) < R * 1.5 and (best.is_empty() or at(n).distance_to(ev.position) < at(best).distance_to(ev.position)): best = n
			if best: V.pick_n(best)
var mv: MapView
var tab := 0
var info: HBoxContainer
func next_n(e: Dictionary) -> Dictionary:
	for n in e.nodes: if open_n(n, e) and not S.done.has(n.id): return n
	return e.nodes[-1]
func txt_(t: String, f, s: int, c: Color, o := 0) -> Label:
	var l: Label = ui().lab(Label.new(), f, s, c, o)
	l.text = t
	return l
func show_camp():
	load_run()
	if not S.pro and S.done.is_empty(): return show_start()
	tab = mini(int(S.era), A.eras.size() - 1)
	show_map()
func panel_on():
	tok += 1
	clear(camp)
	G.phase = "camp"
	G.items_off()
	purse_l.visible = false
	shade.color.a = 0
	ui().show_phase()
	camp.visible = true
func show_start():
	panel_on()
	var u = ui()
	var t: TextureRect = u.pic("res://sup/map.jpg", TextureRect.STRETCH_KEEP_ASPECT_COVERED)
	camp.add_child(t)
	t.modulate = Color(.32, .3, .3)
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 14)
	camp.add_child(v)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 40)
	for q in [["The Long Way Home", u.ft, 56, u.SUN], ["You wake up in a museum outside of time. The Curator wants you on a pedestal.", u.fc, 29, u.WHITE], ["You start as Harriet Tubman. She knows the way out of places like this.", u.fc, 27, u.SKY], ["The story is made up. The facts on the memory pages are real.", u.fx_, 21, u.WHITE]]:
		var l := txt_(q[0], q[1], q[2], q[3])
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 12)
	v.add_child(h)
	h.add_child(u.btn("Back", func(): G.menu()))
	var b: Button = u.btn("Open your eyes", func(): prologue(), true)
	b.custom_minimum_size.x = 260
	h.add_child(b)
	foc.call_deferred(b)
func show_map(id := ""):
	panel_on()
	var u = ui()
	var e: Dictionary = A.eras[tab]
	mv = MapView.new()
	mv.V = self
	mv.e = e
	camp.add_child(mv)
	mv.clip_contents = true
	u.place(mv, [0, 0, 1, 1], [0, 92, 0, -158])
	mv.set_deferred("size", u.root.size - Vector2(0, 250))
	mv.fit()
	var top := ColorRect.new()
	top.color = Color(u.INK, .86)
	camp.add_child(top)
	u.place(top, [0, 0, 1, 0], [0, 0, 0, 92])
	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 10)
	top.add_child(th)
	th.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
	th.add_child(u.btn("Leave", func(): G.menu()))
	var bk: Button = u.btn("<", func():
		tab -= 1
		show_map())
	bk.disabled = tab == 0
	th.add_child(bk)
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.alignment = BoxContainer.ALIGNMENT_CENTER
	tv.add_theme_constant_override("separation", -4)
	th.add_child(tv)
	for q in [[e.name, u.ft, 32, u.SUN], [e.years, u.fb, 22, u.WHITE]]:
		var l := txt_(q[0], q[1], q[2], q[3])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.clip_text = true
		tv.add_child(l)
	var nx: Button = u.btn(">", func():
		tab += 1
		show_map())
	nx.disabled = tab >= mini(int(S.era), A.eras.size() - 1)
	th.add_child(nx)
	var cw := txt_("      %d" % int(S.coin), u.fb, 30, u.SUN)
	cw.custom_minimum_size.x = 104
	var ci := Coin.new()
	cw.add_child(ci)
	ci.position = Vector2(18, 32)
	th.add_child(cw)
	var bot := ColorRect.new()
	bot.color = Color(u.INK, .9)
	camp.add_child(bot)
	u.place(bot, [0, 1, 1, 1], [0, -158, 0, 0])
	info = HBoxContainer.new()
	info.add_theme_constant_override("separation", 16)
	bot.add_child(info)
	info.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 16)
	pick_n(find(id) if id else next_n(e))
func pick_n(n: Dictionary):
	var u = ui()
	if mv.sel: G.snd.play("click")
	mv.sel = n.id
	clear(info)
	var e: Dictionary = mv.e
	var op := open_n(n, e)
	var hb := Button.new()
	hb.custom_minimum_size = Vector2(108, 126)
	for k in ["normal", "hover", "pressed"]: hb.add_theme_stylebox_override(k, u.box(Color(G.who(G.ix[S.hero]).bg), 10, 3, u.SUN))
	hb.add_theme_stylebox_override("focus", u.box(Color(0, 0, 0, 0), 10, 4, u.WHITE))
	var t: TextureRect = u.pic("res://faces/%s.jpg" % S.hero, TextureRect.STRETCH_KEEP_ASPECT_COVERED)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(t)
	u.place(t, [0, 0, 1, 1], [5, 5, -5, -5])
	var hl := txt_("Change", u.fb, 19, u.WHITE, 7)
	hl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hb.add_child(hl)
	u.place(hl, [0, 1, 1, 1], [0, -32, 0, -4])
	hb.pressed.connect(func(): show_people())
	info.add_child(hb)
	# the weapon in hand, one tap from the others
	owned()
	var wb := Button.new()
	wb.custom_minimum_size = Vector2(108, 126)
	for k in ["normal", "hover", "pressed"]: wb.add_theme_stylebox_override(k, u.box(Color("#3b2a1c"), 10, 3, u.SUN))
	wb.add_theme_stylebox_override("focus", u.box(Color(0, 0, 0, 0), 10, 4, u.WHITE))
	var wi: TextureRect = u.pic("res://sup/i/%s.png" % (S.eq if S.eq else "fist"), TextureRect.STRETCH_KEEP_ASPECT_CENTERED)
	wi.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wb.add_child(wi)
	u.place(wi, [0, 0, 1, 1], [6, 4, -6, -30])
	var wl := txt_("Weapon", u.fb, 19, u.WHITE, 7)
	wl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	wb.add_child(wl)
	u.place(wl, [0, 1, 1, 1], [0, -32, 0, -4])
	wb.pressed.connect(func(): show_market(false))
	info.add_child(wb)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 0)
	info.add_child(v)
	var dn := int(S.done.get(n.id, 0))
	var nm: String = G.who(G.ix[n.who]).name if n.who else ""
	var ln := ""
	if not op: ln = "The road isn’t open yet. Clear a stop that leads here."
	elif n.t == "f":
		ln = "%s holds the road. Win to open the next era." % nm if n.get("boss") else (("%s is with you. Come back to fight for coins." % nm) if S.free.has(n.who) else "%s is here. Win, and they join you." % nm)
		if n.get("boss") and dn == 1: ln = "The road is open."
		if n.who == "cura": ln = "The Curator is waiting."
	else: ln = n.sub
	for q in [[KINDS[n.t] + ("" if n.t != "f" else ", " + n.sub), u.fb, 21, u.SKY], [n.name if op or n.get("boss") else "Unknown", u.ft, 31, u.SUN], [ln, u.fc, 25, u.WHITE]]:
		var l := txt_(q[0], q[1], q[2], q[3])
		l.autowrap_mode = TextServer.AUTOWRAP_WORD if q[1] == u.fc else TextServer.AUTOWRAP_OFF
		l.clip_text = q[1] != u.fc
		v.add_child(l)
	if op and n.who and not n.who in ["cura"]:
		# somebody you already have may know this person
		var mine: Array = [A.start] + S.free
		var q := G.rival(S.hero, n.who)
		if q and G.rseen(q.r) < 2: v.add_child(txt_("Rivals: %s. Double coins." % q.r.t, u.fb, 20, u.SUN))
		elif q.is_empty():
			for id in mine:
				var z := G.rival(id, n.who)
				if z and G.rseen(z.r) < 2:
					v.add_child(txt_("%s knows them. Change to see their story." % G.who(G.ix[id]).name, u.fb, 20, u.SUN))
					break
	if n.who and S.mp.get(n.who, 0) and not S.free.has(n.who): v.add_child(txt_("Marble: %d of %d" % [int(S.mp[n.who]), A.pieces], u.fb, 20, u.SUN))
	var g: Button = u.btn("Go again" if dn else "Go", func():
		G.save()
		go(n), true)
	g.custom_minimum_size = Vector2(190, 84)
	g.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	g.disabled = not op
	info.add_child(g)
	if op: foc.call_deferred(g)
func grid_page(title: String, sub: String) -> HFlowContainer:
	panel_on()
	var u = ui()
	var bg := ColorRect.new()
	bg.color = Color(u.INK, .97)
	camp.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	camp.add_child(v)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 22)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	v.add_child(h)
	var b: Button = u.btn("Back to the map", func(): show_map())
	h.add_child(b)
	foc.call_deferred(b)
	var l := txt_(title, u.ft, 38, u.SUN)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.clip_text = true
	h.add_child(l)
	var cw := txt_("      %d" % int(S.coin), u.fb, 32, u.SUN)
	cw.custom_minimum_size.x = 120
	var ci := Coin.new()
	cw.add_child(ci)
	ci.position = Vector2(18, 24)
	h.add_child(cw)
	var mw := txt_("      %d" % int(G.sv.chip), u.fb, 32, u.WHITE)
	mw.custom_minimum_size.x = 100
	mw.tooltip_text = "Marble chips"
	var mi := Chip.new()
	mw.add_child(mi)
	mi.position = Vector2(18, 24)
	h.add_child(mw)
	var s := txt_(sub, u.fc, 25, u.WHITE)
	s.autowrap_mode = TextServer.AUTOWRAP_WORD
	v.add_child(s)
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(sc)
	var f := HFlowContainer.new()
	f.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	f.alignment = FlowContainer.ALIGNMENT_CENTER
	f.add_theme_constant_override("h_separation", 12)
	f.add_theme_constant_override("v_separation", 12)
	sc.add_child(f)
	return f
func show_people():
	var u = ui()
	var f := grid_page("Who walks?", "Everyone you’ve won over, or put back together piece by piece.")
	var ids: Array = [A.start]
	for id in S.free: if not ids.has(id): ids.append(id)
	for id in ids + S.mp.keys().filter(func(q): return not S.free.has(q)):
		var mine: bool = ids.has(id)
		var b := Button.new()
		b.custom_minimum_size = Vector2(140, 172)
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		for k in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(k, u.box(Color(G.who(G.ix[id]).bg) if mine else Color("#4b453d"), 10, 5 if id == S.hero else 2, u.SUN if id == S.hero else u.INK))
		b.add_theme_stylebox_override("focus", u.box(Color(0, 0, 0, 0), 10, 4, u.WHITE))
		var t: TextureRect = u.pic("res://faces/%s.jpg" % id, TextureRect.STRETCH_KEEP_ASPECT_COVERED)
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if not mine: t.modulate = Color(.45, .45, .45)
		b.add_child(t)
		u.place(t, [0, 0, 1, 1], [6, 6, -6, -34])
		var l := txt_(G.who(G.ix[id]).name if mine else "%d of %d" % [int(S.mp[id]), A.pieces], u.fb, 18, u.WHITE, 7)
		l.clip_text = true
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.add_child(l)
		u.place(l, [0, 1, 1, 1], [4, -32, -4, -5])
		b.disabled = not mine
		b.pressed.connect(func():
			G.snd.play("click")
			S.hero = id
			G.save()
			show_map())
		f.add_child(b)
	if S.done.size():
		var r: Button = u.btn("Tap again to erase this run" if sure else "Start over", func():
			if sure:
				var n: int = S.get("runs", 0)
				sure = false
				G.sv.adv = fresh()
				G.sv.adv.runs = n
				G.save()
				show_camp()
			else:
				sure = true
				show_people())
		f.add_child(r)
var sure := false
func show_market(buy: bool):
	var u = ui()
	var f := grid_page(node.name if buy else "Weapons", "Coins buy weapons. Each era’s market sells more of them." if buy else "Tap one to fight with it. Markets on the map sell the rest, and they stay yours in every mode.")
	owned()
	smith(f, buy)
	var none := {id = "", name = "Their own", cost = 0, t = "What they always carry.", up = "Nothing extra.", era = 0}
	for w in [none] + A.weapons:
		var own: bool = w.id == "" or S.wep.has(w.id)
		if buy and w.era > S.era: continue
		var on: bool = S.eq == w.id
		var b := Button.new()
		b.custom_minimum_size = Vector2(236, 296)
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		for k in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(k, u.box(Color("#3b2a1c") if own else Color("#251b13"), 12, 5 if on else 2, u.SUN if on else Color("#6b5133")))
		b.add_theme_stylebox_override("focus", u.box(Color(0, 0, 0, 0), 12, 4, u.WHITE))
		if w.id:
			var t: TextureRect = u.pic("res://sup/i/%s.png" % w.id, TextureRect.STRETCH_KEEP_ASPECT_CENTERED)
			t.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(t)
			u.place(t, [0, 0, 1, 0], [10, 6, -10, 112])
		else:
			var t: TextureRect = u.pic("res://faces/%s.jpg" % S.hero, TextureRect.STRETCH_KEEP_ASPECT_CENTERED)
			t.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(t)
			u.place(t, [0, 0, 1, 0], [10, 10, -10, 110])
		var v := VBoxContainer.new()
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_theme_constant_override("separation", 2)
		b.add_child(v)
		u.place(v, [0, 0, 1, 1], [10, 118, -10, -8])
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		for q in [[w.name, u.fb, 24, u.SUN], [w.up, u.fx_, 18, u.WHITE], [w.t, u.fx_, 16, u.SKY], ["In hand" if on else ("Use it" if own else ("%d coins" % int(w.cost) if buy else "Sold in " + A.eras[int(w.era)].name)), u.fb, 22, u.SUN if own or S.coin >= w.cost else Color("#c98a7a")]]:
			var l := txt_(q[0], q[1], q[2], q[3])
			l.autowrap_mode = TextServer.AUTOWRAP_WORD
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			l.mouse_filter = Control.MOUSE_FILTER_IGNORE
			v.add_child(l)
		if own and w.id and wlv(w.id):
			var st := txt_("◆".repeat(wlv(w.id)), u.fx_, 26, [u.WHITE, Color("#cfe0f2"), u.SUN, Color("#7fe6ff")][wlv(w.id)], 6)
			b.add_child(st)
			u.place(st, [0, 0, 1, 0], [12, 4, -8, 40])
		b.pressed.connect(func():
			if not own and not buy: return G.snd.play("block")
			if not own:
				if S.coin < w.cost: return G.snd.play("block")
				S.coin = int(S.coin) - int(w.cost)
				S.wep.append(w.id)
				owned()
				G.snd.play("unlock")
			else: G.snd.play("clang", .6)
			S.eq = w.id
			G.save()
			show_market(buy))
		f.add_child(b)
	if buy:
		var b: Button = u.btn("A piece of marble\n50 coins", func():
			if S.coin < 50: return G.snd.play("block")
			S.coin = int(S.coin) - 50
			var t := piece()
			G.snd.play("unlock")
			G.save()
			show_market(true)
			banner_("Marble", t))
		b.custom_minimum_size = Vector2(236, 296)
		b.disabled = S.coin < 50
		f.add_child(b)

# the smith: coins and marble chips make the weapon in your hand better, three times
func smith(f: HFlowContainer, buy: bool):
	var u = ui()
	if S.eq == "": return
	var id: String = S.eq
	var w := wdat(id)
	var n := wlv(id)
	var b := Button.new()
	b.custom_minimum_size = Vector2(484, 296)
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	var co: int = int(A.up.coin[mini(n, 2)]) + int(w.cost) / 4
	var ch := int(A.up.chip[mini(n, 2)])
	var can: bool = n < 3 and S.coin >= co and G.sv.chip >= ch
	for k in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(k, u.box(Color("#4a2f12") if n < 3 else Color("#12323a"), 12, 4, u.SUN if can or n == 3 else Color("#6b5133")))
	b.add_theme_stylebox_override("focus", u.box(Color(0, 0, 0, 0), 12, 4, u.WHITE))
	var t: TextureRect = u.pic("res://sup/i/%s.png" % id, TextureRect.STRETCH_KEEP_ASPECT_CENTERED)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.modulate = [Color.WHITE, Color(1.05, 1.15, 1.3), Color(1.5, 1.15, .5), Color(.7, 1.5, 1.8)][mini(3, n + 1)]
	b.add_child(t)
	u.place(t, [0, 0, 0, 1], [12, 14, 176, -60])
	for i in 3:
		var d := txt_("◆", u.fx_, 30, u.SUN if i < n else Color("#6b5a45"), 0)
		b.add_child(d)
		u.place(d, [0, 1, 0, 1], [48 + i * 34, -56, 82 + i * 34, -14])
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 6)
	b.add_child(v)
	u.place(v, [0, 0, 1, 1], [184, 10, -14, -10])
	var L := [["The smith", u.ft, 28, u.SUN], [wname(id) if n == 3 else "%s %s" % [A.up.names[n + 1], w.name.to_lower()], u.fb, 27, u.WHITE], ["As good as it gets. " + A.up.t[3] if n == 3 else A.up.t[n + 1], u.fx_, 20, u.WHITE]]
	if n < 3: L.append(["%d coins and %d marble chip%s" % [co, ch, "" if ch == 1 else "s"], u.fb, 23, u.SUN if can else Color("#e0a090")])
	if n < 3 and not can: L.append(["Chips come from stars, bosses, rival stories and every piece of marble.", u.fx_, 17, u.SKY])
	for q in L:
		var l := txt_(q[0], q[1], q[2], q[3])
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(l)
	b.pressed.connect(func():
		if not can: return G.snd.play("block")
		S.coin = int(S.coin) - co
		G.sv.chip = int(G.sv.chip) - ch
		G.sv.wx[id] = n + 1
		G.snd.play("clang", 1.0, .8)
		G.snd.play("unlock", .6)
		G.cc("hammer rings on metal")
		G.buzz(40)
		G.save()
		show_market(buy))
	f.add_child(b)
# every pair with a past. the ones you have seen can be played again
func show_rivals():
	load_run()
	var u = ui()
	var f := grid_page("Rival stories", "Thirty-one pairs with a past. Fight as one against the other to hear it. Each new story is worth 2 marble chips.")
	var bk: Button = f.get_parent().get_parent().get_child(0).get_child(0)
	bk.text = "Back"
	for c in bk.pressed.get_connections(): bk.pressed.disconnect(c.callable)
	bk.pressed.connect(func():
		camp.visible = false
		G.menu())
	for r in A.rivals:
		var k: int = G.rseen(r)
		var b := Button.new()
		b.custom_minimum_size = Vector2(372, 190)
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		for z in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(z, u.box(Color("#3b2a1c") if k > 1 else Color("#251b13"), 12, 3, u.SUN if k > 1 else Color("#6b5133")))
		b.add_theme_stylebox_override("focus", u.box(Color(0, 0, 0, 0), 12, 4, u.WHITE))
		var i := 0
		for id in [r.a, r.b]:
			var t: TextureRect = u.pic("res://faces/%s.jpg" % id, TextureRect.STRETCH_KEEP_ASPECT_COVERED)
			t.mouse_filter = Control.MOUSE_FILTER_IGNORE
			if not G.is_open(id): t.modulate = Color(.3, .27, .27)
			b.add_child(t)
			u.place(t, [0, 0, 0, 0], [10 + i * 78, 10, 84 + i * 78, 88])
			i += 1
		var v := VBoxContainer.new()
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_theme_constant_override("separation", 0)
		b.add_child(v)
		u.place(v, [0, 0, 1, 0], [174, 8, -8, 90])
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		var nm: String = G.who(G.ix[r.a]).name + "\nand " + G.who(G.ix[r.b]).name
		for q in [[r.t if k > 1 else "?", u.ft, 22, u.SUN], [nm, u.fb, 18, u.WHITE]]:
			var l := txt_(q[0], q[1], q[2], q[3])
			l.autowrap_mode = TextServer.AUTOWRAP_WORD
			l.mouse_filter = Control.MOUSE_FILTER_IGNORE
			v.add_child(l)
		var both: bool = G.is_open(r.a) and G.is_open(r.b)
		var s := txt_(r.f if k > 1 else ("Tap to fight" if both else "Unlock both fighters first"), u.fx_, 17, u.SKY)
		s.autowrap_mode = TextServer.AUTOWRAP_WORD
		s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		s.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(s)
		u.place(s, [0, 0, 1, 1], [12, 92, -12, -8])
		b.pressed.connect(func():
			if not both: return G.snd.play("block")
			G.snd.play("click")
			# from the start, even if you have seen it
			replay = true
			camp.visible = false
			G.mode = "single"
			G.ladder = []
			G.pick = [G.ix[r.a], G.ix[r.b]]
			G.phase = "select"
			G.begin_match())
		f.add_child(b)
var replay := false

# ---------- fact banner: shows while you keep playing ----------
var ban: PanelContainer
var bl: Label
var bt := 0
func banner(n: String, t: String): banner_("Memory page: " + n, t)
func banner_(n: String, t: String):
	var u = ui()
	if ban == null:
		ban = PanelContainer.new()
		ban.add_theme_stylebox_override("panel", u.box(Color(u.INK, .86), 12, 2, u.SUN, 18))
		ban.mouse_filter = Control.MOUSE_FILTER_IGNORE
		u.root.add_child(ban)
		u.place(ban, [1, 0, 1, 0], [-590, 26, -30, 26])
		bl = u.lab(Label.new(), u.fc, 24, u.WHITE, 0)
		bl.autowrap_mode = TextServer.AUTOWRAP_WORD
		bl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		ban.add_child(bl)
	bl.text = n + "\n" + t
	ban.offset_bottom = ban.offset_top
	ban.visible = true
	ban.move_to_front()
	bt = 660
func _process(_d):
	if bt > 0:
		bt -= 1
		if bt == 0 or not G.phase in ["walk", "camp", "intro", "fight", "load"]:
			bt = 0
			ban.visible = false

# ---------- call in someone you freed ----------
var ally_t := 0
var ally_i := 0
func helpers() -> Array: return S.get("free", []).filter(func(q): return q != S.hero and q != G.f[mini(1, G.f.size() - 1)].d.id)
func ally_max() -> int: return int(1300 * pow(.75, pk("ally")))
func ally():
	if G.mode != "adv" or not G.live() or ally_t > 0: return
	var h := helpers()
	if h.is_empty(): return G.say("", "Free someone first, then they can help", 80)
	var id: String = h[ally_i % h.size()]
	ally_i += 1
	ally_t = ally_max()
	var a := G.f[0]
	var o = tgt if G.phase == "walk" else G.f[1]
	if o == ghost: o = a
	var d: Dictionary = G.who(G.ix[id])
	G.say(d.name, d.su, 60)
	G.snd.play("superc")
	G.dark = 26
	G.freeze = 14
	G.buzz(50)
	var far: float = o.x if o != a else a.x + a.f * 220
	for e in G.supers(id, a.f, a.x, far):
		e.sup = true
		e.d *= .75
		e.delay = e.get("delay", 0) + 10
		G.shot(a, e)
	var sn: String = G.D.sup.get(id, "boom")
	G.snd.play(sn, 1.3)
	G.cc(G.D.capt.get(sn))

# ---------- pick one upgrade after each place ----------
const PERKS := {fist = ["Heavy hands", "Your hits do 15% more damage."], skin = ["Thick skin", "You take 13% less damage."], wind = ["Second wind", "Heal a little each time a minion crumbles."], spark = ["Quick charge", "Start with more energy and gain it faster."], luck = ["Lucky", "More coins, more healing, more golden minions."], ally = ["Good friends", "Your allies come back 25% sooner."], rage = ["Last stand", "Hit 35% harder when your health is low."]}
func show_perks(stars: int):
	var u = ui()
	tok += 1
	G.phase = "camp"
	G.items_off()
	u.show_phase()
	clear(camp)
	var bg := ColorRect.new()
	bg.color = Color(u.INK, .93)
	camp.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 14)
	camp.add_child(v)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 30)
	for q in [["\u2605".repeat(stars) + "\u2606".repeat(3 - stars), u.fx_, 60, u.SUN], [area.name + " cleared", u.ft, 40, u.SUN], [["Finish without falling, and with half your health, for three stars.", "One more star is waiting here. Finish with half your health and no falls.", "Perfect. No falls, and plenty of health left."][stars - 1], u.fc, 25, u.WHITE], ["Pick one upgrade", u.fb, 28, u.SKY]]:
		var l: Label = u.lab(Label.new(), q[1], q[2], q[3], 0)
		l.text = q[0]
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		v.add_child(l)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 16)
	v.add_child(h)
	var ks := PERKS.keys()
	ks.shuffle()
	for k in ks.slice(0, 3):
		var n := pk(k)
		var b: Button = u.btn(PERKS[k][0] + ("  %d" % (n + 1) if n else "") + "\n" + PERKS[k][1], func():
			if not S.has("perk"): S.perk = {}
			S.perk[k] = n + 1
			G.save()
			G.snd.play("unlock")
			show_camp())
		b.custom_minimum_size = Vector2(330, 150)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD
		b.add_theme_font_size_override("font_size", 25)
		h.add_child(b)
		if h.get_child_count() == 1: foc.call_deferred(b)
	camp.visible = true
