class_name Arena extends Node3D
# loads one arena and sets its sky, sun, lamps, haze and tone
const CX := 52.4
static var hq := true
var env := Environment.new()
var we := WorldEnvironment.new()
var key := DirectionalLight3D.new()
var rim := DirectionalLight3D.new()
var pt := OmniLight3D.new()
var fxl := OmniLight3D.new()
var face := OmniLight3D.new()
var scene: Node3D
var id := ""
var ex := 1.0
var crowd := []
var cheer := 0.0
func _init():
	we.environment = env
	for n in [we, key, rim, pt, fxl, face]: add_child(n)
	face.omni_range = 26
	face.light_energy = 0
	face.light_color = Color(1, .9, .8)
	face.light_specular = .4
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = true
	env.glow_intensity = .55
	env.glow_bloom = .02
	env.glow_hdr_threshold = 1.15
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_sky_affect = 0.0
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.06
	env.adjustment_contrast = 1.04
	key.shadow_enabled = true
	key.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	key.directional_shadow_max_distance = 190
	key.shadow_bias = .06
	key.shadow_normal_bias = 1.2
	key.shadow_blur = 1.5 if hq else 1.1
	key.light_angular_distance = 1.2 if hq else 0.0
	fxl.omni_range = 70
	fxl.omni_attenuation = 1.0
	fxl.light_energy = 0
static func col(h: String) -> Color: return Color(h)
# how a stage looks when a boss has made it his own: sky from, light, colors, dark and bright tint, fog, figures far behind
const LOOK := {
	watch = {ex = .5, sat = .82, a = Color(.03, .04, .09), b = Color(.86, .92, 1.0), fog = "#1a2030"},
	alex = {sky = "nile", ex = .82, sat = 1.1, a = Color(.1, .03, .02), b = Color(1.0, .86, .66), fog = "#c98a52", far = [["elephant", -4, -46, 1, 0, 3], ["elephant", 112, -44, 1, 180, 9], ["phalanx", 18, -34, 1, 0, 2], ["phalanx", 28, -34, 1, 0, 9], ["phalanx", 76, -34, 1, 180, 5], ["phalanx", 86, -34, 1, 180, 12]]},
	nero = {sky = "night", ex = .62, sat = 1.16, a = Color(.09, .01, .02), b = Color(1.0, .74, .5), fog = "#5a1c0c", fire = [2, 24, 80, 104]},
	wuze = {sky = "night", ex = .74, sat = 1.12, a = Color(.05, .03, .07), b = Color(1.0, .9, .72), fog = "#5c4a50", far = [["watch", 10, -30, 1, 0, 3], ["watch", 95, -30, 1, 180, 7]]},
	blac = {sky = "night", ex = .86, sat = .86, a = Color(.02, .04, .09), b = Color(.82, .92, 1.0), fog = "#1c2836", far = [["france", -28, -86, 1.5, 0, 2], ["fireship", 128, -110, 1.6, 180, 5]]},
	napo = {sky = "moor", ex = .7, sat = .74, a = Color(.07, .05, .04), b = Color(1.0, .93, .82), fog = "#77706a", far = [["horse", 4, -34, 1, 0, 3], ["horse", 24, -37, 1, 0, 9], ["horse", 100, -34, 1, 180, 6], ["horse", 82, -37, 1, 180, 12]]},
	stal = {sky = "night", ex = .5, sat = .62, a = Color(.03, .05, .1), b = Color(.86, .94, 1.0), fog = "#5d6c80", far = [["tankm", 6, -34, 1, 20, 0], ["tankm", 98, -34, 1, 160, 0]]},
	ceau = {sky = "moor", ex = .62, sat = .55, a = Color(.05, .05, .05), b = Color(.95, .97, .9), fog = "#6a6d6a", far = [["agent", 14, -24, 1, 0, 3], ["agent", 24, -25, 1, 0, 10], ["agent", 80, -24, 1, 180, 6], ["agent", 90, -25, 1, 180, 13]]},
	cura = {ex = .6, sat = .8, a = Color(.05, .02, .08), b = Color(.88, 1.0, .94), fog = "#20303a"}}
