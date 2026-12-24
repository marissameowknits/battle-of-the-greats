extends SceneTree
func _init():
	for k in ["skin", "body"]:
		var m: ArrayMesh = load("res://fighters/cleo_%s.res" % k)
		for s in m.get_surface_count():
			var a := m.surface_get_arrays(s)
			print(k, s, " fmt ", m.surface_get_format(s), " aabb ", m.get_aabb(), " v0 ", a[0][100], " n ", a[1][100], " b ", a[Mesh.ARRAY_BONES].slice(400, 404), " w ", a[Mesh.ARRAY_WEIGHTS].slice(400, 404), " idx ", a[Mesh.ARRAY_INDEX].slice(0, 6), " c0 ", a[Mesh.ARRAY_CUSTOM0].slice(0, 16) if a[Mesh.ARRAY_CUSTOM0] else null)
			var bad := 0
			for v in a[1]: if not v.is_finite(): bad += 1
			print(" bad normals ", bad)
	quit()
