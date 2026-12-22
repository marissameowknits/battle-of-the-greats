extends Node3D
func _ready():
	var ar := Arena.new()
	add_child(ar)
	var cam := Camera3D.new()
	add_child(cam)
	cam.position = Vector3(52.4, 9.5, 92)
	cam.set_frustum(33.0 * 2 / 92, Vector2(0, 0), 2.0, 1800)
	for st in ["bloom", "karst", "plain", "patio", "temple", "nile"]:
		ar.open(st)
		var V := ""
		for m in ar.scene.find_children("*", "MultiMeshInstance3D", true, false):
			var q = m.multimesh.mesh.surface_get_material(0) if m.multimesh.mesh else null
			if q is StandardMaterial3D and m.multimesh.instance_count > 40:
				if V == "scissor": q.transparency = 0
				if V == "tex": q.albedo_texture = null
				if V == "cull": q.cull_mode = 0
				if V == "col": q.vertex_color_use_as_albedo = false
				if V == "shadow": m.cast_shadow = 0
				if V == "aniso": q.texture_filter = 3
		for n in 30: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("/tmp/lf_%s.png" % st)
		for m in ar.scene.find_children("*", "MultiMeshInstance3D", true, false):
			var q = m.multimesh.mesh.surface_get_material(0) if m.multimesh.mesh else null
			if q is StandardMaterial3D and m.multimesh.instance_count > 200:
				print(st, " ", m.multimesh.instance_count, " col ", m.multimesh.get_instance_color(5), " buf ", m.multimesh.buffer.size(), " tex ", q.albedo_texture.resource_path if q.albedo_texture else "none", " ", q.albedo_texture.get_image().get_pixel(128, 128) if q.albedo_texture else "", " alb ", q.albedo_color, " uc ", m.multimesh.use_colors)
				break
	get_tree().quit()
