extends Node
# test: hair in motion. args: out ids...
func _ready():
	var a := OS.get_cmdline_user_args()
	var ids := a[1].split(",")
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.root.visible = false
	var w := 300
	var h := 330
	var sh := Image.create(6 * w, ids.size() * h, false, Image.FORMAT_RGB8)
	for k in ids.size():
		g.mode = "practice"
		g.pick = [g.ix[ids[k]], g.ix["napo" if ids[k] != "napo" else "caes"]]
		g.spot = "court"
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		RenderingServer.render_loop_enabled = false
		for i in 330: g.tick()
		g.phase = "fight"
		var b: Fighter3 = g.F3[0]
		var o = g.f[0]
		var t0 := Time.get_ticks_usec()
		var n := 0
		for i in 240:
			g.f[1].x = 1900
			g.f[1].hp = 100
			o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
			if i == 0: o.x = 400
			if i >= 30 and i < 80: o.I.r = 1
			if i == 110: o.I.u = 1
			if i == 165:
				o.st = "fly"
				o.t = 0
				o.vy = -10
				o.vx = -5
				o.y = -8
			g.tick()
			g.render(1)
			if i in [28, 78, 92, 128, 186, 235]:
				RenderingServer.render_loop_enabled = true
				g.cam.set_perspective(17, 2, 1800)
				var c := b.at(Fighter3.CHEST) + Vector3(0, .6, 0)
				g.cam.position = c + Vector3(14 if n % 2 else -6, 2, 38)
				g.cam.look_at(c)
				for q in 2: await RenderingServer.frame_post_draw
				RenderingServer.render_loop_enabled = false
				var im := get_viewport().get_texture().get_image()
				im.convert(Image.FORMAT_RGB8)
				var q := im.get_height() * w / h
				im = im.get_region(Rect2i((im.get_width() - q) / 2, 0, q, im.get_height()))
				im.resize(w, h, Image.INTERPOLATE_LANCZOS)
				sh.blit_rect(im, Rect2i(0, 0, w, h), Vector2i(n * w, k * h))
				n += 1
				print("AT ", i, " st ", o.st, " y ", o.y, " vy ", o.vy, " rd ", (b.T.basis * Basis(b.Q[4]) * Vector3.DOWN).snappedf(.01), " tip ", (b.hp[6] - b.hp[0]).snappedf(.01), " mid ", (b.hp[2] - b.hp[0]).snappedf(.01), " len ", b.hr[0], " chest ", (b.T.basis * Basis(b.Q[2]) * Vector3.DOWN).snappedf(.01))
		RenderingServer.render_loop_enabled = true
	sh.save_jpg(a[0], .93)
	get_tree().quit()
