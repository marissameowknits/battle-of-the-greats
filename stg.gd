extends Node
# test: picture of each stage. args: out
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.root.visible = false
	var L := OS.get_cmdline_user_args()[1].split(",")
	var sh := Image.create(3 * 600, 2 * 337, false, Image.FORMAT_RGB8)
	g.mode = "practice"
	g.pick = [g.ix["alex"], g.ix["boud"]]
	for k in L.size():
		g.spot = L[k]
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		for i in 60:
			g.tick()
			g.f[0].x = 560
			g.f[1].x = 730
			g.render(1)
		RenderingServer.render_loop_enabled = true
		for i in 2: await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		im.resize(600, 337, Image.INTERPOLATE_LANCZOS)
		sh.blit_rect(im, Rect2i(0, 0, 600, 337), Vector2i(k % 3 * 600, k / 3 * 337))
	sh.save_jpg(OS.get_cmdline_user_args()[0], .92)
	get_tree().quit()
