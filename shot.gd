extends Node3D
# test: arena + two fighters, saved to a picture
func _ready():
	var a := OS.get_cmdline_user_args()
	var ar := Arena.new()
	add_child(ar)
	var fs := []
	for i in 2:
		var f := Fighter3.new()
		add_child(f)
		f.setup(a[i + 1], a[i + 1] in ["mans","alex","boud","caes","shak","sunt"])
		fs.append(f)
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	var P: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json")).poses
	for st in a[0].split(","):
		ar.open(st)
		var w := float(a[3]) if a.size() > 3 else 58.0
		var D := w / 2 / .325
		var asp := 16.0 / 9
		var H := w / asp
		var c := 9.5
		var y0 := -3.7
		if a.size() > 4:
			y0 = float(a[4])
		cam.position = Vector3(52.4 if a.size() < 6 else float(a[5]), c, D)
		var q := 2.0 / D
		cam.set_frustum(H * q, Vector2(0, (y0 - c + H / 2) * q), 2.0, 1800)
		for i in 2:
			var pp: Array = P.idle if i == 0 or a.size() < 7 else P[a[6]]
			for n in 3: fs[i].steps(650 + (90 if i else -90), -1 if i else 1, 0, true)
			for n in 40: fs[i].spring(0, n)
			fs[i].pose(pp, {rot = 0.0, breath = 0.0, look = 0.0, jaw = 0.0, sz = 0.0, dip = .1, plant = 0.0})
			fs[i].place(650 + (90 if i else -90), 0, -1 if i else 1)
		if OS.has_environment('NOF'):
			for f in fs:
				if OS.get_environment('NOF').contains('s'): f.skin.visible = false
				if OS.get_environment('NOF').contains('b'): f.body.visible = false
				if OS.get_environment('NOF').contains('h'): f.body.set_surface_override_material(1, StandardMaterial3D.new())
				if OS.get_environment('NOF').contains('c'): f.body.set_surface_override_material(0, StandardMaterial3D.new())
		for n in 4:
			var t0 := Time.get_ticks_msec()
			await RenderingServer.frame_post_draw
			print('frame ', Time.get_ticks_msec() - t0)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("/tmp/gd_%s.png" % st)
		print("shot ", st, " ", fs[0].skin.mesh.get_surface_count(), " ", fs[0].skin.get_aabb(), fs[0].skin.global_transform, " ", fs[0].W[4], fs[0].Q[4], " ", RenderingServer.skeleton_bone_get_transform(fs[0].sk, 4))
	get_tree().quit()
