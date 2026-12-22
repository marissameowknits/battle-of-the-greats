extends Node
# test: film strips of a real exchange, every third tick
func _ready():
	var a := OS.get_cmdline_user_args()
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.root.visible = false
	var row := 0
	var sh := Image.create(10 * 190, 200 * (a.size() - 2), false, Image.FORMAT_RGB8)
	g.mode = "practice"
	g.pick = [g.ix[a[0]], g.ix[a[1]]]
	g.spot = "arena"
	g.begin_match()
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	for i in 100: g.tick()
	for z in a.slice(2):
		var q := z.split(":")
		for i in 130:
			g.f[0].buf = {}
			g.f[0].I = {l = 0, r = 0, u = 0, d = 0, b = 0}
			g.tick()
		var B: Fighter3 = g.F3[1]
		print('st ', g.f[1].st, ' mw ', g.f[1].mw, ' mc ', g.f[1].mc, ' pk ', g.f[1].pk, ' xf ', B.xf, ' rot ', g.f[1].rot, ' pose ', g.f[1].pose.slice(0, 6).map(func(v): return int(v)), ' ft ', B.ft, ' fk ', B.fk, ' wy ', B.W[13].y, ' ', B.W[16].y, ' dip ', g.f[1].dip)
		g.f[0].x = 610
		g.f[1].x = 700 if q[0] != "w" else 1000
		g.f[1].hp = 90
		g.f[0].en = 100
		g.set_(g.f[0], "idle")
		g.set_(g.f[1], "idle")
		g.render(1)
		if q[0] == "w": g.f[0].I[q[1]] = 1
		elif q[0] == "g": g.f[0].go = 7.4
		elif q[0] == "a": g.f[0].I.u = 1
		elif q[1] == "d":
			g.f[0].I.d = 1
			g.f[0].buf[q[0]] = 5
		else: g.f[0].buf[q[0]] = 5
		if q[0] == "g": g.f[0].I.r = 1
		var step := int(q[2])
		RenderingServer.render_loop_enabled = true
		for k in 10:
			for i in step:
				if q[0] == "a" and g.f[0].t == 9: g.f[0].buf.k = 5
				g.tick()
				g.shake = 0
				g.render(1)
			var mx: float = (g.f[0].x + g.f[1].x) / 2 / 12.4 if not q[0] in ["w", "g"] else g.f[0].x / 12.4
			g.cam.set_perspective(24, 2, 1800)
			g.cam.position = Vector3(mx, 9, 58)
			for i in 2: await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var w := im.get_height() * 190 / 200
			im = im.get_region(Rect2i((im.get_width() - w) / 2, 0, w, im.get_height()))
			im.resize(190, 200, Image.INTERPOLATE_LANCZOS)
			sh.blit_rect(im, Rect2i(0, 0, 190, 200), Vector2i(k * 190, row * 200))
		RenderingServer.render_loop_enabled = false
		row += 1
	sh.save_jpg("/tmp/sq.jpg", .92)
	get_tree().quit()
