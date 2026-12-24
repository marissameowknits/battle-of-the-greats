extends Node
# records the pieces of the long film: stages, fights, adventure. args: which pieces
var g: Game
var fade: ColorRect
var nm: Label
var seg := ""
var n := 0
var dry := false
func snap(len_: int, cut := 3):
	# the film has its own captions, so nobody's words go on top of them
	for o in g.f: o.said = 0
	if dry:
		n += 1
		return
	# a piece that was cut short picks up where it stopped
	if FileAccess.file_exists("/home/claude/gd/tr/%s_%04d.jpg" % [seg, n]):
		n += 1
		return
	fade.color = Color(0, 0, 0, clampf(maxf(1 - float(n + 1) / cut, float(n - len_ + cut) / cut), 0, 1) if cut else 0.0)
	RenderingServer.render_loop_enabled = true
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	get_viewport().get_texture().get_image().save_jpg("/home/claude/gd/tr/%s_%04d.jpg" % [seg, n], .94)
	n += 1
func begin(s: String):
	seg = s
	n = 0
	clean()
func pair(a: String, b: String, st: String):
	RenderingServer.render_loop_enabled = true
	g.mode = "single"
	g.auto = ""
	g.pick = [g.ix[a], g.ix[b]]
	g.spot = st
	g.begin_match()
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	RenderingServer.render_loop_enabled = false
	for i in 330: g.tick()
	for o in g.f:
		o.said = 0
		o.hp = 100
		o.en = 60
	g.f[0].x = 600
	g.f[1].x = 700
	g.t0 = 0
	g.phase = "fight"
	g.time = 60 * 49
func clean():
	g.ui.pad.touch = true
	g.ui.pad.modulate.a = 0
	g.ui.msg.text = ""
	g.ui.sub.text = ""
	g.ui.tst.visible = false
	if g.adv.ban: g.adv.ban.visible = false
func fight(s: String, a: String, b: String, st: String, len_: int, sup := -1, sd := 1):
	await pair(a, b, st)
	seed(sd)
	g.lvl = 2
	begin(s)
	for i in 40:
		g.cpu(g.f[0], g.f[1])
		g.tick()
		g.render(1)
	for i in len_:
		if i == sup:
			g.f[0].en = 100
			g.set_(g.f[0], "idle")
			g.f[0].y = 0
			g.set_(g.f[1], "idle")
			g.do_super(g.f[0], g.f[1])
		for k in 2:
			if sup < 0 or i < sup: g.cpu(g.f[0], g.f[1])
			for o in g.f: o.hp = maxf(o.hp, 24)
			g.tick()
			g.render(1)
		if sup < 0: clean()
		await snap(len_)
func area(id: String, hero: String, eq := "", free := ["linc", "sunt", "tubm", "cleo"], coin := 0):
	RenderingServer.render_loop_enabled = true
	g.sv.adv = {}
	g.adv.load_run()
	g.adv.S.pro = 1
	for i in g.adv.A.eras.size(): if g.adv.A.eras[i].nodes.any(func(n): return n.id == id): g.adv.S.era = i
	g.adv.S.hero = hero
	g.adv.S.free = free
	g.adv.S.eq = eq
	g.adv.S.coin = coin
	g.adv.S.done = {a1 = 1}
	g.adv.go(g.adv.find(id))
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	RenderingServer.render_loop_enabled = false
	g.adv.tok += 1
	hush()
func ride():
	var a := g.f[0]
	for k in ["l", "r", "u", "d", "b"]: a.I[k] = 0
	for e in g.adv.items: if e.what == "gate" and e.age >= 0 and e.x - a.x > 95 and e.x - a.x < 150: a.I.u = 1
func race_drive(_i: int):
	var a := g.f[0]
	for k in ["l", "r", "u", "d", "b"]: a.I[k] = 0
	var r: Dictionary = g.adv.run
	if r.get("k", "") == "c":
		var me: Dictionary = r.cars[0]
		if r.t in [200, 360, 470]: a.buf.p = 5
		if r.t % 16 == 0:
			for o in r.obs:
				var d: float = o.P - me.P
				if o.n == 0 and o.lane == me.lane and d > 30 and d < 300:
					a.I["u" if me.lane < 1 or r.t % 32 == 0 and me.lane == 1 else "d"] = 1
					break
	g.tick()
	g.render(1)
