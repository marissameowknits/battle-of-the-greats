extends SceneTree
# arenas and projectiles: raw arrays -> packed scenes
var b: PackedByteArray
func f(q): return b.slice(q[0], q[0] + q[1])
func own(root: Node, n: Node):
	root.add_child(n)
	n.owner = root
func sh(p: String, d := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % p)
	for k in d: m.set_shader_parameter(k, d[k])
	return m
func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])
func arr(q, tang := false) -> Array:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = f(q.p).to_vector3_array()
	a[Mesh.ARRAY_NORMAL] = f(q.n).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = f(q.u).to_vector2_array()
	a[Mesh.ARRAY_COLOR] = f(q.c).to_color_array()
	a[Mesh.ARRAY_INDEX] = f(q.i).to_int32_array()
	if tang:
		var st := SurfaceTool.new()
		st.create_from_arrays(a)
		st.generate_tangents()
		a = st.commit_to_arrays()
	return a
func mat(m) -> Material:
	if m.at > 0 and m.map: return sh("leaf", {map = load(m.map), tint = Color(m.c[0], m.c[1], m.c[2]), cut = m.at, wind = 1.0})
	var s := StandardMaterial3D.new()
	s.albedo_color = Color(m.c[0], m.c[1], m.c[2], m.op)
	s.vertex_color_use_as_albedo = m.vc
	s.roughness = m.r
	s.metallic = m.m
	if m.map: s.albedo_texture = load(m.map)
	if m.n:
		s.normal_enabled = true
		s.normal_texture = load(m.n)
		s.normal_scale = m.ns
	if m.rm:
		s.roughness_texture = load(m.rm)
		s.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		if m.mm:
			s.metallic_texture = load(m.rm)
			s.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	s.uv1_scale = Vector3(m.rep[0], m.rep[1], 1)
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if m.at > 0:
		s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		s.alpha_scissor_threshold = m.at
	elif m.tr: s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if m.two: s.cull_mode = BaseMaterial3D.CULL_DISABLED
	if m.e[0] + m.e[1] + m.e[2] > 0:
		s.emission_enabled = true
		s.emission = Color(m.e[0], m.e[1], m.e[2]).linear_to_srgb()
	return s
func quad(c := Vector2.ZERO) -> QuadMesh:
	var q := QuadMesh.new()
	q.center_offset = Vector3(c.x, c.y, 0)
	return q
func stage(id: String):
	var dir := "/home/claude/gd/raw_a/%s/" % id
	b = FileAccess.get_file_as_bytes(dir + "g.bin")
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "g.json"))
	var root := Node3D.new()
	root.name = id
	root.set_meta("st", j.st)
	var ms := []
	for m in j.mats: ms.append(mat(m))
	for q in j.ms:
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr(q, not q.water and j.mats[q.mat].n != ""))
		am.surface_set_material(0, sh("water", {c = v3(j.mats[q.mat].c)}) if q.water else ms[q.mat])
		var mi := MeshInstance3D.new()
		mi.mesh = am
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if q.sh else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		own(root, mi)
	for q in j.inst:
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr(q, j.mats[q.mat].n != ""))
		var m: Material = ms[q.mat].duplicate()
		if m is StandardMaterial3D: m.vertex_color_use_as_albedo = true
		am.surface_set_material(0, m)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = am
		mm.instance_count = q.cnt
		mm.buffer = f(q.x).to_float32_array()
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if q.sh else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		own(root, mi)
	for q in j.ppl:
		var im := Image.create_from_data(128, int(q.rows) * 5, false, Image.FORMAT_RGBAF, f(q.t))
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = load("res://stages/person.res")
		mm.instance_count = q.n
		mm.buffer = f(q.x).to_float32_array()
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = sh("crowd", {dt = ImageTexture.create_from_image(im), rows = int(q.rows), uW = j.st.wear})
		mi.extra_cull_margin = 10
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.add_to_group("crowd", true)
		own(root, mi)
	var fm := sh("fire")
	for q in j.fires:
		var mi := MeshInstance3D.new()
		mi.mesh = quad(Vector2(0, .45))
		mi.material_override = fm
		mi.position = v3(q)
		mi.scale = Vector3(q[3], q[3] * 1.5, 1)
		mi.extra_cull_margin = 20
		own(root, mi)
	var gm := {}
	for q in j.S:
		var mi := MeshInstance3D.new()
		mi.mesh = quad()
		var c := Vector3(q[5], q[6], q[7])
		var k := str(c, q[8], q[9])
		if q[9] > 0:
			if not gm.has(k): gm[k] = sh("glow", {c = c * q[8], flick = 1.0 if j.fires.size() else 0.0})
			mi.material_override = gm[k]
		else: mi.material_override = sh("mist", {c = c, op = q[8], sp = .4 + fmod(abs(q[0]) * .37, 1.)})
		mi.position = v3(q)
		mi.scale = Vector3(q[3], q[4], 1)
		mi.extra_cull_margin = 300 if q[9] < 1 else 30
		own(root, mi)
	var rg := RandomNumberGenerator.new()
	for q in j.P:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = quad()
		mm.instance_count = q.n
		for i in int(q.n):
			mm.set_instance_transform(i, Transform3D(Basis(), Vector3(52.4 + rg.randf_range(-75, 75), rg.randf_range(0, 60), rg.randf_range(-50, 18))))
			mm.set_instance_custom_data(i, Color(rg.randf(), rg.randf(), rg.randf(), rg.randf()))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = sh("motes", {c = v3(q.c), v = v3(q.v), s = q.s, f = q.f, pet = q.pet})
		mi.extra_cull_margin = 200
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		own(root, mi)
	var ps := PackedScene.new()
	ps.pack(root)
	ResourceSaver.save(ps, "res://stages/%s.scn" % id, ResourceSaver.FLAG_COMPRESS)
	print(id)
	root.free()
