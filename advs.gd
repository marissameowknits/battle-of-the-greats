extends Node
# test: pictures of the adventure
var g: Game
func snap(n):
	RenderingServer.render_loop_enabled = true
	g.render(1)
	for i in 2: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/tmp/ad_%s.png" % n)
	print("snap ", n)
	RenderingServer.render_loop_enabled = false
func run(n, bot := false):
	for i in n:
		if bot and g.phase == "walk":
			if g.adv.gate and g.adv.tgt != g.adv.ghost: g.cpu(g.f[0], g.adv.tgt)
			else:
				for q in ["l", "u", "d", "b"]: g.f[0].I[q] = 0
				g.f[0].I.r = 1
		if bot and g.phase == "fight": g.cpu(g.f[0], g.f[1])
		g.tick()
		g.render(1)
func area(c, a, hero := ""):
	g.adv.load_run()
	g.adv.S.ch = c
	g.adv.S.ar = a
	if hero: g.adv.S.hero = hero
	RenderingServer.render_loop_enabled = true
	g.adv.open_area()
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	RenderingServer.render_loop_enabled = false
func _ready():
	var only := OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() else "abcd"
	g = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	g.sv.own = {}
	g.sv.adv = {}
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.pad.touch = true
	seed(3)
	if "w" in only:
		await area(1, 0, "caes")
		run(50)
		for k in 6:
			run(7, true)
			await snap("w%d" % k)
	if "h" in only:
		await area(0, 0)
		run(40)
		await snap("h0")
		for i in 400: run(1, true)
		await snap("h1")
	for q in [["n", 1, 1, "caes"], ["s", 3, 2, "newt"], ["m", 5, 2, "newt"], ["t", 4, 1, "boud"]]:
		if not q[0] in only: continue
		await area(q[1], q[2], q[3])
		g.adv.S.free = ["linc", "sunt"]
		var seen := 0
		for i in 9000:
			run(1, true)
			g.f[0].hp = 90
			var l: Array = g.f.slice(2, 4).filter(func(m): return m.st != "gone" and m.y == 0) if g.phase == "walk" else []
			if seen == 0 and l.size() > 1 and i % 40 == 0:
				seen = 1
				await snap(q[0] + "0")
			if seen == 1 and l.any(func(m): return m.kind in ["b", "t", "g"]) and i % 60 == 0:
				seen = 2
				await snap(q[0] + "1")
				g.adv.ally()
				run(36)
				await snap(q[0] + "2")
			if g.phase == "fight" and g.t0 <= 0:
				run(90, true)
				await snap(q[0] + "3")
				break
			if g.phase == "intro" and g.t0 == 60: await snap(q[0] + "4")
	for q in [["N", 2, 2, "newt"], ["S", 5, 0, "boud"], ["H", 0, 2, "caes"], ["M", 5, 2, "newt"], ["L", 5, 1, "nzin"]]:
		if not q[0] in only: continue
		await area(q[1], q[2], q[3])
		g.adv.S.free = ["linc", "sunt"]
		run(10)
		g.adv.items.append_array([])
		await snap(q[0] + "0")
		g.adv.ei = g.adv.evs.size() - 2
		g.f[0].x = g.adv.evs[g.adv.ei].x - 160
		for i in 700:
			run(1, true)
			g.f[0].hp = 90
			if g.phase == "intro" and g.t0 == 60: await snap(q[0] + "1")
			if g.phase == "fight" and i > 200 and g.f[0].st == "atk" and g.f[0].hit:
				await snap(q[0] + "2")
				break
		g.f[0].x = g.B0 + 40
		g.f[1].x = g.B0 + 170
		g.set_(g.f[1], "idle")
		run(60, true)
		await snap(q[0] + "3")
	if "K" in only:
		for q in [[2, 2, "caes", ["b", "x"]], [4, 1, "joan", ["r", "r"]], [3, 1, "tomo", ["t", "g"]], [1, 2, "wash", ["b", "t"]]]:
			await area(q[0], q[1], q[2])
			g.adv.S.free = ["linc"]
			run(130, true)
			g.adv.gate = [g.B0, g.B1]
			g.adv.groups = []
			g.adv.spawn(q[3], g.f[0])
			run(86)
			await snap("K%d" % q[0])
		for k in 4:
			run(6, true)
	if "W" in only:
		for q in [[0, 1, "tubm"], [5, 0, "cleo"]]:
			await area(q[0], q[1], q[2])
			run(90)
			for k in 3:
				run(6, true)
				await snap("W%d%d" % [q[0], k])
	if "p" in only:
		await area(1, 0)
		g.adv.show_perks(2)
		run(10)
		await snap("perk")
	if "a" in only:
		g.mode = "adv"
		g.ui.redraw()
		run(20)
		await snap("menu")
		g.adv.show_camp()
		await snap("camp")
		await area(0, 0)
		run(60)
		g.adv.talk(g.adv.area.intro, g.adv.walk_on)
		run(40)
		await snap("cura")
		g.adv.next()
		run(46)
		await snap("me")
		g.adv.li = 99
		g.adv.next()
		g.adv.vanish()
	if "b" in only:
		await area(1, 0)
		g.adv.tok += 1
		var k := 0
		var last := ""
		for i in 9000:
			run(1, true)
			var live: int = g.f.slice(2, 4).filter(func(m): return m.st != "gone" and m.y == 0).size() if g.f.size() > 3 else 0
			if last == "" and live == 2 and g.f[0].st == "atk" and g.f[0].hit:
				last = "mob"
				await snap("mob")
			if last == "mob" and g.fx.size() > 36 and g.f.slice(2, 4).any(func(m): return m.st == "gone"):
				last = "crumble"
				run(5, true)
				await snap("crumble")
			if g.adv.card.visible:
				await snap("page")
				g.adv.card.visible = false
				g.adv.walk_on()
			if g.phase == "scene" and g.adv.talkp.visible: break
		run(40)
		await snap("meet")
		g.adv.li = 99
		g.adv.next()
		g.adv.quiz()
		run(30)
		await snap("quiz")
		g.adv.duel()
		for i in 700: run(1, true)
		await snap("duel")
	if "c" in only:
		await area(2, 2, "boud")
		g.adv.tok += 1
		g.adv.ei = g.adv.evs.size() - 1
		g.f[0].x = g.f[1].x - 180
		g.adv.face_off()
		g.adv.duel()
		run(130, true)
		g.f[0].hp = 30
		g.adv.duel_over(true)
		run(50)
		await snap("win")
		g.adv.li = 99
		g.adv.next()
		run(50)
		await snap("choice")
		g.adv.decide(false)
		g.adv.li = 99
		g.adv.next()
		run(46)
		await snap("stone")
	if "d" in only:
		await area(5, 2)
		g.adv.tok += 1
		run(60)
		await snap("museum")
		g.f[0].x = g.f[1].x - 180
		g.adv.face_off()
		g.adv.talk(g.adv.area.meet, g.adv.duel)
		run(50)
		await snap("curt")
		g.adv.duel()
		run(200, true)
		g.f[1].hp = 40
		g.set_(g.f[1], "idle")
		run(40, true)
		await snap("curd")
		g.f[1].en = 100
		g.set_(g.f[1], "idle")
		g.do_super(g.f[1], g.f[0])
		run(90)
		await snap("cursuper")
		g.adv.finale(true)
		await snap("end")
	get_tree().quit()
