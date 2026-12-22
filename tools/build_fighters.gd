extends SceneTree
func cus(a, v: PackedVector3Array, n: PackedVector3Array):
	var h := PackedByteArray()
	h.resize(v.size() * 8)
	var m := PackedByteArray()
	m.resize(v.size() * 4)
	for i in v.size():
		h.encode_half(i * 8, v[i].x)
		h.encode_half(i * 8 + 2, v[i].y)
		h.encode_half(i * 8 + 4, v[i].z)
		m.encode_s8(i * 4, int(n[i].x * 127))
		m.encode_s8(i * 4 + 1, int(n[i].y * 127))
		m.encode_s8(i * 4 + 2, int(n[i].z * 127))
	a[Mesh.ARRAY_CUSTOM0] = h
	a[Mesh.ARRAY_CUSTOM1] = m
const CF := (Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA8_SNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
# turns raw arrays into ready meshes: res://fighters/<id>.res
func _init():
	var dir := "/home/claude/gd/raw/"
	var only := OS.get_cmdline_user_args()
	for f in DirAccess.get_files_at(dir):
		if not f.ends_with(".bin"): continue
		var id := f.get_basename()
		if only.size() and not only.has(id): continue
		var b := FileAccess.get_file_as_bytes(dir + f)
		var n := b.decode_u32(0)
		var h: Dictionary = JSON.parse_string(b.slice(4, 4 + n).get_string_from_utf8())
		var g := func(k): return b.slice(4 + n + int(h.ix[k][0]), 4 + n + int(h.ix[k][0]) + int(h.ix[k][1]))
		var skin := ArrayMesh.new()
		for s in ["blink", "effort", "pain"]: skin.add_blend_shape(s)
		skin.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = g.call("sp").to_vector3_array()
		a[Mesh.ARRAY_NORMAL] = g.call("sn").to_vector3_array()
		a[Mesh.ARRAY_TEX_UV] = g.call("su").to_vector2_array()
		a[Mesh.ARRAY_COLOR] = g.call("sc").to_color_array()
		a[Mesh.ARRAY_BONES] = g.call("sb").to_int32_array()
		a[Mesh.ARRAY_WEIGHTS] = g.call("sw").to_float32_array()
		a[Mesh.ARRAY_INDEX] = g.call("si").to_int32_array()
		var st := SurfaceTool.new()
		st.create_from_arrays(a)
		st.generate_tangents()
		var t := st.commit_to_arrays()
		a[Mesh.ARRAY_TANGENT] = t[Mesh.ARRAY_TANGENT]
		if t[Mesh.ARRAY_VERTEX].size() != a[Mesh.ARRAY_VERTEX].size(): a = t
		cus(a, a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_NORMAL])
		var bs := []
		for m in ["smb", "smr", "smp"]:
			var q := []
			q.resize(Mesh.ARRAY_MAX)
			q[Mesh.ARRAY_VERTEX] = g.call(m).to_vector3_array()
			q[Mesh.ARRAY_NORMAL] = a[Mesh.ARRAY_NORMAL]
			q[Mesh.ARRAY_TANGENT] = a[Mesh.ARRAY_TANGENT]
			bs.append(q)
		skin.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, bs, {}, CF)
		var body := ArrayMesh.new()
		for s in ["c", "h"]:
			var q := []
			q.resize(Mesh.ARRAY_MAX)
			q[Mesh.ARRAY_VERTEX] = g.call(s + "p").to_vector3_array()
			q[Mesh.ARRAY_NORMAL] = g.call(s + "n").to_vector3_array()
			q[Mesh.ARRAY_TEX_UV] = g.call(s + "u").to_vector2_array()
			if s == "c":
				q[Mesh.ARRAY_TEX_UV2] = g.call("c2").to_vector2_array()
				cus(q, q[Mesh.ARRAY_VERTEX], q[Mesh.ARRAY_NORMAL])
			q[Mesh.ARRAY_COLOR] = g.call(s + "c").to_color_array()
			q[Mesh.ARRAY_BONES] = g.call(s + "b").to_int32_array()
			q[Mesh.ARRAY_WEIGHTS] = g.call(s + "w").to_float32_array()
			q[Mesh.ARRAY_INDEX] = g.call(s + "i").to_int32_array()
			body.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, q, [], {}, (CF if s == "c" else 0))
		skin.set_meta("info", {"j": h.j, "floor": h.floor, "e": h.e})
		ResourceSaver.save(skin, "res://fighters/%s_skin.res" % id, ResourceSaver.FLAG_COMPRESS)
		ResourceSaver.save(body, "res://fighters/%s_body.res" % id, ResourceSaver.FLAG_COMPRESS)
		print(id, " ", skin.surface_get_array_len(0), " ", body.surface_get_array_len(0), " ", body.surface_get_array_len(1))
	quit()
