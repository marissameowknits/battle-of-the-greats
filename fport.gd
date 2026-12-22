extends Node3D
# makes a portrait sheet for someone who only exists in the app: 40 pictures of 150x156
func _ready():
	var id := OS.get_cmdline_user_args()[0]
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json"))
	var ar := Arena.new()
	add_child(ar)
	ar.open("castle")
	ar.scene.visible = false
	ar.env.background_mode = Environment.BG_COLOR
	ar.env.background_color = Color("#4a3a52")
	ar.env.fog_enabled = false
	ar.env.tonemap_exposure = 1.1
	var cam := Camera3D.new()
	add_child(cam)
	var b := Fighter3.new()
	add_child(b)
	b.setup(id, false)
	b.blink = 1000
	var sh := Image.create(1200, 780, false, Image.FORMAT_RGB8)
	for k in 60: b.face("sly", [6, 0])
	for i in 40:
		b.blink = 8 - (i - 20) if i >= 20 and i < 28 else 100
		b.face("sly", [6, 0])
		var w := i / 40.0 * TAU
		b.pose(D.kits[id].idle, {rot = 0.0, jaw = 0.0, breath = 1 + sin(w), look = 6 + 1.5 * sin(w), plant = 0.0, dip = 0.0, sz = 0.0})
		b.transform = Transform3D(Basis(Vector3.UP, .75), Vector3(52.4, 0, 0))
		var h := b.at(4, Vector3(0, .35, 0))
		cam.fov = 20
		if i == 0: cam.look_at_from_position(h + Vector3(0, .4, 15), h + Vector3(0, -.2, 0))
		for q in 2: await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		im.resize(150, 156, Image.INTERPOLATE_LANCZOS)
		sh.blit_rect(im, Rect2i(0, 0, 150, 156), Vector2i(i % 8 * 150, i / 8 * 156))
		if i == 0: im.save_jpg("res://faces/%s.jpg" % id, .92)
	sh.save_jpg("res://faces/s_%s.jpg" % id, .92)
	get_tree().quit()
