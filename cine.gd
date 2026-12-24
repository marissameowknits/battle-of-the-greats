extends Node
# test pictures of the camera shots. args: out a:b:stage ...
func _ready():
	var a := OS.get_cmdline_user_args()
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.sv.fit = {}
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	var W := 640
	var H := 360
	var sh := Image.create(4 * W, (a.size() - 1) * 2 * H, false, Image.FORMAT_RGB8)
	for r in a.size() - 1:
		var q := a[r + 1].split(":")
		g.mode = "single"
		g.pick = [g.ix[q[0]], g.ix[q[1]]]
		if q.size() > 3: g.sv.fit[q[0]] = int(q[3])
		g.sv.all = true
		g.spot = q[2]
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		RenderingServer.render_loop_enabled = false
		var n := 0
		var i := 0
		var ko := -1
		while n < 8 and i < 1400:
			i += 1
			if g.phase == "fight" and i < 400:
				g.f[0].en = 100
				g.f[1].x = g.f[0].x + 200
				g.press(0, "x")
				g.f[1].I = {l = 0, r = 0, u = 0, d = 0, b = 0}
			if g.phase == "fight" and i > 460 and ko < 0:
				g.f[1].hp = 1
				g.f[0].wins = 1
				g.f[1].st = "idle"
				g.f[1].y = 0
				g.f[1].x = g.f[0].x + 80
				g.press(0, "k")
			if g.phase == "ko" and ko < 0: ko = i
			g.tick()
			if g.slo > 0 and i % 1 == 0: g.slo -= 1
			g.render(1)
			var go: bool = i in [30, 96, 190] or g.freeze == 30 and g.dark > 0 and n == 3 or g.freeze == 4 and g.dark > 0 and n == 4 or n == 5 and ko > 0 and g.slo in range(30, 40) or n == 6 and ko > 0 and g.slo in range(1, 6) or n == 7 and g.phase == "end" and g.pt == 110
			if g.phase == "finish":
				g.f[1].x = g.f[0].x + 110
				g.press(0, "s")
			if go:
				RenderingServer.render_loop_enabled = true
				for z in 2: await RenderingServer.frame_post_draw
				RenderingServer.render_loop_enabled = false
				var im := get_viewport().get_texture().get_image()
				im.convert(Image.FORMAT_RGB8)
				im.resize(W, H, Image.INTERPOLATE_LANCZOS)
				sh.blit_rect(im, Rect2i(0, 0, W, H), Vector2i(n % 4 * W, (r * 2 + n / 4) * H))
				n += 1
		print(q[0], " shots ", n, " i ", i, " phase ", g.phase)
		RenderingServer.render_loop_enabled = true
	sh.save_jpg(a[0], .92)
	get_tree().quit()
