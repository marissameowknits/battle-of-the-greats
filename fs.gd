extends Node
# test: close picture of each fighter, front and back. args: out ids...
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
	var h := 460
	var back: bool = a.size() > 2
	var sh := Image.create(6 * w, ceili(ids.size() / 6.0) * h, false, Image.FORMAT_RGB8)
	g.mode = "practice"
	for k in ids.size():
		g.pick = [g.ix[ids[k]], g.ix["joan" if ids[k] != "joan" else "caes"]]
		g.spot = "patio"
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		for i in 60:
			g.tick()
			g.f[0].x = 640
			g.f[1].x = 1500
			g.f[0].f = 1
			g.render(1)
		RenderingServer.render_loop_enabled = true
		g.cam.set_perspective(20, 2, 1800)
		var c := Vector3(640 / 12.4, 0, 0)
		g.cam.position = c + (Vector3(-34, 11, 30) if back else Vector3(36, 11, 30))
		g.cam.look_at(c + Vector3(0, 8.2, 0))
		for i in 2: await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var q := im.get_height() * w / h
		im = im.get_region(Rect2i((im.get_width() - q) / 2, 0, q, im.get_height()))
		im.resize(w, h, Image.INTERPOLATE_LANCZOS)
		sh.blit_rect(im, Rect2i(0, 0, w, h), Vector2i(k % 6 * w, k / 6 * h))
	sh.save_jpg(a[0], .93)
	get_tree().quit()
