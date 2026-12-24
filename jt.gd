extends Node
# test: pictures of the new adventure. args: out list
var g: Game
var sh := []
func shot(nm: String):
	RenderingServer.render_loop_enabled = true
	g.render(1)
	for q in 3: await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var im := get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	sh.append(im)
	print("SHOT ", nm)
	var W := 800
	var H := int(800.0 * im.get_height() / im.get_width())
	var o := Image.create(W * 2, H * ceili(sh.size() / 2.0), false, Image.FORMAT_RGB8)
	for i in sh.size():
		var q: Image = sh[i].duplicate()
		q.resize(W, H, Image.INTERPOLATE_LANCZOS)
		o.blit_rect(q, Rect2i(0, 0, W, H), Vector2i(i % 2 * W, i / 2 * H))
	o.save_jpg(OS.get_cmdline_user_args()[0], .88)
func run(n: int, f := Callable()):
	for i in n:
		if f: f.call()
		g.tick()
		g.render(1)
func ready_():
	RenderingServer.render_loop_enabled = true
	while g.phase == "load" or g.loading: await get_tree().process_frame
	RenderingServer.render_loop_enabled = false
func _ready():
	var want := OS.get_cmdline_user_args()[1].split(",")
	g = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	seed(7)
	var A = g.adv
	g.mode = "adv"
	g.ui.pad.touch = true
	g.sv.adv = {}
	for w in want:
		match w:
			"start":
				A.show_camp()
				await shot(w)
			"pro":
				A.load_run()
				A.prologue()
				await ready_()
				run(200)
				await shot(w)
				var k := 0
				while g.phase in ["intro", "fight", "walk"] and k < 3000:
					k += 1
					g.f[0].hp = minf(g.f[0].hp, 40.0 if k > 260 else 100.0)
					run(1)
				run(70)
				await shot(w + "2")
			"map0", "map1", "map2", "map3", "map4", "map5", "map6":
				A.load_run()
				g.sv.adv.pro = 1
				var e := int(w.right(1))
				g.sv.adv.era = e
				g.sv.adv.coin = 275
				for n in A.A.eras[e].nodes.slice(0, 3): g.sv.adv.done[n.id] = 1 if n.id != "a3" else 2
				g.sv.adv.at = A.A.eras[e].nodes[1].id
				g.sv.adv.free = ["rame", "sunt", "cleo"]
				A.show_camp()
				await shot(w)
			"people":
				A.load_run()
				g.sv.adv.mp = {spar = 2}
				A.show_people()
				await shot(w)
			"market":
				A.load_run()
				g.sv.adv.era = 6
				g.sv.adv.pro = 1
				g.sv.adv.coin = 300
				A.node = A.find("b7")
				g.sv.adv.wep = ["khop", "axe"]
				g.sv.adv.eq = "axe"
				A.show_market(true)
				await shot(w)
			_:
				# a stop: id or id@ticks
				A.load_run()
				g.sv.adv.pro = 1
				var p := w.split("@")
				if p.size() > 2: g.sv.adv.eq = p[2]
				if p.size() > 3: g.sv.adv.hero = p[3]
				A.go(A.find(p[0]))
				await ready_()
				var n := int(p[1]) if p.size() > 1 else 120
				run(n, func():
					var a := g.f[0]
					if A.run.get("k", "") in ["r", "e"]:
						a.I.u = 0
						for e in A.items: if e.what == "gate" and e.age >= 0 and e.x - a.x > 60 and e.x - a.x < 105: a.I.u = 1
					else:
						a.I.r = 1
						for m in g.f.slice(1): if m.st != "gone" and absf(m.x - a.x) < 110 and g.t % 20 == 0: a.buf.p = 6
						if A.items.any(func(e): return e.what == "box" and absf(e.x - a.x) < 90) and g.t % 20 == 10: a.buf.p = 6)
				print("HELD ", g.F3[0].held_id, " ", g.F3[0].held, " ", g.F3[0].held.global_transform if g.F3[0].held else "")
				await shot(w)
	get_tree().quit()
