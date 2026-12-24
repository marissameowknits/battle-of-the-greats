extends Node3D
# test: outfits side by side. args: out ids fit
func _ready():
	var a := OS.get_cmdline_user_args()
	var ar := Arena.new()
	add_child(ar)
	ar.open("court")
	var cam := Camera3D.new()
	add_child(cam)
	var g := Game.new()
	g.D = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json"))
	var ids := a[1].split(",")
	var W := 240
	var H := 400
	var sh := Image.create(ids.size() / 3 * W, 3 * H, false, Image.FORMAT_RGB8)
	for i in ids.size():
		var b := Fighter3.new()
		add_child(b)
		b.setup(ids[i], false)
		g.F3[0] = b
		var fs = Game.FS.new()
		b.face("proud", [0, 0])
		b.pose(g.D.poses.win, {rot = 0.0, jaw = 0.0, breath = 0.0, look = 0.0, plant = 0.0, dip = 0.0, sz = 0.0})
		b.transform = Transform3D(Basis(Vector3.UP, .55), Vector3(52.4, 0, 0))
		g.paint_fit(b, ids[i], int(a[2]))
		cam.fov = 24
		cam.look_at_from_position(Vector3(52.4, 7, 58), Vector3(52.4, 7, 0))
		for q in 2: await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var w := im.get_height() * W / H
		im = im.get_region(Rect2i((im.get_width() - w) / 2, 0, w, im.get_height()))
		im.resize(W, H, Image.INTERPOLATE_LANCZOS)
		sh.blit_rect(im, Rect2i(0, 0, W, H), Vector2i(i % (ids.size() / 3) * W, i / (ids.size() / 3) * H))
		b.visible = false
	sh.save_jpg(a[0], .9)
	get_tree().quit()