func model(id: String):
	var d := "/home/claude/gd/raw_m/%s" % id
	b = FileAccess.get_file_as_bytes(d + ".gb")
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(d + ".gj"))
	var root := Node3D.new()
	root.name = id
	root.set_meta("F", int(j.F))
	root.set_meta("fr", f(j.fr).to_float32_array())
	var ms := []
	for m in j.M:
		var c := v3(m.c)
		if m.t == "ghost" and m.has("d"): ms.append(sh("ghost", {c = c, d = v3(m.d)}))
		elif m.t == "glow": ms.append(sh("glow", {c = c * m.op}))
		elif m.t == "fire": ms.append(sh("fire"))
		elif m.t == "tor": ms.append(sh("tor"))
		else:
			var s := StandardMaterial3D.new()
			s.albedo_color = Color(c.x, c.y, c.z, m.op).linear_to_srgb()
			s.albedo_color.a = m.op
			s.vertex_color_use_as_albedo = m.get("vc", false)
			s.roughness = m.r
			s.metallic = m.m
			if m.get("map"): s.albedo_texture = load(m.map)
			if m.t == "basic":
				s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				s.albedo_color = Color(c.x, c.y, c.z, m.op).linear_to_srgb()
				s.albedo_color.a = m.op
			if m.get("cc", 0) > 0:
				s.clearcoat_enabled = true
				s.clearcoat = m.cc
			if m.e[0] + m.e[1] + m.e[2] > 0:
				s.emission_enabled = true
				s.emission = Color(m.e[0], m.e[1], m.e[2]).linear_to_srgb()
			if m.tr: s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			if m.add: s.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
			if m.two: s.cull_mode = BaseMaterial3D.CULL_DISABLED
			ms.append(s)
	for q in j.parts:
		var mi := MeshInstance3D.new()
		if q.g < 0:
			mi.mesh = quad()
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.extra_cull_margin = 20
		else:
			var am := ArrayMesh.new()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr(q))
			mi.mesh = am
			if j.M[q.m].t != "std" or j.M[q.m].tr: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.material_override = ms[q.m]
		own(root, mi)
	var ps := PackedScene.new()
	ps.pack(root)
	ResourceSaver.save(ps, "res://fxm/%s.scn" % id, ResourceSaver.FLAG_COMPRESS)
	root.free()
func _init():
	var o: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/home/claude/gd/raw_a/person.json"))
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	var p := PackedVector3Array()
	var n := PackedVector3Array()
	var u := PackedVector2Array()
	for i in o.p.size() / 3:
		p.append(Vector3(o.p[i * 3], o.p[i * 3 + 1], o.p[i * 3 + 2]))
		n.append(Vector3(o.n[i * 3], o.n[i * 3 + 1], o.n[i * 3 + 2]))
		u.append(Vector2(o.a[i * 2], o.a[i * 2 + 1]))
	var ix := PackedInt32Array()
	for i in o.i.size() / 3:
		for k in [2, 1, 0]: ix.append(int(o.i[i * 3 + k]))
	a[Mesh.ARRAY_VERTEX] = p
	a[Mesh.ARRAY_NORMAL] = n
	a[Mesh.ARRAY_TEX_UV] = u
	a[Mesh.ARRAY_INDEX] = ix
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	ResourceSaver.save(am, "res://stages/person.res")
	var only := OS.get_cmdline_user_args()
	for d in DirAccess.get_directories_at("/home/claude/gd/raw_a/"):
		if d != "museum" and (only.is_empty() or only.has(d)): stage(d)
	for d in DirAccess.get_files_at("/home/claude/gd/raw_m/"):
		if d.ends_with(".gj") and (only.is_empty() or only.has(d.get_basename())): model(d.get_basename())
	quit()
