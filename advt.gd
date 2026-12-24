extends Node
# test: a robot plays the whole adventure
func press(g, want := -1):
	var b := []
	for q in g.adv.opts.get_children(): if not q.is_queued_for_deletion(): b.append(q)
	if b.size(): b[want if want >= 0 and want < b.size() else randi() % b.size()].pressed.emit()
func deep(c: Node) -> Array:
	var o := []
	for q in c.get_children():
		if q is Button: o.append(q)
		o.append_array(deep(q))
	return o
func _ready():
	var a := OS.get_cmdline_user_args()
	seed(int(a[0]))
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.sv = {w = 0, un = {}, th = 0, st = 0, wl = {}, tr = {}, day = "", ds = 0, own = {}, snd = "off", cap = true, vib = true, gfx = "auto", all = false, intro = true, by = {}, ends = {}, adv = {}, cine = true, fit = {}, fw = {}, wp = ["khop", "spear"], we = ["", ""], wx = {}, chip = 0, rv = {}}
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	g.set_process(false)
	Engine.time_scale = 30
	g.mode = "adv"
	g.lvl = 1
	g.adv.show_camp()
	if a.size() > 1:
		g.adv.S.pro = 1
		g.adv.S.era = int(a[1])
		g.adv.S.free = ["rame", "cleo"]
		g.adv.S.coin = 200 * int(a[1])
		g.adv.show_camp()
	var ticks := 0
	var last := ""
	var at := 0
	var deaths := 0
	var area := ""
	var t0 := 0
	var fr := 0
	while true:
		fr += 1
		if fr % 300 == 0: print("f ", fr, " ", g.phase, " loading ", g.loading, " ticks ", ticks, " ei ", g.adv.ei, " x ", g.f[0].x if g.f.size() else 0, " ", g.f[0].st, " cards ", g.adv.card.visible, g.adv.talkp.visible)
		await get_tree().process_frame
		if g.loading or g.phase == "load": continue
		if g.phase == "camp":
			var A = g.adv
			if A.S.pro == 0 and A.S.done.is_empty():
				deep(A.camp)[-1].pressed.emit()
			elif is_instance_valid(A.mv) and A.mv.is_inside_tree():
				var e: Dictionary = A.era()
				if a.size() > 1 and int(A.S.era) > int(a[1]): break
				if randf() < .2 and A.S.free.size(): A.S.hero = ([A.A.start] + A.S.free).pick_random()
				if A.S.wep.size(): A.S.eq = ([""] + A.S.wep).pick_random() if randf() < .3 else A.S.wep[-1]
				var c: Array = e.nodes.filter(func(n): return A.open_n(n, e) and not A.S.done.has(n.id))
				var nb: Array = c.filter(func(n): return not n.get("boss"))
				var n: Dictionary = nb.pick_random() if nb and randf() < .97 else c.pick_random()
				if n == null: print("NOTHING LEFT")
				A.pick_n(n)
				print("GO ", n.id, " ", n.t, " as ", A.S.hero, " with ", A.S.eq, " coins ", A.S.coin, " mp ", A.S.mp, " lost ", deaths, " at ", ticks / 60)
				deep(A.info)[-1].pressed.emit()
			else:
				var bs := deep(A.camp)
				if bs[0].text == "Back to the map":
					var sm: Array = deep(A.camp).filter(func(b): return b.custom_minimum_size.x == 484)
					if sm and randf() < .6:
						sm[0].pressed.emit()
						print("SMITH ", g.sv.wx, " chips ", g.sv.chip)
						continue
					for w in A.A.weapons: if w.era <= A.S.era and not A.S.wep.has(w.id) and w.cost <= A.S.coin:
						A.S.coin -= w.cost
						A.S.wep.append(w.id)
						A.S.eq = w.id
					bs[0].pressed.emit()
				else: bs[randi() % bs.size()].pressed.emit()
			continue
		if g.phase == "select": break
		for k in 12:
			if g.phase in ["load", "camp", "select"]: break
			if g.tale:
				if randf() < .5: g.tale_next()
				g.tick()
				continue
			if g.adv.card.visible:
				var bs := deep(g.adv.card)
				if bs[0].text == "Try again": deaths += 1
				if bs[0].text == "The end":
					print("ENDING ", g.adv.S.seen, " tyrants ", g.adv.S.tyr, " free ", g.adv.S.free.size(), " pages ", g.adv.S.pages.size(), " stars ", g.adv.S.stars, " perks ", g.adv.S.perk)
				bs[0].pressed.emit()
				break
			if g.adv.talkp.visible:
				press(g, 0 if randf() < .8 else -1)
			if g.phase == "walk":
				var p := g.f[0]
				if g.adv.stops.on():
					var R: Dictionary = g.adv.run
					for q in ["l", "r", "u", "d", "b"]: p.I[q] = 0
					match R.k:
						"c":
							var me: Dictionary = R.cars[0]
							if p.en > 30 and randf() < .02: p.buf.p = 5
							for o in R.obs:
								var d: float = o.P - me.P
								if o.n == 0 and o.lane == me.lane and d > 40 and d < 260 and g.t % 20 == 0:
									if randf() < .8: p.I["u" if randf() < .5 else "d"] = 1
						"s":
							var b: Dictionary = {}
							for q in R.ships: if not q.down and absf(q.x - 52.4) < 90: b = q
							var run := false
							for q in R.balls: if not q.me and absf(q.b.x * 12.4 - p.x) < 75: run = true
							if run: p.I["r" if p.x < 640 else "l"] = 1
							elif b:
								var x: float = b.x + b.v * b.d * 40
								var w: float = (52.4 + (x - 52.4) * 40.0 / (40.0 - b.z)) * 12.4
								if absf(w - p.x) > 14: p.I["r" if w > p.x else "l"] = 1
								elif randf() < .2: p.buf.p = 4
						"h":
							var near := false
							for m in R.men: if absf(m.x - p.x) < 400 and signf(p.x - m.x) == m.d or absf(m.x - p.x) < 200: near = true
							var pd := 1e9
							for q in R.peds: if absf(q - p.x) < absf(pd - p.x): pd = q
							if near and absf(pd - p.x) < 80: p.I.b = 1
							elif near: p.I["r" if pd > p.x else "l"] = 1
							else: p.I.r = 1
					g.tick()
					ticks += 1
					continue
				if g.adv.run.get("k", "") in ["r", "e"]:
					p.I.u = 0
					for e in g.adv.items: if e.what == "gate" and e.age >= 0 and e.x - p.x > 60 and e.x - p.x < 190 and randf() < .12: p.I.u = 1
					g.tick()
					ticks += 1
					continue
				if randf() < .01 and g.f.size() > 2: g.adv.ally()
				if g.adv.gate and g.adv.tgt and g.adv.tgt != g.adv.ghost: g.cpu(p, g.adv.tgt)
				else:
					for q in ["l", "u", "d", "b"]: p.I[q] = 0
					p.I.r = 1
					if g.adv.run.get("k", "") == "v":
						var n: Dictionary = {}
						for e in g.adv.items: if e.what == "box" and (n.is_empty() or absf(e.x - p.x) < absf(n.x - p.x)): n = e
						if n:
							p.I.r = int(n.x > p.x + 60)
							p.I.l = int(n.x < p.x - 60)
							if absf(n.x - p.x) < 90: p.buf.k = 5
					for e in g.adv.items: if e.what == "box" and e.x > p.x and e.x - p.x < 90: p.buf.k = 5
			elif g.phase == "fight": g.cpu(g.f[0], g.f[1])
			g.tick()
			ticks += 1
			if g.adv.area.get("name", "") != area:
				if area: print(area, " ", (ticks - t0) / 60, "s hero ", g.f[0].d.id, " deaths ", deaths)
				area = g.adv.area.name
				t0 = ticks
			var now := "%s %d %s" % [g.phase, g.adv.ei, area]
			if now != last:
				last = now
				at = ticks
			elif ticks - at > 7000:
				print("STUCK ", now, " x ", g.f[0].x, " st ", g.f[0].st, " hp ", g.f[0].hp, " gate ", g.adv.gate, " mobs ", g.f[2].st if g.f.size() > 2 else "", " ", g.f[3].st if g.f.size() > 3 else "")
				get_tree().quit()
				return
		if g.f.size() and g.F3[0] and not g.phase in ["load", "camp", "select"]: g.render(1)
	print("RIVALS ", g.rfound(), " ", g.sv.rv, " chips ", g.sv.chip, " wx ", g.sv.wx)
	print("DONE ", ticks / 60, "s deaths ", deaths, " open ", g.sv.un.size(), " statues ", g.sv.own.size())
	get_tree().quit()