func sail():
	var a := g.f[0]
	for k in ["l", "r", "u", "d", "b"]: a.I[k] = 0
	var r: Dictionary = g.adv.run
	if r.get("k", "") == "s":
		var t = null
		for q in r.ships: if not q.down and (t == null or absf(q.x - 52.4) < absf(t.x - 52.4)): t = q
		var run := 0
		for b in r.balls: if not b.me and absf(b.b.x * 12.4 - a.x) < 80: run = 1 if a.x >= b.b.x * 12.4 else -1
		if run: a.I["r" if run > 0 else "l"] = 1
		elif t:
			var x: float = t.x + t.v * t.d * 40
			var w: float = (52.4 + (x - 52.4) * 40 / (40 - t.z)) * 12.4
			if absf(w - a.x) > 14: a.I["r" if w > a.x else "l"] = 1
			elif r.cd == 0: a.buf.p = 4
	g.tick()
	g.render(1)
func hush():
	clean()
	if g.adv.ban: g.adv.ban.visible = false
	g.adv.bt = 0
func _ready():
	var only := OS.get_cmdline_user_args()[0]
	g = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	g.sv.cap = false
	dry = OS.get_cmdline_user_args().size() > 1
	if dry: g.snd.note = func(k, v, p): if seg: print("SFX ", seg, " ", n, " ", k, " ", snappedf(v, .01), " ", snappedf(p, .01))
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	var fl := CanvasLayer.new()
	fl.layer = 9
	add_child(fl)
	fade = ColorRect.new()
	fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fade.color = Color(0, 0, 0, 0)
	fl.add_child(fade)
	if "s" in only or "y" in only:
		g.ui.root.visible = false
		for b in g.F3: b.visible = false
		var CX := Arena.CX
		begin("s" if "s" in only else "y")
		for q in g.D.arenas:
			if ("y" in only) != (q[0] in ["moon", "berl"]): continue
			RenderingServer.render_loop_enabled = true
			g.arena.open(q[0])
			if q[0] == "museum": g.arena.scene.position = Vector3(-150, 0, -13)
			g.arena.env.tonemap_exposure = g.arena.ex * .74
			for i in 3: await RenderingServer.frame_post_draw
			for i in 40: g.arena.tick(1.0)
			var L := 16
			for i in L:
				var k := i / 15.0
				var sd := 1 if (n / L) % 2 else -1
				g.cam.set_perspective(36, 1, 1800)
				g.cam.look_at_from_position(Vector3(CX + sd * (9 - 11 * k), 11 + 3 * k, 52 - 7 * k), Vector3(CX - sd * 2, 12.5, -10))
				g.arena.tick(1.0)
				await snap(9999, 0)
		g.ui.root.visible = true
	if "1" in only: await fight("f1", "joan", "napo", "castle", 80, -1, 3)
	if "2" in only: await fight("f2", "frid", "cath", "patio", 80, -1, 5)
	if "3" in only: await fight("f3", "tomo", "sunt", "bloom", 70, -1, 8)
	if "4" in only: await fight("f4", "tubm", "gran", "night", 120, 22, 4)
	if "e" in only:
		# entrances, one after another
		var w := [["boud", "crom", "moor", 0], ["caes", "napo", "castle", 1], ["frid", "leon", "patio", 0], ["joan", "shak", "stage", 1]]
		for j in w.size():
			await pair(w[j][0], w[j][1], w[j][2])
			if j == 0: begin("e")
			g.begin_round()
			g.t0 = 210
			g.pt = 16 if w[j][3] == 0 else 122
			for i in 30:
				for q in 3 if i < 24 else 1:
					g.tick()
					g.render(1)
				g.ui.frame()
				await snap(9999, 0)
	if "x" in only:
		# a block at the last moment
		await pair("joan", "blac", "ship")
		begin("x")
		g.f[0].x = 590
		g.f[1].x = 690
		g.mode = "two"
		var hitat: int = 26 + int(g.f[1].kit.M.punch.s)
		var k := 0
		for i in 62:
			for q in 2:
				for o in g.inp: for z in ["l", "r", "u", "d", "b"]: o[z] = 0
				g.f[0].I = g.inp[0]
				g.f[1].I = g.inp[1]
				g.f[0].I.b = int(k >= hitat - 4 and k < hitat + 3)
				if k == 26: g.press(1, "p")
				if k in [hitat + 16, hitat + 34]: g.press(0, "p")
				if k == hitat + 50: g.press(0, "k")
				g.tick()
				g.render(1)
				k += 1
			await snap(62)
		g.mode = "single"
	if "q" in only:
		await pair("cleo", "stal", "nile")
		begin("q")
		g.f[0].x = 600
		g.f[1].x = 685
		g.f[1].hp = 3
		g.f[1].wins = 0
		g.f[0].wins = 0
		for i in 84:
			if i == 5: g.press(0, "k")
			for q in 1 if g.slo > 0 and g.freeze == 0 else 2:
				g.f[1].I = {l = 0, r = 0, u = 0, d = 0, b = 0}
				g.tick()
				g.render(1)
				if g.slo > 0 and g.freeze == 0: g.slo -= 1
			await snap(84)
	if "o" in only:
		var w := [["linc", "tomo", "temple"], ["cath", "napo", "hall"], ["sunt", "leon", "karst"]]
		for j in w.size():
			await pair(w[j][0], w[j][1], w[j][2])
			if j == 0: begin("o")
			g.ui.root.visible = false
			g.set_(g.f[0], "win")
			for i in 40 + 33:
				g.f[0].x = 640
				g.f[0].f = 1
				g.f[1].x = 2600
				for q in 2 if i >= 40 else 1:
					g.tick()
					g.phase = "practice"
					g.f[0].x = 640
					g.f[1].x = 2600
					g.render(1)
				if i < 40: continue
				var u := (i - 40) / 11
				if (i - 40) % 11 == 0:
					g.paint_fit(g.F3[0], w[j][0], u)
					g.ring(640, 1.4, Color(1, .85, .5))
				var fq := maxf(0, 1 - ((i - 40) % 11) / 4.0) if u else 0.0
				g.F3[0].look_param("flash", fq * .8)
				var hy: float = 8.6
				var e := (i - 40) / 32.0
				var c := Vector3(640 / 12.4, 0, 0)
				g.cam.set_perspective(30, 1, 1800)
				g.cam.look_at_from_position(c + Vector3(12 - 8 * e, 7, 36 - 2 * e), c + Vector3(0, 6.2, 0))
				await snap(9999, 0)
			g.paint_fit(g.F3[0], w[j][0], 0)
		g.ui.root.visible = true
	if "u" in only:
		# Supers, one after another
		var w := [["caes", "napo", "arena", 12, 2], ["tubm", "gran", "night", 26, 4], ["cath", "leon", "hall", 26, 3], ["cleo", "muss", "nile", 9, 5], ["wash", "eliz", "snow", 27, 2], ["spar", "nero", "arena", 6, 6], ["crom", "shak", "moor", 14, 3]]
		for j in w.size():
			await pair(w[j][0], w[j][1], w[j][2])
			if j == 0: begin("u")
			seed(w[j][4])
			g.f[0].x = 500
			g.f[1].x = 735
			g.set_(g.f[0], "idle")
			g.set_(g.f[1], "idle")
			g.do_super(g.f[0], g.f[1])
			var k := 0
			while k < 400 and (g.ents.is_empty() or g.ents[0].age < w[j][3]):
				k += 1
				for o in g.f: o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
				g.tick()
				g.render(1)
			for i in 30:
				for q in 2:
					for o in g.f:
						o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
						o.hp = maxf(o.hp, 30)
					g.tick()
					g.render(1)
				clean()
				await snap(9999, 0)
	if "v" in only:
		# Supers, one after another
		var w := [["kenn", "cast", "moon", 34, 2], ["gorb", "ceau", "berl", 24, 3], ["qeii", "that", "castle", 10, 4], ["lbjo", "nixo", "plain", 14, 5]]
		for j in w.size():
			await pair(w[j][0], w[j][1], w[j][2])
			if j == 0: begin("v")
			seed(w[j][4])
			g.f[0].x = 500
			g.f[1].x = 735
			g.set_(g.f[0], "idle")
			g.set_(g.f[1], "idle")
			g.do_super(g.f[0], g.f[1])
			var k := 0
			while k < 400 and (g.ents.is_empty() or g.ents[0].age < w[j][3]):
				k += 1
				for o in g.f: o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
				g.tick()
				g.render(1)
			for i in 30:
				for q in 2:
					for o in g.f:
						o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
						o.hp = maxf(o.hp, 30)
					g.tick()
					g.render(1)
				clean()
				await snap(9999, 0)
	if "z" in only:
		g.sv.adv = {}
		RenderingServer.render_loop_enabled = true
		g.adv.load_run()
		g.adv.prologue()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		RenderingServer.render_loop_enabled = false
		for i in 150:
			g.tick()
			g.render(1)
		begin("z")
		g.phase = "fight"
		g.time = 60 * 49
		g.f[1].x = g.f[0].x + 130
		for i in 80:
			g.time = 60 * 49
			if i == 3: g.set_(g.f[1], "idle")
			if i == 4: g.f[1].buf.k = 6
			if i == 22: g.adv.duel_over(true)
			for q in 2:
				g.tick()
				g.render(1)
			hush()
			await snap(80)
		g.adv.close()
	if "m" in only:
		begin("m")
		g.sv.adv = {}
		g.adv.load_run()
		g.adv.S.pro = 1
		g.adv.S.free = ["rame", "sunt", "cleo", "spar", "caes"]
		var w := [[0, "tubm", 18], [1, "sunt", 96], [4, "cleo", 340]]
		for j in w.size():
			var e: Dictionary = g.adv.A.eras[w[j][0]]
			g.adv.S.era = w[j][0]
			g.adv.S.hero = w[j][1]
			g.adv.S.done = {}
			for i in 32:
				if i % 5 == 0:
					var q: int = i / 5
					if q > 0 and q <= 5:
						g.adv.S.done[e.nodes[q - 1].id] = 1
						g.adv.S.at = e.nodes[q - 1].id
					g.adv.S.coin = w[j][2] + q * 14
					g.adv.tab = w[j][0]
					g.adv.show_map()
					if dry == false:
						RenderingServer.render_loop_enabled = true
						await get_tree().process_frame
				await snap(9999, 0)
	if "r" in only or "w" in only:
		for w in [["r", "a2", "tubm", 5, 40], ["w", "e10", "doug", 3, 22]]:
			if not w[0] in only: continue
			seed(w[3])
			await area(w[1], w[2], "", ["linc"], 60)
			g.adv.run.gap = 250.0
			begin(w[0])
			for i in w[4]:
				ride()
				g.tick()
				g.render(1)
			for i in 84:
				for q in 2:
					ride()
					g.tick()
					g.render(1)
				hush()
				await snap(84)
			g.adv.close()
	if "k" in only:
		# close looks at the clothes
		var w := [["boud", "joan", "moor"], ["cath", "napo", "hall"], ["frid", "leon", "patio"], ["shak", "beet", "stage"], ["nzin", "aman", "court"]]
		g.ui.root.visible = false
		for j in w.size():
			await pair(w[j][0], w[j][1], w[j][2])
			if j == 0: begin("k")
			g.f[0].x = 640
			g.f[1].x = 2600
			g.f[0].f = 1
			g.set_(g.f[0], "idle")
			for i in 60:
				g.tick()
				g.f[0].y = 0
				g.f[0].vy = 0
				g.f[0].x = 640
				g.f[1].x = 2600
				g.f[0].f = 1
				g.render(1)
			var hy: float = g.F3[0].at(Fighter3.HEAD).y
			var c := Vector3(640 / 12.4, 0, 0)
			var sd := 1.0 if j % 2 == 0 else -.35
			for i in 28:
				for q in 2:
					g.tick()
					g.phase = "practice"
					g.f[0].x = 640
					g.f[1].x = 2600
					g.f[0].f = 1
					# a light wind
					g.F3[0].hm.z += .13 + .1 * sin(g.t / 14.0)
					g.render(1)
				var k := i / 27.0
				var e := k * k * (3 - 2 * k) * .6 + k * .4
				g.cam.set_perspective(24, 1, 1800)
				g.cam.look_at_from_position(c + Vector3((22 - 7 * e) * sd + 6, hy - 3.4 + 3.8 * e, 33 - 6 * e), c + Vector3(.6, hy - 3.8 + 3.7 * e, 0))
				await snap(9999, 0)
		g.ui.root.visible = true
	if "a" in only:
		await area("b3", "joan", "tachi", ["linc", "sunt", "tubm", "cleo"], 46)
		begin("a1")
		g.adv.items = []
		g.adv.item("wbox", g.f[0].x + 330, -20, "box")
		g.adv.item("wkeg", g.f[0].x + 640, -20, "box")
		for i in 70:
			for k in 2:
				var p := g.f[0]
				p.I.r = 1
				for e in g.adv.items: if e.what == "box" and e.x > p.x and e.x - p.x < 88: p.buf.k = 5
				g.tick()
				g.render(1)
			clean()
			await snap(70)
	if "b" in only:
		seed(6)
		await area("b10", "spar", "axe", ["linc", "sunt", "tubm", "cleo"], 118)
		begin("a2")
		g.adv.items = []
		g.f[0].x = 560
		g.adv.gate = [g.B0, g.B1]
		g.adv.groups = []
		g.adv.spawn(["b", "g"], g.f[0])
		for i in 70:
			g.f[0].I = {l = 0, r = 0, u = 0, d = 0, b = 0}
			g.tick()
			g.render(1)
		for i in 100:
			if i == 48: g.adv.ally()
			for k in 2:
				if g.adv.tgt != g.adv.ghost: g.cpu(g.f[0], g.adv.tgt)
				g.f[0].hp = maxf(60, g.f[0].hp)
				g.tick()
				g.render(1)
			if i < 48: clean()
			await snap(100)
	if "p" in only:
		await area("b3", "joan")
		g.adv.show_perks(3)
		begin("a3")
		g.render(1)
		for i in 38: await snap(38)
	if "n" in only:
		await area("b10", "boud", "", ["linc"], 160)
		g.adv.items = []
		g.adv.enter(1)
		for i in 60: g.tick()
		g.f[0].hp = 80
		g.f[1].hp = 20
		g.set_(g.f[1], "idle")
		g.adv.duel_over(true)
		for i in 40:
			g.tick()
			g.render(1)
		begin("a4")
		for i in 80:
			if i == 34: g.adv.decide(false)
			for k in 2:
				g.tick()
				g.render(1)
			clean()
			await snap(80)
	if "c" in only:
		await area("g1", "tubm", "coil", ["linc"], 320)
		g.adv.items = []
		seed(2)
		g.adv.enter(1)
		for i in 150: g.tick()
		g.phase = "fight"
		for o in g.f: o.said = 0
		g.time = 60 * 49
		begin("a5")
		for i in 84:
			if i == 20: g.f[1].hp = 50
			for k in 2:
				g.cpu(g.f[0], g.f[1])
				g.f[0].hp = maxf(40, g.f[0].hp)
				g.tick()
				g.render(1)
			clean()
			await snap(84)
	if "C" in only:
		seed(5)
		await area("b4", "caes", "", ["linc"], 60)
		begin("c1")
		for i in 330: race_drive(i)
		for i in 104:
			for q in 2: race_drive(330 + i * 2 + q)
			hush()
			await snap(104)
		g.adv.close()
	if "S" in only:
		seed(4)
		await area("d12", "eliz", "", ["linc"], 60)
		begin("n1")
		for i in 60: sail()
		for i in 118:
			for q in 2: sail()
			hush()
			await snap(118)
		g.adv.close()
	if "H" in only:
		seed(9)
		await area("g0", "tubm", "", ["linc"], 60)
		begin("h1")
		var a := g.f[0]
		var r: Dictionary = g.adv.run
		a.x = r.peds[1] - 150
		var PX: float = r.peds[1]
		for q in r.men.slice(1): g.adv.items.erase(q.e)
		r.men = r.men.slice(0, 1)
		for e in g.adv.items: if e.what == "key":
			e.at3.x = (PX + 215) / 12.4
			e.x = PX + 215
		var m: Dictionary = r.men[0]
		m.x = PX + 430
		m.v = 3.5
		m.d = -1
		m.x0 = PX - 1400
		m.x1 = r.peds[1] + 560
		for i in 116:
			for q in 2:
				for z in ["l", "r", "u", "d", "b"]: a.I[z] = 0
				m.stop = 0
				if m.x > PX - 90:
					if a.x < r.peds[1] - 6 and r.st == 0: a.I.r = 1
					else: a.I.b = 1
				else: a.I.r = 1
				g.tick()
				g.render(1)
			hush()
			await snap(116)
		g.adv.close()
	if "G" in only:
		var w := [["b10", "spar", 3], ["d11", "eliz", 7], ["c9", "tomo", 2]]
		for j in w.size():
			seed(w[j][2])
			await area(w[j][0], w[j][1], "", ["linc"], 60)
			g.adv.told[w[j][0]] = 1
			g.adv.items = []
			g.adv.groups = []
			g.f[0].x = 900
			g.adv.enter(1)
			for i in 420:
				if g.phase == "fight": break
				if g.tale: g.tale_end()
				g.tick()
				g.render(1)
			if j == 0: begin("g1")
			g.f[1].hp = 60
			g.time = 60 * 49
			g.adv.stops.hz = 2
			var X: float = (g.f[0].x + g.f[1].x) / 2
			for i in 44:
				if i == 1: g.adv.stops.marks.append({x = g.f[1].x + 40, t = 14})
				if i == 3: g.adv.stops.marks.append({x = X - 190, t = 4})
				if i == 9: g.adv.stops.marks.append({x = X + 250, t = 4})
				for q in 2:
					g.cpu(g.f[0], g.f[1])
					for o in g.f: o.hp = clampf(o.hp, 40, 66)
					g.tick()
					g.render(1)
				hush()
				await snap(9999, 0)
			g.adv.close()
	if "J" in only:
		g.sv.rv = {}
		await area("b3", "caes", "", ["linc"], 60)
		g.adv.items = []
		g.adv.groups = []
		g.f[0].x = 700
		g.adv.enter(1)
		for i in 600:
			if g.tale: break
			g.tick()
			g.render(1)
		begin("j1")
		for i in 126:
			if i in [40, 84]: g.tale_next(true)
			for q in 2:
				g.tick()
				g.render(1)
			if g.ui.talev: g.ui.talev.visible = false
			clean()
			await snap(126)
		g.adv.close()
	if "W" in only:
		await area("b10", "spar", "glad", ["linc"], 900)
		g.adv.S.wep = ["glad", "axe"]
		g.adv.S.eq = "glad"
		g.sv.chip = 20
		g.sv.wx = {}
		g.adv.node = g.adv.find("b7")
		g.phase = "camp"
		begin("k1")
		for i in 64:
			if i % 16 == 0:
				g.sv.wx = {glad = i / 16}
				g.adv.S.coin = 900 - [0, 102, 284, 616][i / 16]
				g.sv.chip = 20 - [0, 2, 7, 16][i / 16]
				if i and dry: g.snd.play("clang", 1.0, .8)
				g.adv.show_market(true)
				if not dry:
					RenderingServer.render_loop_enabled = true
					await get_tree().process_frame
					await get_tree().process_frame
			await snap(64)
		await area("b10", "spar", "glad", ["linc"], 60)
		g.sv.wx = {glad = 3}
		g.adv.told["b10"] = 1
		g.adv.enter(1)
		for i in 420:
			if g.phase == "fight": break
			if g.tale: g.tale_end()
			g.tick()
			g.render(1)
		begin("k2")
		g.f[1].hp = 100
		g.f[1].x = g.f[0].x + 105
		for i in 46:
			for q in 2:
				for o in g.f: o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
				if i * 2 + q in [6, 40, 66]: g.press(0, "p" if i > 5 else "k")
				g.tick()
				g.render(1)
			hush()
			await snap(46)
		g.adv.close()
	if "N" in only:
		await pair("ruth", "nixo", "hall")
		begin("v2")
		seed(3)
		g.f[0].x = 500
		g.f[1].x = 735
		g.set_(g.f[0], "idle")
		g.set_(g.f[1], "idle")
		g.do_super(g.f[0], g.f[1])
		var k := 0
		while k < 400 and (g.ents.is_empty() or g.ents[0].age < 4):
			k += 1
			for o in g.f: o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
			g.tick()
			g.render(1)
		n = 0
		for i in 44:
			for q in 2:
				for o in g.f:
					o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
					o.hp = maxf(o.hp, 30)
				g.tick()
				g.render(1)
			clean()
			await snap(9999, 0)
	print("done")
	get_tree().quit()
