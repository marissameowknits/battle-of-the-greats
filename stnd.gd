extends Node
# test: everyone standing ready after a few seconds
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.root.visible = false
	var sh := Image.create(10 * 190, 4 * 210, false, Image.FORMAT_RGB8)
	g.mode = "practice"
	for k in [1, 4, 8, 10, 13, 16, 19]:
		g.pick = [k * 2, k * 2 + 1]
		g.spot = "castle"
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		for i in 100:
			g.tick()
			g.f[0].x = 560
			g.f[1].x = 700
			g.render(1)
		RenderingServer.render_loop_enabled = true
		g.cam.set_perspective(26, 2, 1800)
		g.cam.position = Vector3(630 / 12.4, 9, 58)
		for i in 2: await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var w := im.get_height() * 380 / 210
		im = im.get_region(Rect2i((im.get_width() - w) / 2, 0, w, im.get_height()))
		im.resize(380, 210, Image.INTERPOLATE_LANCZOS)
		sh.blit_rect(im, Rect2i(0, 0, 380, 210), Vector2i([1, 4, 8, 10, 13, 16, 19].find(k) % 5 * 380, [1, 4, 8, 10, 13, 16, 19].find(k) / 5 * 210))
	sh.save_jpg("/tmp/st.jpg", .92)
	get_tree().quit()
