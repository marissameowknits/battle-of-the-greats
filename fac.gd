extends Node3D
# test: faces in every mood
func _ready():
	var a := OS.get_cmdline_user_args()
	var ar := Arena.new()
	add_child(ar)
	ar.open("castle")
	var cam := Camera3D.new()
	add_child(cam)
	var P: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json")).poses
	var ids: Array = a[0].split(",")
	var ms: Array = a[1].split(",")
	for i in ids.size():
		var b := Fighter3.new()
		add_child(b)
		b.setup(ids[i], false)
		for j in ms.size():
			for k in 40: b.face(ms[j], [0, 0], 1.0 if ms[j] == "shock" else 0.0)
			b.blink = 60
			b.face(ms[j], [0, 0])
			b.pose(P.win, {rot = 0.0, jaw = .5 if ms[j] in ["shock", "fierce"] else 0.0, breath = 0.0, look = 0.0, plant = 0.0, dip = 0.0, sz = 0.0})
			b.look_param("dmg", float(a[2]) if a.size() > 2 else 0.0)
			b.transform = Transform3D(Basis(Vector3.UP, .55), Vector3(52.4, 0, 0))
			var h := b.at(4, Vector3(0, .9, .6))
			cam.fov = 22
			cam.look_at_from_position(h + Vector3(0, .2, 10), h)
			for q in 2: await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("/tmp/fc_%d_%d.png" % [i, j])
		b.visible = false
	get_tree().quit()
