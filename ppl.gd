extends Node3D
# tool: pictures of the townspeople for the crowds. each person: 10 poses, colour and a cloth mask
const PO := [
	[2, 0, -5, -8, 8, 0, 4, 14, 6, 18, 0, 0, 0], [2, 3, -3, -6, 10, -2, 8, 24, 3, 12, 0, 4, 0],
	[-3, -8, -6, -10, 9, -2, 14, 40, 168, 178, 0, 6, 0], [-3, -8, -6, -10, 9, -2, 10, 34, 158, 214, 0, 2, 0],
	[-5, -12, -8, -12, 12, -2, 160, 184, 170, 172, 0, 0, 0], [-5, -10, -8, -14, 12, -4, 172, 170, 158, 196, 0, 4, 0],
	[2, 2, -5, -8, 8, 0, 44, 118, 40, 112, 0, 0, 0], [2, 4, -5, -8, 8, 0, 30, 96, 28, 92, 0, 2, 0],
	[4, -4, -6, -12, 10, -2, 118, 196, 112, 200, 0, 0, 0], [3, 6, -5, -8, 8, 0, 12, 92, 6, 20, 0, -6, 0]]
const FACES := ["calm", "calm", "glad", "glad", "glad", "glad", "glad", "glad", "shock", "glad"]
func _ready():
	var ids := OS.get_cmdline_user_args()[0].split(",")
	var ar := Arena.new()
	add_child(ar)
	ar.open("castle")
	ar.scene.visible = false
	ar.env.background_mode = Environment.BG_CLEAR_COLOR
	RenderingServer.set_default_clear_color(Color(0, 0, 0, 0))
	get_viewport().transparent_bg = true
	ar.env.fog_enabled = false
	ar.env.tonemap_exposure = .95
	ar.env.glow_enabled = false
	ar.env.ssao_enabled = false
	ar.key.light_color = Color.WHITE
	ar.key.light_energy = .75
	ar.key.look_at_from_position(Vector3(25, 60, 70), Vector3.ZERO)
	ar.rim.light_energy = .25
	ar.pt.visible = false
	var cam := Camera3D.new()
	add_child(cam)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 26
	cam.look_at_from_position(Vector3(52.4, 12.5, 60), Vector3(52.4, 12.3, 0))
	var bl := ShaderMaterial.new()
	bl.shader = Shader.new()
	bl.shader.code = "shader_type spatial;render_mode unshaded;void fragment(){ALBEDO=vec3(0.);}"
	var wh := ShaderMaterial.new()
	wh.shader = Shader.new()
	wh.shader.code = "shader_type spatial;render_mode unshaded;void fragment(){ALBEDO=vec3(1.);}"
	for id in ids:
		var b := Fighter3.new()
		add_child(b)
		b.setup(id, false)
		for k in PO.size():
			b.blink = 1000
			for q in 40: b.face(FACES[k] if Fighter3.MOOD.has(FACES[k]) else Fighter3.MOOD.keys()[0], [0, 0], .5 if k in [2, 3, 4, 5, 8] else 0.0)
			b.blink = 1000
			b.pose(PO[k], {rot = 0.0, jaw = 0.0, breath = 1.0, look = 0.0, plant = 0.0, dip = 0.0, sz = 0.0})
			b.transform = Transform3D(Basis(Vector3.UP, [.5, .3, .45, .4, .5, .55, .4, .42, .5, .2][k]), Vector3(52.4, 0, 0))
			for m in 2:
				b.skin.set_surface_override_material(0, bl if m else b.mats[0])
				b.body.set_surface_override_material(0, wh if m else b.mats[1])
				b.body.set_surface_override_material(1, bl if m else b.mats[2])
				for q in 2: await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("/tmp/pp/%s_%d_%d.png" % [id, k, m])
		b.queue_free()
		print(id)
	get_tree().quit()
