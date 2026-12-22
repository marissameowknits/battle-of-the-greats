extends Node3D
# test: whole figures. ids poses stone
func _ready():
	var a := OS.get_cmdline_user_args()
	var ar := Arena.new()
	add_child(ar)
	ar.open(a[3] if a.size() > 3 else "castle")
	var cam := Camera3D.new()
	add_child(cam)
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json"))
	var ids: Array = a[0].split(",")
	var ps: Array = a[1].split(",")
	for i in ids.size():
		var b := Fighter3.new()
		add_child(b)
		b.setup(ids[i], false)
		var p: Array = D.poses[ps[i % ps.size()]].duplicate()
		for k in 40: b.face("sly", [0, 0])
		var t: Array = a[2].split(":")
		b.look_param("stone", float(t[0]))
		if t.size() > 1: b.look_param("turn", float(t[1]))
		if t.size() > 2: b.look_param("dmg", float(t[2]))
		b.pose(p, {rot = 0.0, jaw = 0.0, breath = 0.0, look = 0.0, plant = 0.0, dip = 0.0, sz = 0.0})
		b.transform = Transform3D(Basis(Vector3.UP, .55), Vector3(52.4 + (i - (ids.size() - 1) / 2.0) * 9, 0, 0))
	cam.fov = 30
	var n := ids.size()
	cam.look_at_from_position(Vector3(52.4, 11, 28 + n * 9), Vector3(52.4, 9, 0))
	for q in 3: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/tmp/fig.png")
	get_tree().quit()
