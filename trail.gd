extends Node
# records the pieces of the long film: stages, fights, adventure. args: which pieces
var g: Game
var fade: ColorRect
var nm: Label
var seg := ""
var n := 0
var dry := false
func snap(len_: int, cut := 3):
	if dry:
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
func area(c, a, hero, free := ["linc", "sunt", "tubm", "cleo"]):
	RenderingServer.render_loop_enabled = true
	g.adv.load_run()
	g.adv.S.ch = c
	g.adv.S.ar = a
	g.adv.S.hero = hero
	g.adv.S.free = free
	g.adv.S.pages = {}
	g.adv.open_area()
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	RenderingServer.render_loop_enabled = false
	g.adv.tok += 1
	clean()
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
	if "s" in only:
		g.ui.root.visible = false
		for b in g.F3: b.visible = false
		var CX := Arena.CX
		begin("s")
		for q in g.D.arenas:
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
	if "1" in only: await fight("f1", "joan", "napo", "castle", 100, -1, 3)
	if "2" in only: await fight("f2", "frid", "cath", "patio", 95, -1, 5)
	if "3" in only: await fight("f3", "tomo", "sunt", "bloom", 95, -1, 8)
	if "4" in only: await fight("f4", "tubm", "gran", "night", 120, 22, 4)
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
		await area(1, 0, "caes")
		begin("a1")
		g.adv.items = []
		g.adv.item("wbox", g.f[0].x + 330, -20, "box")
		g.adv.item("wkeg", g.f[0].x + 640, -20, "box")
		for i in 75:
			for k in 2:
				var p := g.f[0]
				p.I.r = 1
				for e in g.adv.items: if e.what == "box" and e.x > p.x and e.x - p.x < 88: p.buf.k = 5
				g.tick()
				g.render(1)
			clean()
			await snap(75)
	if "b" in only:
		seed(6)
		await area(2, 2, "spar")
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
		for i in 120:
			if i == 66: g.adv.ally()
			for k in 2:
				if g.adv.tgt != g.adv.ghost: g.cpu(g.f[0], g.adv.tgt)
				g.f[0].hp = maxf(60, g.f[0].hp)
				g.tick()
				g.render(1)
			if i < 66: clean()
			await snap(120)
	if "p" in only:
		await area(1, 1, "joan")
		g.adv.show_perks(3)
		begin("a3")
		g.render(1)
		for i in 38: await snap(38)
	if "n" in only:
		await area(2, 2, "boud")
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
		for i in 85:
			if i == 34: g.adv.decide(false)
			for k in 2:
				g.tick()
				g.render(1)
			clean()
			await snap(85)
	if "c" in only:
		await area(5, 2, "joan")
		g.adv.items = []
		seed(2)
		g.adv.enter(1)
		for i in 150: g.tick()
		g.phase = "fight"
		for o in g.f: o.said = 0
		g.time = 60 * 49
		begin("a5")
		for i in 90:
			if i == 20: g.f[1].hp = 50
			for k in 2:
				g.cpu(g.f[0], g.f[1])
				g.f[0].hp = maxf(40, g.f[0].hp)
				g.tick()
				g.render(1)
			clean()
			await snap(90)
	print("done")
	get_tree().quit()