var fires := []
func open(i: String, look := ""):
	if id == i + look: return
	id = i
	if scene: scene.queue_free()
	scene = load("res://stages/%s.scn" % i).instantiate()
	add_child(scene)
	var s: Dictionary = scene.get_meta("st")
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/sky.gdshader")
	var v := func(a): return Vector3(a[0], a[1], a[2])
	var lin := func(h): var c := Color(h).srgb_to_linear(); return Vector3(c.r, c.g, c.b)
	var K: Dictionary = LOOK.get(look, {})
	m.set_shader_parameter("pan", load("res://stages/sky_%s.jpg" % K.get("sky", i)))
	m.set_shader_parameter("gnd", lin.call(s.gnd) * .55)
	m.set_shader_parameter("kd", v.call(s.key[2]).normalized())
	m.set_shader_parameter("kc", lin.call(s.key[0]))
	m.set_shader_parameter("rd", v.call(s.rim[2]).normalized())
	m.set_shader_parameter("rc", lin.call(s.rim[0]))
	var sky := Sky.new()
	sky.sky_material = m
	sky.radiance_size = Sky.RADIANCE_SIZE_256 if hq else Sky.RADIANCE_SIZE_128
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = sky
	env.ambient_light_energy = {arena = .46, bloom = .58, karst = .56, court = .58, temple = .54, patio = .56, mali = .56, snow = .55, moor = .6, plain = .6, nile = .6}.get(id, .8)
	env.fog_light_color = Color(s.fog[0])
	env.fog_density = 1.0
	env.fog_depth_begin = 0.0
	env.fog_depth_end = 2.2 / s.fog[1]
	env.fog_depth_curve = .75
	ex = s.ex * {hall = .74, temple = .9, arena = .84}.get(id, 1.0)
	env.tonemap_exposure = ex * .68
	env.ssao_enabled = hq and RenderingServer.get_current_rendering_method() == "forward_plus"
	env.ssao_radius = 3.0
	env.ssao_intensity = 2.2
	env.ssao_light_affect = .15
	env.ssil_enabled = env.ssao_enabled
	env.ssil_radius = 6.0
	env.ssil_intensity = .8
	# lights arrive in three.js units, where a surface shows light divided by pi
	key.light_color = Color(s.key[0])
	key.light_energy = s.key[1] / PI * {arena = 1.3, bloom = 1.18, karst = 1.22, court = 1.15, temple = 1.15, patio = 1.12, mali = 1.15, snow = .9, moor = 1.18, plain = 1.12, nile = 1.12}.get(id, 1.0)
	key.look_at_from_position(v.call(s.key[2]), Vector3.ZERO)
	rim.light_color = Color(s.rim[0])
	rim.light_energy = s.rim[1] * .66 / PI * {arena = .5}.get(id, 1.0)
	rim.look_at_from_position(v.call(s.rim[2]), Vector3.ZERO)
	pt.visible = s.get("pt") != null
	if pt.visible:
		pt.light_color = Color(s.pt[0])
		pt.light_energy = s.pt[1] * .05
		pt.omni_range = 60
		pt.position = v.call(s.pt[2])
	fires = K.get("fire", [])
	env.adjustment_saturation = K.get("sat", 1.06)
	env.adjustment_color_correction = null
	if K:
		ex *= K.ex
		env.fog_light_color = Color(K.fog)
		var gr := Gradient.new()
		gr.set_color(0, K.a * .5)
		gr.set_color(1, K.b)
		var gt := GradientTexture1D.new()
		gt.gradient = gr
		env.adjustment_color_correction = gt
		env.tonemap_exposure = ex * .68
		for q in K.get("far", []):
			var o: Node3D = load("res://fxm/%s.scn" % q[0]).instantiate()
			var mt: ShaderMaterial = o.material_override.duplicate()
			o.material_override = mt
			mt.set_shader_parameter("fr", float(q[5]))
			mt.set_shader_parameter("rim", Vector3.ZERO)
			mt.set_shader_parameter("ghost", 0.0)
			mt.set_shader_parameter("born", 1.0)
			scene.add_child(o)
			o.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(q[4])).scaled(Vector3.ONE * q[3]), Vector3(q[1], 0, q[2]) - scene.position)
	id = i + look
	crowd = scene.find_children("*", "MultiMeshInstance3D", true, false).filter(func(q): return q.is_in_group("crowd"))
	for c in crowd:
		# the stage files hold simple stand-ins. swap in pictures of real people
		var mt: ShaderMaterial = c.material_override.duplicate()
		var w: String = "tgksr"[int(mt.get_shader_parameter("uW"))]
		mt.shader = load("res://shaders/ppl.gdshader")
		mt.set_shader_parameter("map", load("res://ppl/%s.webp" % w))
		mt.set_shader_parameter("mk", load("res://ppl/%sm.jpg" % w))
		c.material_override = mt
		if quad == null:
			quad = QuadMesh.new()
			quad.size = Vector2(6.9, 13.8)
			quad.center_offset = Vector3(0, 13.8 / 2 - 3.9, 0)
		c.multimesh.mesh = quad
var quad: QuadMesh
func tick(want: float):
	if crowd.size():
		cheer += (want - cheer) * (.09 if want > cheer else .03)
		for c in crowd: c.material_override.set_shader_parameter("uCh", cheer)
	fxl.light_energy *= .7
