extends Node3D
func _ready():
	var ar := Arena.new()
	add_child(ar)
	ar.open("arena")
	var P: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json")).poses
	var K: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json")).kits
	var cam := Camera3D.new()
	add_child(cam)
	cam.position = Vector3(52.4, 9.5, 92)
	cam.set_frustum(24.0 * 2 / 92, Vector2(0, (-3.5 - 9.5 + 12) * 2 / 92), 2.0, 1800)
	var fs := []
	var ids: Array = OS.get_cmdline_user_args()[0].split(",")
	for pp in ["idle", "kick", "fly"]:
		for f in fs: f.queue_free()
		fs = []
		for i in ids.size():
			var f := Fighter3.new()
			add_child(f)
			f.setup(ids[i], false)
			for n in 40: f.spring(0, n)
			f.pose(K[ids[i]].idle if pp == "idle" else P[pp], {rot = 0.0, breath = 0.0, look = 0.0, jaw = 0.0, sz = 0.0, dip = .1, plant = 0.0})
			f.place(650 + (i - (ids.size() - 1) / 2.0) * 92, 0, 1)
			fs.append(f)
		for n in 6: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("/tmp/sk_%s_%s.png" % [OS.get_environment("TAG"), pp])
	get_tree().quit()
