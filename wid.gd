extends Node3D
# test: how wide each arena looks
func _ready():
	var cam := Camera3D.new()
	add_child(cam)
	var ar := Arena.new()
	add_child(ar)
	var l := OS.get_cmdline_user_args()[0].split(",")
	for s in l:
		ar.open(s)
		if s == "museum": ar.scene.position.z = -13
		cam.fov = 38
		cam.far = 1800
		cam.look_at_from_position(Vector3(52.4, 12, 48), Vector3(52.4, 11, 0))
		for q in 30: ar.tick(1.0 if s in ["arena", "mali", "stage"] else 0.0)
		for q in 2: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("/tmp/w_%s.jpg" % s)
	get_tree().quit()
