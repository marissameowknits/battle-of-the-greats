extends Node3D
# test: recorded clips on a fighter, eight pictures each
func _ready():
	var a := OS.get_cmdline_user_args()
	var ar := Arena.new()
	add_child(ar)
	ar.open("castle")
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 26
	cam.look_at_from_position(Vector3(52.4, 10, 62), Vector3(52.4, 9.6, 0))
	var b := Fighter3.new()
	add_child(b)
	b.setup(a[1], false)
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json"))
	var L := a[0].split(",")
	var sh := Image.create(8 * 240, L.size() * 270, false, Image.FORMAT_RGB8)
	Fighter3.moves()
	for j in L.size():
		var m: Array = Fighter3.MV[L[j]]
		for k in 8:
			var f: float = [0, .5 * m[2], .8 * m[2], m[2], m[2] + .15 * (m[1] - m[2]), m[2] + .4 * (m[1] - m[2]), m[2] + .7 * (m[1] - m[2]), m[1] - 1][k] if m[2] > 0 else m[1] * k / 8.0
			b.pose(D.kits[a[1]].idle, {rot = 0.0, jaw = 0.0, breath = 0.0, look = 0.0, plant = 0.0, dip = 0.0, sz = 0.0, cl = [L[j], f, 1.0]})
			b.place(650, 0, 1)
			for q in 2: await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var w := im.get_height() * 240 / 270
			im = im.get_region(Rect2i((im.get_width() - w) / 2, 0, w, im.get_height()))
			im.resize(240, 270, Image.INTERPOLATE_LANCZOS)
			sh.blit_rect(im, Rect2i(0, 0, 240, 270), Vector2i(k * 240, j * 270))
	sh.save_jpg("/tmp/mv.jpg", .9)
	get_tree().quit()
