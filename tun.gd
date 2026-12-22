extends SceneTree
func _init():
	for id in ["cleo", "wuze"]:
		var t := Time.get_ticks_msec()
		var m := Fighter3.unpack(id)
		print(id, " ms ", Time.get_ticks_msec() - t)
		for q in [[m[0], "skin", 0], [m[1], "body", 0], [m[1], "body", 1]]:
			var a: Array = q[0].surface_get_arrays(q[2])
			var b: Array = load("res://fighters/%s_%s.res" % [id, q[1]]).surface_get_arrays(q[2])
			var e := 0.0
			var en := 0.0
			for i in a[0].size():
				e = maxf(e, a[0][i].distance_to(b[0][i]))
				en = maxf(en, a[1][i].distance_to(b[1][i]))
			print(q[1], q[2], " pos err ", e, " normal err ", en, " idx same ", a[Mesh.ARRAY_INDEX] == b[Mesh.ARRAY_INDEX], " bones same ", a[Mesh.ARRAY_BONES] == b[Mesh.ARRAY_BONES])
	quit()
