extends Node
# tool: turns sup/*.sup into scenes the game loads quickly
func _ready():
	for fn in DirAccess.get_files_at("res://sup"):
		if not fn.ends_with(".sup"): continue
		var b := FileAccess.get_file_as_bytes("res://sup/" + fn).decompress_dynamic(-1, FileAccess.COMPRESSION_DEFLATE)
		var hl := b.decode_u32(0)
		var h: Dictionary = JSON.parse_string(b.slice(4, 4 + hl).get_string_from_utf8())
		var o := 4 + hl
		var n := int(h.n)
		var V := PackedVector3Array()
		var N := PackedVector3Array()
		var C := PackedColorArray()
		V.resize(n)
		N.resize(n)
		C.resize(n)
		var lo := Vector3(h.lo[0], h.lo[1], h.lo[2])
		for i in n: V[i] = lo + Vector3(b.decode_u16(o + i * 6), b.decode_u16(o + i * 6 + 2), b.decode_u16(o + i * 6 + 4)) / 65535.0 * h.sp
		o += n * 6
		for i in n: N[i] = Vector3(b.decode_s8(o + i * 3), b.decode_s8(o + i * 3 + 1), b.decode_s8(o + i * 3 + 2)).normalized()
		o += n * 3
		for i in n: C[i] = Color8(b[o + i * 3], b[o + i * 3 + 1], b[o + i * 3 + 2], b[o + n * 3 + i])
		o += n * 4
		var mt := b.slice(o, o + n * 4)
		o += n * 4
		var ji := b.slice(o, o + n * 4)
		o += n * 4
		var jw := b.slice(o, o + n * 4)
		o += n * 4
		o += (4 - (o - 4 - hl) % 4) % 4
		var I := b.slice(o, o + int(h.t) * 12).to_int32_array()
		o += int(h.t) * 12
		for i in int(h.t):
			var q := I[i * 3 + 1]
			I[i * 3 + 1] = I[i * 3 + 2]
			I[i * 3 + 2] = q
		var F := int(h.F)
		var nb := int(h.b)
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = V
		a[Mesh.ARRAY_NORMAL] = N
		a[Mesh.ARRAY_COLOR] = C
		a[Mesh.ARRAY_CUSTOM0] = ji
		a[Mesh.ARRAY_CUSTOM1] = jw
		a[Mesh.ARRAY_CUSTOM2] = mt
		a[Mesh.ARRAY_INDEX] = I
		var m := ArrayMesh.new()
		var u := Mesh.ARRAY_CUSTOM_RGBA8_UNORM
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, u << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | u << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT | u << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT)
		m.custom_aabb = m.get_aabb().grow(h.sp * .3)
		var im := Image.create_from_data(nb * 3, F, false, Image.FORMAT_RGBAF, b.slice(o, o + F * nb * 48))
		var t := ShaderMaterial.new()
		t.shader = load("res://shaders/sup.gdshader")
		t.set_shader_parameter("bones", ImageTexture.create_from_image(im))
		t.set_shader_parameter("nf", float(F))
		t.resource_local_to_scene = true
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.material_override = t
		mi.set_meta("F", F)
		mi.set_meta("sup", true)
		var p := PackedScene.new()
		p.pack(mi)
		var e := ResourceSaver.save(p, "res://fxm/%s.scn" % fn.get_basename(), ResourceSaver.FLAG_COMPRESS)
		print(fn, " ", n, " ", F, " ", nb, " ", o + F * nb * 48 - b.size(), " ", e)
	get_tree().quit()
