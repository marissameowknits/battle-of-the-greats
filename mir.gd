extends Node3D
# test: the same person facing left and right should be lit the same way from the camera
func _ready():
	var ar := Arena.new()
	add_child(ar)
	ar.open("arena")
	var cam := Camera3D.new()
	add_child(cam)
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json"))
	for i in 2:
		for j in 2:
			var b := Fighter3.new()
			add_child(b)
			b.setup(["napo", "boud"][j], j == 1)
			b.face("grim", [0, 0])
			b.pose(D.kits.napo.idle, {rot = 0.0, jaw = 0.0, breath = 0.0, look = 0.0, plant = 0.0, dip = 0.0, sz = 0.0})
			b.place((52.4 + (i * 2 - 1) * 5 + (j * 2 - 1) * 10) * 12.4, 0, 1 if i == 0 else -1)
	cam.fov = 26
	cam.look_at_from_position(Vector3(52.4, 10, 52), Vector3(52.4, 9.5, 0))
	for q in 3: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/tmp/mir.png")
	get_tree().quit()
