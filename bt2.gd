extends Node
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.root.visible = false
	g.mode = "practice"
	g.pick = [g.ix["joan"], g.ix["caes"]]
	g.spot = "arena"
	g.begin_match()
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	for i in 100:
		g.tick()
		g.f[0].x = 570
		g.f[1].x = 720
		g.render(1)
	RenderingServer.render_loop_enabled = true
	var sh := Image.create(4 * 480, 3 * 300, false, Image.FORMAT_RGB8)
	var L := [["idle", 20], ["walk", 24], ["run", 20], ["crouch", 20], ["kick", 10], ["low", 9], ["chop", 14], ["up", 8], ["jump", 16], ["hit", 8], ["down", 20], ["win", 90]]
	for k in L.size():
		for j in 2:
			var o = g.f[j]
			g.set_(o, "idle")
			o.x = 560 if j == 0 else 740
			o.y = 0
			o.vx = 0
			o.f = 1 if j == 0 else -1
			for i in 30: g.render(1); g.t += 1
			if L[k][0] in ["kick", "low", "chop", "up"]: g.start(o, L[k][0])
			elif L[k][0] == "walk": o.vx = o.f * 4
			elif L[k][0] == "run":
				o.vx = 7.4 * o.f
				o.go = 7.4 * o.f
			else: g.set_(o, L[k][0])
		for i in L[k][1]:
			for j in 2:
				g.f[j].t += 1
				g.f[j].keep()
				g.target(g.f[j])
			g.t += 1
			g.render(1)
		g.cam.set_perspective(25, 2, 1800)
		g.cam.position = Vector3(650 / 12.4, 8.5, 52)
		for i in 2: await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		im = im.get_region(Rect2i(64, 0, 1152, 720))
		im.resize(480, 300, Image.INTERPOLATE_LANCZOS)
		sh.blit_rect(im, Rect2i(0, 0, 480, 300), Vector2i(k % 4 * 480, k / 4 * 300))
	sh.save_jpg(OS.get_cmdline_user_args()[0], .93)
	get_tree().quit()
