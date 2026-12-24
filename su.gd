extends Node
# test: every Super, two moments each. args: out ids [ticks after it starts, comma list]
func _ready():
	var a := OS.get_cmdline_user_args()
	var ids := a[1].split(",")
	var tk := (a[2] if a.size() > 2 else "26,52").split(",")
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	g.sv.cap = false
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.root.visible = false
	var C := 4
	var W := 640
	var H := 360
	var N := ids.size() * tk.size()
	var sh := Image.create(C * W, ceili(N / float(C)) * H, false, Image.FORMAT_RGB8)
	var n := 0
	for id in ids:
		RenderingServer.render_loop_enabled = true
		g.mode = "single"
		g.pick = [g.ix[id], g.ix["mans" if id != "mans" else "caes"]]
		g.spot = g.roster[g.ix[id]].st
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		RenderingServer.render_loop_enabled = false
		for i in 330: g.tick()
		g.phase = "fight"
		g.f[0].x = 500
		g.f[1].x = 760
		g.f[0].en = 100
		g.set_(g.f[0], "idle")
		seed(3)
		g.do_super(g.f[0], g.f[1])
		var k := 0
		var c := 0
		while c < tk.size() and k < 400:
			for o in g.f:
				o.I = {l = 0, r = 0, u = 0, d = 0, b = 0}
				o.said = 0
				o.hp = 100
			g.tick()
			g.render(1)
			if g.ents.size() or k: k += 1
			if k == int(tk[c]):
				RenderingServer.render_loop_enabled = true
				for q in 2: await RenderingServer.frame_post_draw
				RenderingServer.render_loop_enabled = false
				var im := get_viewport().get_texture().get_image()
				im.convert(Image.FORMAT_RGB8)
				im.resize(W, H, Image.INTERPOLATE_LANCZOS)
				sh.blit_rect(im, Rect2i(0, 0, W, H), Vector2i(n % C * W, n / C * H))
				n += 1
				c += 1
		sh.save_jpg(a[0], .9)
	get_tree().quit()
