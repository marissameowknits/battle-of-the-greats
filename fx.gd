class_name Fx extends Node3D
# projectiles, sparks, dust, lightning and weapon trails
const U := 12.4
const BIG := {lava = 2.2, note = 1.7, apple = 3.2, chair = 2.3, gavl = 2.3, bag = 2.2}
const SMALL := {reel = .5}
class Dots extends MultiMeshInstance3D:
	var k := 0
	var n := 0
	func _init(sh: String, c: int):
		n = c
		multimesh = MultiMesh.new()
		multimesh.transform_format = MultiMesh.TRANSFORM_3D
		multimesh.use_colors = true
		multimesh.mesh = QuadMesh.new()
		multimesh.instance_count = c
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % sh)
		material_override = m
		custom_aabb = AABB(Vector3(-200, -50, -100), Vector3(500, 200, 200))
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	func dot(p: Vector3, s: float, c: Color, a: float):
		if k >= n: return
		multimesh.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3(s, s, s)), p))
		c.a = a
		multimesh.set_instance_color(k, c)
		k += 1
	func done():
		multimesh.visible_instance_count = k
		k = 0
var hot := Dots.new("dots", 500)
var smk := Dots.new("smoke", 400)
var im := ImmediateMesh.new()
var live := {}
var pool := {}
var tr := [[], [], [], [], []]
func _init():
	add_child(hot)
	add_child(smk)
	var mi := MeshInstance3D.new()
	mi.mesh = im
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/trail.gdshader")
	mi.material_override = m
	mi.custom_aabb = hot.custom_aabb
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	setup()
func model(k: String) -> Node3D:
	if pool.has(k) and pool[k].size(): return pool[k].pop_back()
	if k in ["wbox", "wkeg"]: return prop(k)
	if k in ["flood", "sea", "tornado", "slash", "wave"]: return made(k)
	if k == "glow": return orb()
	if k in ["bolt", "column", "flame"]: return Node3D.new()
	var p := "res://fxm/%s.scn" % k
	if not ResourceLoader.exists(p): p = "res://fxm/ball.scn"
	return load(p).instantiate()
# a wooden crate and a powder barrel to smash
var wood: StandardMaterial3D
func prop(k: String) -> Node3D:
	var o := Node3D.new()
	o.set_meta("F", 0)
	if wood == null:
		wood = StandardMaterial3D.new()
		var n := FastNoiseLite.new()
		n.seed = 4
		n.frequency = .02
		var im_ := Image.create(256, 256, false, Image.FORMAT_RGB8)
		for y in 256:
			for x in 256:
				var g := .74 + .22 * n.get_noise_2d(x * .5, y * 7.0) + .1 * n.get_noise_2d(x * 3.0, y * 30.0)
				if y % 64 < 3: g *= .3
				im_.set_pixel(x, y, Color(g * .62, g * .42, g * .25))
		im_.generate_mipmaps()
		wood.albedo_texture = ImageTexture.create_from_image(im_)
		wood.roughness = .8
	var add := func(m: Mesh, p: Vector3, c: Color, r := Vector3.ZERO, metal := false):
		var i := MeshInstance3D.new()
		i.mesh = m
		i.position = p
		i.rotation = r
		var t: StandardMaterial3D = wood.duplicate()
		t.albedo_color = c
		if metal:
			t.albedo_texture = null
			t.metallic = .7
			t.roughness = .45
		i.material_override = t
		o.add_child(i)
	if k == "wbox":
		var b := BoxMesh.new()
		b.size = Vector3(4.6, 4.6, 4.6)
		add.call(b, Vector3(0, .6, 0), Color(.92, .9, .86))
		for a in [-1, 1]:
			for d in [-1, 1]:
				for q in 3:
					var e := BoxMesh.new()
					e.size = [Vector3(5.1, .62, .62), Vector3(.62, 5.1, .62), Vector3(.62, .62, 5.1)][q]
					add.call(e, Vector3(0, .6, 0) + [Vector3(0, a, d), Vector3(a, 0, d), Vector3(a, d, 0)][q] * 2.24, Color(.7, .64, .58))
		var x := BoxMesh.new()
		x.size = Vector3(5.6, .55, .3)
		add.call(x, Vector3(0, .6, 2.4), Color(.72, .66, .6), Vector3(0, 0, PI / 4))
		o.rotation.y = .3
	else:
		var y0 := -1.6
		var R := [1.55, 1.95, 2.1, 1.95, 1.55]
		for i in 4:
			var c := CylinderMesh.new()
			c.bottom_radius = R[i]
			c.top_radius = R[i + 1]
			c.height = 1.4
			c.cap_top = i == 3
			add.call(c, Vector3(0, y0 + .7 + i * 1.4, 0), Color(1.1, .5, .38))
		for q in [[.35, 1.72], [1.75, 2.05], [3.85, 2.05], [5.25, 1.72]]:
			var c := CylinderMesh.new()
			c.top_radius = q[1]
			c.bottom_radius = q[1]
			c.height = .34
			add.call(c, Vector3(0, y0 + q[0], 0), Color(.2, .19, .2), Vector3.ZERO, true)
	return o
# ---------- figures of the Supers ----------
# g: stands on the ground. z: how far back, one number per rank. cy: ticks for one stride or turn. t: dust, water, steam...
const KD := {
	saturn = {z = [-2.0]}, lander = {z = [-2.5]}, chair = {z = [0.0], spin = .09}, gavl = {z = [0.0], spin = .1}, lace = {z = [0.0], spin = .22}, bag = {z = [0.0], spin = .05}, wall = {z = [0.0], spin = .03}, missile = {z = [0.0]}, medl = {z = [0.0], spin = .08},
	galley = {g = 1, z = [0.0], cy = 100}, spain = {g = 1, z = [0.0], cy = 90}, france = {g = 1, z = [0.0], cy = 90}, racer0 = {g = 1, z = [0.0], cy = 30, hoof = 2}, racer1 = {g = 1, z = [0.0], cy = 30, hoof = 2}, racer2 = {g = 1, z = [0.0], cy = 30, hoof = 2}, watch = {g = 1, z = [0.0], cy = 54}, key = {z = [0.0]}, ped = {g = 1, z = [0.0]},
	reel = {g = 1, z = [-1.5], cy = 44}, sat = {z = [-10.0]}, tankm = {g = 1, z = [-8.5], cy = 30}, corgi = {g = 1, z = [-1.5, -5.5], cy = 20, hoof = 1}, bull = {g = 1, z = [-5.0, -13.0], cy = 31, hoof = 1}, agent = {g = 1, z = [-3.6, -8.4, -13.4], cy = 30},
	foot = {z = [0.0], spin = .2}, mrock = {z = [0.0], spin = .04}, hamm = {z = [0.0], spin = .24}, hat = {z = [0.0]}, jelly = {z = [0.0], spin = .1}, bball = {z = [0.0], spin = .3}, gbook = {z = [0.0], spin = .16},
	legion = {g = 1, z = [-3.6, -8.4, -13.4], cy = 30}, guard = {g = 1, z = [-3.6, -8.4, -13.4], cy = 30}, phalanx = {g = 1, z = [-3.6, -7.6, -11.8], cy = 26},
	horse = {g = 1, z = [-5.0, -13.0], cy = 31, hoof = 1}, stallion = {g = 1, z = [-5.0, -13.0], cy = 30, hoof = 1}, moose = {g = 1, z = [-5.0, -13.0], cy = 32, hoof = 1}, camel = {g = 1, z = [-5.4], cy = 36, hoof = 1},
	elephant = {g = 1, z = [-7.0], cy = 40, hoof = 2}, bronze = {g = 1, z = [-6.0], cy = 40, hoof = 2}, chariot = {g = 1, z = [-7.5], cy = 32, hoof = 2}, chariote = {g = 1, z = [-7.5], cy = 32, hoof = 2},
	ship = {g = 1, sc = 1.55, z = [-15.0], cy = 90, sea = 1}, fireship = {g = 1, sc = 1.55, z = [-15.0], cy = 90, sea = 1}, boat = {g = 1, z = [-6.5], cy = 52, sea = .55, sc = 1.1},
	train = {g = 1, sc = 1.2, z = [-8.5], cy = 32}, late = {g = 1, sc = 1.2, z = [-8.5], cy = 32}, tank = {g = 1, z = [-8.5], cy = 32}, gear = {g = 1, z = [-1.5], cy = 48}, plane = {z = [-9.0], cy = 9},
	swallow = {z = [0.0], cy = 13}, book = {z = [0.0], cy = 26, spin = .02}, apple = {z = [0.0], spin = .11}, ball = {z = [0.0], spin = .16}, lava = {z = [0.0], spin = .09}, rain = {z = [0.0], fly = 1}, plinth = {z = [0.0], spin = .02}, icicle = {z = [0.0]}, note = {z = [0.0], sway = 1},
	coin = {z = [0.0], turn = .12}, marb = {z = [0.0], turn = .05}, hurdle = {g = 1, sc = 1.3, z = [0.0]}, roller = {g = 1, z = [-1.0], roll = 1}, steed = {g = 1, z = [0.0], cy = 31, hoof = 1},
	libtree = {g = 1, z = [-1.5], grow = 16}, flora = {g = 1, z = [-1.2], grow = 11}, crack = {g = 1, z = [-1.0], grow = 6}}
const EDGE := {ship = Color(.4, 2.6, 2.2), boat = Color(1, 1.8, 3), train = Color(.8, 1.8, 3.4), stallion = Color(1, 2, 3), horse = Color(1.6, 1.9, 2.6), guard = Color(3, 1.9, .5), moose = Color(2.6, 1.5, .6), gear = Color(3, 2, .7), libtree = Color(1, 2.6, .7), flora = Color(3, .8, 1.6), icicle = Color(.8, 2, 3)}
const TINT := {bull = [Color(1, 1, 1), Color(.8, .62, .5), Color(.5, .45, .42), Color(1.05, .9, .8)], corgi = [Color(1, 1, 1), Color(.85, .8, .8), Color(1.1, 1.05, .95)], stallion = [Color(1, 1, 1), Color(.42, .2, .1), Color(.12, .11, .12)], horse = [Color(1, 1, 1), Color(.7, .68, .7), Color(1.12, 1.05, .95), Color(.85, .8, .8)], camel = [Color(1, 1, 1), Color(.85, .78, .72), Color(1.08, 1.04, .96)], moose = [Color(1, 1, 1), Color(1.25, 1.12, 1)]}
class Pt extends RefCounted:
	var k := 0
	var p: Vector3
	var v: Vector3
	var s := 1.0
	var gr := 0.0
	var l := 0.0
	var L := 1.0
	var c: Color
	var h := 0.0
	var r := 0.0
	var w := 0.0
	var pic := 0
	var g := 0.0
	var dr := 1.0
	var ax: Vector3
class Many extends MultiMeshInstance3D:
	var k := 0
	var n := 0
	func _init(mesh: Mesh, sh: String, c: int, custom: bool):
		n = c
		multimesh = MultiMesh.new()
		multimesh.transform_format = MultiMesh.TRANSFORM_3D
		multimesh.use_colors = true
		multimesh.use_custom_data = custom
		multimesh.mesh = mesh
		multimesh.instance_count = c
		multimesh.visible_instance_count = 0
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % sh)
		material_override = m
		custom_aabb = AABB(Vector3(-300, -50, -100), Vector3(700, 300, 200))
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	func done():
		multimesh.visible_instance_count = k
		k = 0
static func rock() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rn := RandomNumberGenerator.new()
	rn.seed = 5
	var v := []
	for i in 6: v.append(([Vector3.UP, Vector3.DOWN, Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK][i] as Vector3) * rn.randf_range(.38, .6) + Vector3(rn.randf_range(-.14, .14), rn.randf_range(-.14, .14), rn.randf_range(-.14, .14)))
	for y in [0, 1]:
		for q in [[2, 4], [4, 3], [3, 5], [5, 2]]:
			var t := [v[y], v[q[0]], v[q[1]]]
			var n: Vector3 = (t[1] - t[0]).cross(t[2] - t[0]).normalized()
			if n.dot(t[0] + t[1] + t[2]) < 0:
				n = -n
			else: t = [t[0], t[2], t[1]]
			for x in t:
				st.set_normal(n)
				st.set_color(Color.WHITE)
				st.add_vertex(x)
	return st.commit()
var puff := Many.new(QuadMesh.new(), "puff", 520, true)
var chip := Many.new(rock(), "chip", 260, false)
var slip := Many.new(QuadMesh.new(), "chip", 260, false)
var pt: Array[Pt] = []
var fade := []
var lamp := OmniLight3D.new()
var gone := 0.0
func setup():
	puff.material_override.set_shader_parameter("tex", load("res://sup/puff.png"))
	slip.material_override.set_shader_parameter("thin", 1.0)
	chip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	puff.sorting_offset = 4
	for o in [chip, slip, puff, lamp]: add_child(o)
	lamp.omni_range = 60
	lamp.omni_attenuation = 1.1
	lamp.light_energy = 0
static func rv(a: float, b: float) -> float: return randf_range(a, b)
func add(k: int, p: Vector3, v: Vector3, s: float, gr: float, l: float, c: Color, h := 0.0, g := 0.0, dr := .96) -> void:
	if pt.size() > (900 if Arena.hq else 330): return
	var q := Pt.new()
	q.k = k
	q.p = p
	q.v = v
	q.s = s
	q.gr = gr
	q.l = l
	q.L = l
	q.c = c
	q.h = h
	q.g = g
	q.dr = dr
	q.r = randf() * TAU
	q.w = randf_range(-.03, .03) if k == 0 else randf_range(-.3, .3)
	q.pic = randi() % 4
	q.ax = Vector3(randf() - .5, randf() - .5, randf() - .5).normalized()
	pt.append(q)
func smoke(p: Vector3, v: Vector3, s: float, l: float, c: Color, h := 0.0): add(0, p, v, s, s * .03, l, c, h, 0.0, .95)
func ember(p: Vector3, v: Vector3, l: float, c := Color(4, 1.8, .5)): add(3, p, v, .5, 0, l, c, 0, .012, .97)
func flash(p: Vector3, c: Color, e: float):
	lamp.position = p + Vector3(0, 2, 6)
	lamp.light_color = c
	lamp.light_energy = e
# things breaking, bursting and landing
func boom(p: Vector3, s: float, G):
	for i in 11: smoke(p + Vector3(rv(-1, 1), rv(0, 1), rv(-1, 1)) * s, Vector3(rv(-.3, .3), rv(.08, .5), rv(-.15, .15)) * s, rv(3.4, 5.6) * s, rv(20, 36), Color(.12, .105, .1, .95), rv(.85, 1.25))
	for i in 9: smoke(p + Vector3(rv(-2, 2), rv(0, 2), rv(-2, 1)) * s, Vector3(rv(-.2, .2), rv(.1, .34), 0) * s, rv(4.5, 7) * s, rv(44, 78), Color(.2, .185, .175, .6), rv(.1, .4))
	for i in 7: smoke(p + Vector3(0, .4, rv(-1, 2)), Vector3(rv(.5, 1) * (1 if i % 2 else -1), .03, rv(-.1, .1)) * s, 3.2 * s, rv(24, 40), Color(.42, .37, .31, .55))
	for i in 13: add(1, p + Vector3(rv(-1, 1), .4, rv(-1, 1)), Vector3(rv(-.6, .6), rv(.35, 1.2), rv(-.25, .4)) * sqrt(s), rv(.4, 1.25) * s, 0, rv(46, 80), Color(.14, .115, .095, .1), 0, .05, .99)
	for i in 18: ember(p, Vector3(rv(-1, 1), rv(.1, 1.3), rv(-.3, .3)) * s, rv(14, 34))
	hot.dot(p, 26 * s, Color(4, 2, .8), 1)
	flash(p, Color(1, .6, .25), 9 * s)
	if G and p.y < 5: G.rings.append([p.x, 0.0, 1.1 * s, Color(1, .6, .3)])
func rubble(p: Vector3, n: int, s: float, c: Color, up := 1.0, shine := .1):
	for i in n:
		var q := c * rv(.6, 1.35)
		q.a = shine
		add(1, p + Vector3(rv(-1.4, 1.4), rv(-.4, 1.4), rv(-1, 1)) * s, Vector3(rv(-.5, .5), rv(.15, .9) * up, rv(-.2, .4)), rv(.35, 1.2) * s, 0, rv(40, 76), q, 0, .05, .99)
func slips(p: Vector3, n: int, s: float, cs: Array, up := .4, l := 90.0):
	for i in n:
		var c: Color = cs[randi() % cs.size()]
		add(2, p + Vector3(rv(-2, 2), rv(-1, 2), rv(-1.5, 1.5)), Vector3(rv(-.5, .5), rv(.02, up), rv(-.2, .3)), rv(.7, 1.3) * s, 0, rv(.6, 1) * l, c, 0, .008, .955)
func poof(p: Vector3, n: int, s: float, c: Color, sp := .3):
	for i in n: smoke(p + Vector3(rv(-1.5, 1.5), rv(-.5, 1.2), rv(-1.5, 1.5)) * s * .5, Vector3(rv(-1, 1) * sp, rv(.02, .5) * sp, rv(-.5, .5) * sp), rv(2.4, 4.4) * s, rv(26, 50), c)
func spray(p: Vector3, n: int, s: float, v := Vector3.ZERO):
	for i in n: smoke(p + Vector3(rv(-1, 1), rv(-.5, .5), rv(-1.5, 1.5)) * s, v + Vector3(rv(-.2, .2), rv(.1, .5), rv(-.1, .1)) * s, rv(1.2, 2.8) * s, rv(14, 28), Color(.78, .86, .9, .3))
	for i in n: add(3, p + Vector3(rv(-1, 1), 0, rv(-1.5, 1.5)) * s, v + Vector3(rv(-.4, .4), rv(.2, .9), rv(-.1, .3)) * s, .34, 0, rv(10, 22), Color(.35, .45, .5), 0, .045, .985)
func ended(k: String, p: Vector3, e: Dictionary, G):
	if p.x < G.CM.x - 60 or p.x > G.CM.x + 60: return
	var fl: Color = Color(G.D.floor[G.stage][1]).darkened(.25)
	fl.a = .55
	match k:
		"ball", "keg", "wkeg":
			boom(Vector3(p.x, maxf(p.y, .6), 0), 1.0 if e.sup or k == "keg" else .7, G)
		"lava":
			boom(Vector3(p.x, maxf(p.y, .6), 0), 1.5 if e.big else .8, G)
			for i in 10: add(1, p, Vector3(rv(-.6, .6), rv(.3, 1.1), rv(-.2, .3)), rv(.4, .9), 0, 60, Color(2.6, .7, .12, .2), 0, .05, .99)
		"icicle":
			rubble(p, 13, .75, Color(.5, .72, .86), 1, .95)
			poof(Vector3(p.x, .8, .4), 5, 1.1, Color(.82, .92, 1, .4), .28)
			for i in 8: ember(p, Vector3(rv(-.6, .6), rv(.1, .9), rv(-.2, .3)), 20, Color(.8, 1.6, 2.4))
		"book":
			slips(p, 16, 1.5, [Color(.8, .74, .6, .1), Color(.72, .65, .5, .1)], .6)
			poof(Vector3(p.x, .7, .4), 4, 1, Color(.6, .54, .44, .5))
		"apple":
			rubble(p, 14 if e.big else 7, 1.1 if e.big else .5, Color(.62, .5, .25), .9, .5)
			rubble(p, 8 if e.big else 4, 1.0 if e.big else .5, Color(.5, .02, .02), .9, .7)
			poof(Vector3(p.x, .7, .4), 9 if e.big else 3, 2.0 if e.big else .9, fl)
			if e.big: G.rings.append([p.x, 0.0, 1.8, Color(1, .8, .5)])
		"missile": boom(Vector3(p.x, maxf(p.y, .6), 0), 1.15, G)
		"lander":
			poof(Vector3(p.x, 1, .4), 26, 3.2, fl, .9)
			rubble(Vector3(p.x, .5, 0), 16, .8, fl)
			G.rings.append([p.x, 0.0, 2.6, Color(1, .85, .6)])
		"chair", "gavl", "lace", "bag", "medl", "foot", "hat", "bball", "hamm":
			for i in (16 if e.big else 5): ember(p, Vector3(rv(-.6, .6), rv(.1, .7), rv(-.2, .3)), 16, Color(2.6, 2.2, 1.4))
			poof(Vector3(p.x, .7, .4), 10 if e.big else 3, 2.0 if e.big else .8, fl)
			if e.big:
				rubble(Vector3(p.x, .4, 0), 10, .8, fl)
				G.rings.append([p.x, 0.0, 1.9, Color(1, .85, .5)])
		"gbook": slips(p, 9, 1, [Color(.05, .3, .1, .1), Color(.8, .74, .6, .1)], .5)
		"jelly": for i in 14: rubble(p, 1, .35, [Color(.9, .05, .05), Color(.1, .6, .1), Color(.95, .65, .05), Color(.7, .1, .6), Color(.05, .35, .8)][i % 5], 1, .8)
		"mrock":
			rubble(p, 12, .7, Color(.4, .39, .38))
			poof(Vector3(p.x, .7, .4), 5, 1.1, Color(.5, .49, .48, .5))
		"wall":
			rubble(p, 24, 1.5, Color(.6, .58, .54), 1, .1)
			rubble(p, 8, 1, [Color(.8, .1, .12), Color(.1, .3, .8), Color(.9, .7, .1)][randi() % 3])
			poof(Vector3(p.x, .8, .4), 11, 2.2, Color(.66, .64, .6, .6), .45)
			G.rings.append([p.x, 0.0, 1.4, Color(.85, .8, .7)])
		"plinth":
			rubble(p, 20, 1.3, Color(.62, .58, .52), 1, .4)
			poof(Vector3(p.x, .8, .4), 9, 1.8, Color(.66, .62, .56, .6), .4)
			G.rings.append([p.x, 0.0, 1.3, Color(.8, .75, .65)])
		"rain":
			poof(Vector3(p.x, maxf(.4, p.y), .4), 2, .7, fl)
			if e.o.d.id == "joan":
				for i in 5: smoke(p + Vector3(rv(-.6, .6), rv(0, 1), .4), Vector3(rv(-.05, .05), rv(.08, .24), 0), rv(1.4, 2.4), rv(14, 24), Color(.1, .09, .09, .7), 1.05)
				for i in 5: ember(p, Vector3(rv(-.5, .5), rv(.1, .6), 0), 18)
			else: rubble(p, 4, .4, fl, .7)
		"note":
			for i in (26 if e.big else 9): ember(p, Vector3(rv(-1, 1), rv(-.1, 1), rv(-.3, .3)) * (1.1 if e.big else .7), rv(14, 34), Color(3.4, 2.2, .6))
			if e.big:
				G.rings.append([p.x, 0.0, 2.0, Color(1, .8, .4)])
				G.rings.append([p.x, .18, 1.5, Color(1, .6, .2)])
				poof(Vector3(p.x, .7, .4), 8, 1.8, fl, .5)
				rubble(Vector3(p.x, .3, 0), 10, .8, fl)
				flash(p, Color(1, .8, .4), 8)
		"swallow": slips(p, 5, .55, [Color(.03, .05, .16, .5), Color(.75, .7, .62, .1)], .25)
		"slash": slips(p, 5, .5, [Color(.95, .55, .68, .1), Color(1, .78, .84, .1)], .3)
		"wave": slips(p, 5, 1.1, [Color(.82, .78, .66, .1)], .4)
		"crate", "wbox", "axe", "cleaver", "obelisk", "shard": rubble(p, 9, .6, Color(.3, .19, .1) if k in ["crate", "wbox"] else Color(.5, .46, .4))
func ghosts(moved: bool, tm: float):
	for q in fade.duplicate():
		if moved: q[2] -= 1
		for o in q[0]:
			if moved: o.position += q[3]
			o.material_override.set_shader_parameter("born" if o.has_meta("sup") else "up", clampf(q[2] / 20.0, 0, 1))
			o.material_override.set_shader_parameter("tm", tm)
		if q[2] <= 0:
			for o in q[0]: stash(o, q[1])
			fade.erase(q)
func stash(o: Node3D, k: String):
	remove_child(o)
	if not pool.has(k): pool[k] = []
	pool[k].append(o)
func clear():
	for id in live.keys():
		for o in live[id][0]: stash(o, live[id][1])
		if live[id][5]: stash(live[id][5], "sea")
	for q in fade:
		for o in q[0]: stash(o, q[1])
	live.clear()
	fade.clear()
	pt.clear()
	lamp.light_energy = 0
func drop(id):
	var q: Array = live[id]
	var soft: bool = q[0][0].has_meta("sup") and (KD.get(q[1], {}).has("g") or q[1] == "plane") or q[1] in ["flood", "sea", "tornado"]
	if soft:
		fade.append([q[0], q[1], 20.0, q[2]])
		if q.size() > 5 and q[5]: fade.append([[q[5]], "sea", 20.0, q[2]])
	else:
		for o in q[0]: stash(o, q[1])
	live.erase(id)
func made(k: String) -> Node3D:
	var mi := MeshInstance3D.new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx: int = {flood = 96, sea = 84, tornado = 44, slash = 40, wave = 40}[k]
	var ny: int = {flood = 48, sea = 40, tornado = 30, slash = 8, wave = 8}[k]
	if not Arena.hq and k in ["flood", "sea"]:
		nx = nx * 2 / 3
		ny = ny * 2 / 3
	for i in nx + 1:
		for j in ny + 1:
			var u := Vector2(i / float(nx), j / float(ny))
			var p := Vector3(u.x, u.y, 0)
			if k in ["slash", "wave"]:
				var a := (u.x - .5) * (2.5 if k == "wave" else 2.9)
				var R := 7.4 if k == "wave" else 6.2
				var w := (3.4 if k == "wave" else 1.9) * pow(cos(a * (1.2 if k == "wave" else 1.05)), .8) if absf(a) < 1.3 else .0
				var r := R - w * (1 - u.y)
				p = Vector3(cos(a) * r - R * .82, sin(a) * r * 1.05, sin(a * 2) * .3)
			st.set_uv(u)
			st.set_normal(Vector3.UP)
			st.add_vertex(p)
	for i in nx:
		for j in ny:
			var a := i * (ny + 1) + j
			for q in [a, a + 1, a + ny + 2, a, a + ny + 2, a + ny + 1]: st.add_index(q)
	mi.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % {flood = "sea", sea = "sea", tornado = "twist", slash = "arc", wave = "arc"}[k])
	if k == "sea": m.set_shader_parameter("mode", 1.0)
	if k == "slash":
		m.set_shader_parameter("ca", Color(1, .85, .95))
		m.set_shader_parameter("cb", Color(1, .35, .62))
	if k == "wave":
		m.set_shader_parameter("ca", Color(1, .93, .75))
		m.set_shader_parameter("cb", Color(1, .55, .16))
		m.set_shader_parameter("rib", 1.0)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-40, -4, -20), Vector3(80, 45, 40))
	return mi
func orb() -> Node3D:
	var mi := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 1
	s.height = 2
	s.radial_segments = 40
	s.rings = 24
	mi.mesh = s
	mi.material_override = ShaderMaterial.new()
	mi.material_override.shader = load("res://shaders/orb.gdshader")
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi
# load what two fighters will call, before the bell
func warm(kinds: Array):
	for k in kinds:
		if not pool.get(k, []).size() and not (k in ["bolt", "column", "flame"]): stash_new(model(k), k)
func warm_for(G, ids: Array):
	var ks := {}
	for id in ids:
		for e in G.supers(id, 1, 0, 0): ks[e.get("m", e.k)] = 1
		if G.D.sp.has(id): ks[G.D.sp[id].k] = 1
	for k in ks:
		warm([k])
		if KD.get(k, {}).has("sea"): warm(["sea"])
func stash_new(o: Node3D, k: String):
	if not pool.has(k): pool[k] = []
	pool[k].append(o)
# smoke, spray and dust while a thing moves
func trail(e: Dictionary, k: String, x: float, y: float, z: float, G):
	var f := float(e.f)
	var fl: Color = Color(G.D.floor[G.stage][1]).darkened(.2)
	fl.a = .42
	var D: Dictionary = KD.get(k, {})
	var a: int = e.age
	var sc: float = D.get("sc", 1.0)
	match k:
		"saturn":
			for i in 3: smoke(Vector3(x + rv(-1.2, 1.2), y - 1.5, z + rv(-1, 1)), Vector3(rv(-.1, .1), rv(-.9, -.5), 0), rv(2.4, 3.6), rv(12, 22), Color(.12, .1, .09, .9), rv(1.2, 1.6))
			smoke(Vector3(x + rv(-2, 2), maxf(1, y - 6), z + 1), Vector3(rv(-.6, .6), rv(-.1, .1), rv(0, .3)), rv(3, 6), rv(40, 70), Color(.7, .68, .66, .5), .12)
			ember(Vector3(x, maxf(.5, y - 3), z), Vector3(rv(-.5, .5), rv(-.6, 0), rv(0, .3)), 20)
			hot.dot(Vector3(x, y - 1, z), 14, Color(3, 1.6, .7), .9)
		"lander":
			smoke(Vector3(x + rv(-.6, .6), y - 1, z), Vector3(rv(-.05, .05), -.6, 0), 2, 14, Color(.5, .45, .4, .35), .7)
			if y < 9: poof(Vector3(x + rv(-5, 5), .6, 1), 1, 1.6, fl, .8)
		"missile":
			smoke(Vector3(x, y + 4, .1), Vector3(0, .05, 0), 1.9, 24, Color(.3, .29, .28, .6), .8)
			ember(Vector3(x, y + 4, 0), Vector3(rv(-.15, .15), rv(.1, .3), 0), 10)
		"tankm":
			if a % 2 == 0: smoke(Vector3(x - f * rv(8, 12), 2, z + rv(3, 7)), Vector3(-f * .15, .06, .05), rv(2, 3.6), rv(24, 44), fl)
			if a % 26 == 8:
				for i in 5: smoke(Vector3(x + f * 17, 8.4, z), Vector3(f * rv(.2, .7), rv(0, .1), 0), rv(2, 3), rv(14, 30), Color(.4, .38, .35, .7), 1.4 if i < 2 else 0.0)
				flash(Vector3(x + f * 17, 8.4, 0), Color(1, .7, .3), 5)
		"legion", "guard", "phalanx", "agent":
			if a % 3 == 0: smoke(Vector3(x + rv(-3, 3), .6, rv(-12, 0)), Vector3(f * .1, .05, 0), rv(2, 3.6), rv(22, 40), fl)
		"ship", "fireship", "boat":
			var L := 12.0 if k != "boat" else 25.0 * .9
			var s := 1.0 if k != "boat" else .8
			spray(Vector3(x + f * (L if k == "boat" else 11.5 * sc), 1.6, z + rv(-2, 4)), 2, 1.5 * s, Vector3(f * .35, .15, 0))
			if a % 2 == 0: spray(Vector3(x + f * rv(-12, 10) * sc, 1.0, z + 4), 1, 1.2 * s, Vector3(-f * .1, .05, 0))
			if k == "fireship":
				for i in 3:
					var m: float = [6.5, -.4, -7.0][i] * sc
					smoke(Vector3(x + f * m + rv(-2, 2), rv(5, 18) * sc, z + rv(-1.5, 2.5)), Vector3(f * .35, rv(.16, .4), 0), rv(4, 7.4), rv(16, 28), Color(.08, .07, .065, .9), rv(.95, 1.3))
				if a % 2 == 0: smoke(Vector3(x + f * rv(-8, 5), 20, z), Vector3(f * .3, .3, 0), 7, 60, Color(.07, .065, .06, .6), .2)
				ember(Vector3(x + f * rv(-8, 6), rv(6, 20), z + 2), Vector3(f * rv(.1, .5), rv(.1, .5), rv(0, .2)), 40)
		"train", "late":
			smoke(Vector3(x + f * 18.6 * sc, 19.2 * sc, z), Vector3(f * .3, rv(.4, .62), rv(-.05, .05)), 3.6, rv(50, 80), Color(.55, .56, .6, .75) if a % 3 else Color(.2, .2, .22, .75), .12)
			if a % 2 == 0: smoke(Vector3(x + f * rv(12, 19), 2.4, z + 5), Vector3(-f * .1, .06, .22), 2.4, 30, Color(.85, .88, .92, .5))
			ember(Vector3(x + f * rv(-6, 6), .5, z + 4), Vector3(-f * rv(.2, .6), rv(.1, .4), .1), 16)
			hot.dot(Vector3(x + f * 23.6 * sc, 13.4 * sc, z), 9, Color(1.5, 1.2, .7), .8)
		"tornado":
			for i in 2: smoke(Vector3(x + rv(-5, 5), rv(.3, 2), rv(-4, 3)), Vector3(rv(-.5, .5), rv(.1, .4), rv(-.2, .2)), rv(3, 6), rv(20, 36), Color(.5, .42, .32, .55))
			if a % 2 == 0: slips(Vector3(x, rv(2, 18), 0), 1, 1.0, [Color(.8, .74, .6, .1), Color(.25, .2, .1, .1)], .5, 40)
			for i in 9:
				var h := fmod(i * .137 + a * .012 * (1 + i % 3 * .3), 1.0)
				var w := i * 2.1 + a * (.42 - .16 * h)
				var R := 2.2 + pow(h, 1.5) * 9
				one(chip, Transform3D(Basis(Vector3(.4, .7, .5).normalized(), w * 2).scaled(Vector3.ONE * (.5 + i % 4 * .33)), Vector3(x + cos(w) * R, h * 27 + .5, sin(w) * R * .8)), Color(.2, .15, .1, .1))
		"flood":
			for i in 2: spray(Vector3(x + f * rv(1, 4), rv(9, 12), rv(-10, 9)), 1, 1.35, Vector3(f * rv(.3, .8), rv(.1, .4), 0))
			spray(Vector3(x + f * rv(4, 7), .8, rv(-9, 10)), 1, 1.5, Vector3(f * .5, .1, 0))
		"flame":
			for i in 3: smoke(Vector3(x + rv(-2.4, 2.4), rv(0, 9), rv(-1.5, 1.5)), Vector3(rv(-.05, .05), rv(.4, .9), 0), rv(2.6, 5), rv(12, 22), Color(.08, .07, .065, .95), rv(1.0, 1.4))
			if a % 2 == 0: smoke(Vector3(x + rv(-2, 2), rv(13, 18), 0), Vector3(rv(-.1, .1), .4, 0), 5, 50, Color(.1, .09, .085, .55), .15)
			ember(Vector3(x + rv(-3, 3), rv(0, 12), 1), Vector3(rv(-.2, .2), rv(.3, .9), rv(0, .2)), 30)
		"ball", "keg":
			smoke(Vector3(x, y + 1, -.3), Vector3(0, .03, 0), 1.7, 26, Color(.2, .19, .18, .5), .25)
			ember(Vector3(x, y + 2, 0), Vector3(rv(-.2, .2), rv(.1, .3), 0), 10)
		"lava":
			var s := 2.2 if e.big else 1.0
			for i in 2: smoke(Vector3(x, y + s, -.3) + Vector3(rv(-1, 1), rv(-.5, 1.5), 0) * s, Vector3(rv(-.05, .05), .1, 0), rv(2, 3.2) * s, rv(12, 22), Color(.08, .07, .07, .85), rv(.85, 1.2))
			ember(Vector3(x, y, 0), Vector3(rv(-.3, .3), rv(0, .4), 0), 26)
		"rain":
			if e.o.d.id == "joan": smoke(Vector3(x, y, .1), Vector3(0, .05, 0), 1.7, 10, Color(.08, .07, .07, .8), 1.1)
		"icicle": if a % 2 == 0: smoke(Vector3(x, y + 3, .2), Vector3(0, .05, 0), 1.9, 20, Color(.8, .9, 1, .28))
		"note":
			for i in (3 if e.big else 1): ember(Vector3(x + rv(-2, 2), y + rv(-2, 3), .3), Vector3(rv(-.1, .1), rv(.1, .3), 0), 18, Color(3, 2, .6))
		"tank":
			if a % 3 == 0: smoke(Vector3(x + rv(-8, 8), .8, z + 6), Vector3(-f * .1, .05, 0), 3, 34, fl)
			if a % 14 == 10:
				var w := rv(-.4, .4)
				for i in 6: smoke(Vector3(x + f * 12, 3.8, z + 5), Vector3(f * rv(.2, .8), rv(0, .16), rv(-.05, .2)), rv(2, 3.4), rv(18, 40), Color(.5, .48, .45, .7), .7 if i < 3 else 0.0)
				flash(Vector3(x + f * 12, 4, 0), Color(1, .7, .4), 5)
		"libtree":
			if a < 10: rubble(Vector3(x + rv(-3, 3), .3, 0), 2, .7, fl.darkened(.4), 1)
			if a % 2 == 0: slips(Vector3(x + rv(-4, 4), rv(9, 14), 0), 1, .6, [Color(.1, .26, .05, .3), Color(.2, .36, .07, .3)], .1, 60)
		"flora":
			if a < 6: rubble(Vector3(x + rv(-3, 3), .3, 0), 1, .5, fl.darkened(.4), .8)
			slips(Vector3(x + rv(-3, 3), rv(4, 12), .5), 1, .6, [Color(.95, .16, .3, .2), Color(1, .55, .08, .2), Color(.95, .3, .6, .2)], .3, 60)
		"crack":
			if a < 7:
				rubble(Vector3(x + rv(-3, 3), .5, rv(-1, 2)), 3, 1.0, Color(.2, .17, .14), 1.35)
				poof(Vector3(x + rv(-3, 3), .8, 1), 2, 1.5, fl, .35)
			if a == 1:
				G.rings.append([x, 0.0, 1.3, Color(1, .55, .25)])
				flash(Vector3(x, 2, 0), Color(1, .5, .2), 5)
			ember(Vector3(x + rv(-4, 4), .4, rv(0, 2)), Vector3(rv(-.1, .1), rv(.2, .7), 0), 22)
		"slash":
			if a % 2 == 0: slips(Vector3(x, y, .4), 1, .48, [Color(.95, .55, .68, .1), Color(1, .78, .84, .1)], .15, 60)
		"wave":
			if e.sup and a % 3 == 0: slips(Vector3(x - f * 2, y + rv(-3, 4), .4), 1, 1.05, [Color(.82, .78, .66, .1), Color(.7, .66, .55, .1)], .2, 70)
		"column":
			for i in 5: ember(Vector3(x, .5, 0), Vector3(rv(-1.1, 1.1), rv(.1, 1.2), rv(-.3, .4)), rv(8, 22), Color(1.2, 2.2, 4))
			if a == 1:
				rubble(Vector3(x, .4, 0), 7, .7, Color(.13, .12, .12), 1.1)
				poof(Vector3(x, .7, 0), 5, 1.4, Color(.3, .33, .42, .5), .35)
				G.rings.append([x, 0.0, 1.2, Color(.5, .75, 1)])
				flash(Vector3(x, 6, 0), Color(.6, .75, 1), 12)
		"glow":
			for i in 3:
				var w := randf() * TAU
				ember(Vector3(x + cos(w) * 8, y + sin(w) * 7, rv(-3, 3)), Vector3(cos(w), sin(w), 0) * rv(.1, .5), 22, Color(.9, 3.2, 1.4))
		"roller":
			for i in 2: smoke(Vector3(x + f * rv(-4, 7), .8, rv(-4, 5)), Vector3(f * rv(0, .3), rv(.05, .2), 0), rv(3, 5.4), rv(26, 44), fl)
			if a % 3 == 0: rubble(Vector3(x + 5, .4, rv(-3, 4)), 1, .8, fl.darkened(.3), .9)
		"gear":
			for i in 2: ember(Vector3(x - f * 1.5, .3, -1), Vector3(-f * rv(.2, .9), rv(.1, .6), rv(0, .2)), rv(10, 22), Color(4, 2.6, .9))
	if D.has("hoof"):
		var z0: float = D.z[-1]
		for i in int(D.hoof): if a % 2 == 0 or D.hoof > 1: smoke(Vector3(x + f * rv(-7, 6), .7, rv(z0 - 1, -2)), Vector3(f * .12, rv(.03, .1), 0), rv(2.4, 4.4), rv(26, 46), fl)
		if a % 4 == 0: rubble(Vector3(x + f * rv(-5, 5), .3, rv(z0, -2)), 1, .4, fl.darkened(.4), .7)
	if D.has("sea") and a == 1: G.rings.append([x + f * 12, 0.0, 1.6, Color(.6, .9, 1)])
func one(m: Many, t: Transform3D, c: Color):
	if m.k >= m.n: return
	m.multimesh.set_instance_transform(m.k, t)
	m.multimesh.set_instance_color(m.k, c)
	m.k += 1
func specks(moved: bool):
	if moved: lamp.light_energy *= .84
	lamp.visible = lamp.light_energy > .05
	var i := 0
	while i < pt.size():
		var q := pt[i]
		if moved:
			q.l -= 1
			q.v *= q.dr
			q.v.y -= q.g
			q.p += q.v
			q.s += q.gr
			q.r += q.w
			if q.k in [1, 2] and q.p.y < q.s * .2 and q.v.y < 0:
				q.p.y = q.s * .2
				q.v = Vector3(q.v.x * .55, -q.v.y * .32 if q.k == 1 else 0.0, q.v.z * .55)
				q.w *= .5
				if q.k == 2: q.w = 0
		if q.l <= 0:
			pt[i] = pt[-1]
			pt.pop_back()
			continue
		var u := q.l / q.L
		if q.k == 0:
			if puff.k < puff.n:
				var c := q.c
				c.a *= minf(1, u * 3.2) * minf(1, (1 - u) * 9 + .25)
				puff.multimesh.set_instance_transform(puff.k, Transform3D(Basis.from_scale(Vector3(q.s, q.s, q.s)), q.p))
				puff.multimesh.set_instance_color(puff.k, c)
				puff.multimesh.set_instance_custom_data(puff.k, Color(q.h * u * u * (1.6 - .6 * u), q.r, q.pic, (1 - u) * .55))
				puff.k += 1
		elif q.k == 3:
			var d := q.v * (1.6 if q.g > .03 else 2.4)
			var w := Vector3(-d.y, d.x, 0).normalized() * .07
			var c := q.c
			c.a = minf(1, u * 2)
			var z := c
			z.a = 0
			quad(q.p + w, q.p - w, q.p - d + w * .3, q.p - d - w * .3, c, z)
			if q.c.r > 1.5: hot.dot(q.p, .8, q.c, .5 * u)
		else:
			var s := q.s * minf(1, u * 5)
			var b := Basis(q.ax, q.r)
			one(chip if q.k == 1 else slip, Transform3D(b.scaled(Vector3(s, s, s)) if q.k == 1 else b * Basis.from_scale(Vector3(s, s * 1.35, s)), q.p), q.c)
		i += 1
	for m in [puff, chip, slip]: m.done()
func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, x: Color, y: Color):
	for q in [[a, x], [b, x], [c, y], [c, y], [b, x], [d, y]]:
		im.surface_set_color(q[1])
		im.surface_add_vertex(q[0])
func bolt(a: Vector3, b: Vector3, j: float, w: float, c: Color, n := 11):
	var p := []
	for i in n + 1:
		var k := j if i > 0 and i < n else 0.0
		p.append(a.lerp(b, float(i) / n) + Vector3(randf() - .5, randf() - .5, (randf() - .5) * .4) * k)
	for s in [[3.2, .18], [1.0, 1.0]]:
		var q: Color = c * s[1]
		q.a = 1
		for i in n:
			var d: Vector3 = (p[i + 1] - p[i])
			var x: Vector3 = Vector3(-d.y, d.x, 0).normalized() * w * s[0]
			quad(p[i] + x, p[i] - x, p[i + 1] + x, p[i + 1] - x, q, q)
func update(G, t: float, f3: Array, moved: bool):
	var seen := {}
	im.clear_surfaces()
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for v in 3:
		im.surface_set_color(Color.BLACK)
		im.surface_add_vertex(Vector3.ZERO)
	for e in G.ents + G.adv.items:
		if e.delay > 0: continue
		var k: String = e.get("m", e.k)
		seen[e.id] = 1
		var D: Dictionary = KD.get(k, {})
		var fresh := not live.has(e.id)
		if fresh:
			var os := []
			var n: int = D.z.size() if D.has("z") and not e.has("what") else (3 if k == "tornado" else 1)
			if not Arena.hq: n = mini(n, 2)
			for i in n:
				var q := model(k)
				add_child(q)
				os.append(q)
				if k == "tornado":
					q.material_override.set_shader_parameter("shell", float(i))
					q.sorting_offset = i
				if TINT.has(k):
					var c: Color = TINT[k][(e.id + i) % TINT[k].size()]
					q.material_override.set_shader_parameter("tint", Vector3(c.r, c.g, c.b))
				if q.has_meta("sup"):
					var c: Color = EDGE.get(k, Color(3, 1.7, .6))
					q.material_override.set_shader_parameter("edge", Vector3(c.r, c.g, c.b))
					q.material_override.set_shader_parameter("rim", Vector3(c.r, c.g, c.b) * (.09 if D.has("g") else .04))
					q.material_override.set_shader_parameter("ghost", 0.0)
			var sea = null
			if D.has("sea"):
				sea = model("sea")
				add_child(sea)
				sea.material_override.set_shader_parameter("dirt", 0.0)
			live[e.id] = [os, k, Vector3.ZERO, Vector3.ZERO, e, sea]
		var L: Array = live[e.id]
		var os: Array = L[0]
		var o: Node3D = os[0]
		var x: float = e.x / U
		var y: float = -e.y / U
		var s: float = BIG.get(k, 1.0) if e.big else (1.35 if k == "ball" and e.sup else SMALL.get(k, D.get("sc", 1.0)))
		var f := float(e.f)
		L[2] = Vector3(e.vx / U, 0, 0)
		L[3] = Vector3(x, y, 0)
		var born := clampf(e.age / 13.0, 0, 1) if D.has("g") and not D.has("grow") else 1.0
		if o.has_meta("sup"):
			for i in os.size():
				var q: Node3D = os[i]
				var z: float = D.z[i]
				var m: ShaderMaterial = q.material_override
				var bs := Basis(Vector3.UP, 0.0 if f > 0 else PI)
				var px := x - f * (i * 3.7 + (sin(e.id * 5.1 + i * 2.3) * 1.3 if os.size() > 1 else 0.0))
				if D.has("spin"): bs = Basis(Vector3(.25, .2, -f).normalized(), e.age * D.spin + e.id) * bs if k != "plinth" else Basis(Vector3(0, 0, 1), sin(e.id * 3.0) * .25) * Basis(Vector3.UP, e.id)
				if D.has("fly"): bs = Basis(Vector3(0, 0, 1), atan2(-e.vy, e.vx))
				if D.has("sway"): bs = Basis(Vector3(0, 0, 1), sin(e.age * .22) * .22) * Basis(Vector3.UP, sin(e.age * .13) * .5)
				if D.has("turn"): bs = Basis(Vector3.UP, e.age * D.turn + e.id)
				if D.has("roll"): bs = Basis(Vector3(0, 0, 1), -x / 8.0)
				if D.has("grow"): bs = Basis(Vector3.UP, e.id * 1.9)
				if e.get("what", "") == "mount":
					if e.has("lift"): bs = bs * Basis(Vector3(0, 0, 1), clampf(-G.f[0].vy * .02, -.28, .28))
					if k != "roller" and not k in ["train", "late"]: z = -.4
				q.transform = Transform3D(bs.scaled(Vector3(s, s, s)), Vector3(px, (8.0 if D.has("roll") else e.get("lift", 0.0) / U) if D.has("g") else y, z + (sin(e.id * 7.7) * 1.1 if D.has("g") and not D.has("sea") and not e.has("what") else 0.0)))
				if e.has("at3"): q.transform = Transform3D(Basis(Vector3.UP, e.yaw) * Basis(Vector3(0, 0, 1), e.get("roll", 0.0)).scaled(Vector3.ONE * float(e.get("sc", s))), e.at3)
				var F: int = 1 if e.get("still") else int(q.get_meta("F"))
				if F > 1: m.set_shader_parameter("fr", fmod((e.age / float(D.get("cy", 30)) + i * .37 + e.id * .21) * F, F))
				m.set_shader_parameter("tm", t)
				m.set_shader_parameter("born", born)
				m.set_shader_parameter("grow", clampf(e.age / float(D.grow), 0.02, 1) if D.has("grow") else 1.0)
			if L[5]:
				L[5].transform = Transform3D(Basis(Vector3.UP, 0.0 if f > 0 else PI), Vector3(x + f * 2, .2, D.z[0] + 2))
				L[5].material_override.set_shader_parameter("tm", t)
				L[5].material_override.set_shader_parameter("up", minf(1, e.age / 16.0) * D.sea)
		else:
			match k:
				"flood":
					o.transform = Transform3D(Basis(Vector3.UP, 0.0 if f > 0 else PI), Vector3(x + f * 1.5, -.1, -2))
					o.material_override.set_shader_parameter("tm", t)
					o.material_override.set_shader_parameter("seed", e.id * 2.7)
					o.material_override.set_shader_parameter("up", minf(1, .25 + e.age / 16.0))
				"tornado":
					for q in os:
						q.transform = Transform3D(Basis.IDENTITY, Vector3(x, 0, -1))
						q.material_override.set_shader_parameter("tm", t + e.id)
						q.material_override.set_shader_parameter("up", minf(1, .2 + e.age / 18.0))
				"slash", "wave":
					var z := Basis(Vector3(0, 0, 1), sin(e.id * 2.4) * .7) if k == "slash" else Basis.IDENTITY
					var g := (1.0 if k == "slash" else (.62 + minf(.5, e.age * .012))) * minf(1, .5 + e.age * .1)
					o.transform = Transform3D(Basis.from_scale(Vector3(f, 1, 1)) * z * Basis.from_scale(Vector3(g, g, 1)), Vector3(x, y, .6))
					o.material_override.set_shader_parameter("tm", t + e.id)
					o.material_override.set_shader_parameter("pw", minf(1, e.age / 4.0))
				"glow":
					var w := sin(minf(1, e.age / 20.0) * PI)
					o.transform = Transform3D(Basis.from_scale(Vector3(9.8, 8.6, 8) * (.55 + .45 * e.age / 20.0)), Vector3(x, y, 0))
					o.material_override.set_shader_parameter("tm", t + e.id)
					o.material_override.set_shader_parameter("pw", w)
				_:
					o.transform = Transform3D(Basis.from_scale(Vector3(f * s, s, s)), Vector3(x, y, -4.2 if k in ["wbox", "wkeg"] else 0.0))
					if e.has("at3"): o.transform = Transform3D(Basis(Vector3.UP, e.yaw).scaled(Vector3.ONE * s), e.at3)
					var F: int = o.get_meta("F", 0)
					if F >= 1:
						var fr: PackedFloat32Array = o.get_meta("fr")
						var n := o.get_child_count()
						var a := fmod(e.age / 3.0, F)
						var i0 := int(a) % F
						var i1 := (i0 + 1) % F
						var u := a - int(a)
						if i1 == 0: u = 0
						for c in n:
							var p := (i0 * n + c) * 12
							var q := (i1 * n + c) * 12
							var r := []
							for z in 12: r.append(fr[p + z] + (fr[q + z] - fr[p + z]) * u)
							o.get_child(c).transform = Transform3D(Basis(Vector3(r[0], r[4], r[8]), Vector3(r[1], r[5], r[9]), Vector3(r[2], r[6], r[10])), Vector3(r[3], r[7], r[11]))
		if k == "bolt":
			for i in 4: bolt(Vector3(x - e.f * 7, y, 0), Vector3(x + e.f * 4, y, 0), 1.7, .1, Color(1.6, 4, 7))
		if k == "column":
			for i in 4: bolt(Vector3(x + (randf() - .5) * 4, 46, -2), Vector3(x + (randf() - .5) * 2.4, 0, 0), 3.4, .2, Color(2.4, 3.6, 8), 16)
			for i in 5:
				var h := rv(8, 34)
				bolt(Vector3(x + rv(-1, 1), h, -1), Vector3(x + rv(-13, 13), h - rv(3, 14), rv(-4, 3)), 2.4, .08, Color(1.6, 2.6, 6), 8)
			for i in 3: bolt(Vector3(x, .4, 0), Vector3(x + rv(-11, 11), .2, rv(-3, 4)), 1.4, .07, Color(1.4, 2.6, 6), 7)
			hot.dot(Vector3(x, .6, 0), 24, Color(1, 1.6, 3.4), .8)
			hot.dot(Vector3(x, 14, -1), 44, Color(.5, .8, 2), .5)
		if k == "flame": hot.dot(Vector3(x, 6, -.5), 26, Color(1.6, .6, .15), .7)
		if moved and not e.has("at3"): trail(e, k, x, y, D.z[0] if D.has("z") else 0.0, G)
	for id in live.keys():
		if not seen.has(id):
			var L: Array = live[id]
			drop(id)
			if moved and not L[4].has("at3"): ended(L[1], L[3], L[4], G)
	ghosts(moved, t)
	specks(moved)
	for p in G.fx:
		var x: float = p.x / U
		var y: float = -p.y / U
		if p.star:
			var a: float = p.l / 9.0
			hot.dot(Vector3(x, y, 2.4), 8 * (1.3 - a * .5), p.col, a * .8)
			hot.dot(Vector3(x, y, 2.5), 2.6, Color(3.4, 3.1, 2.7), a)
			for i in 6:
				var q: float = i / 6.0 * TAU + p.x
				var r := (1.4 - a) * 6
				var d := Vector3(cos(q), sin(q), 0)
				var w := Vector3(-d.y, d.x, 0) * .14 * a
				var c := Vector3(x, y, 2.3)
				quad(c + d * r * .4 + w, c + d * r * .4 - w, c + d * r, c + d * r, Color(3, 2.4, 1.4, a), Color(1, .6, .2, 0))
		elif p.r > 12: smk.dot(Vector3(x, y, 1.2), p.r / 4.2 * (1.6 - p.l / 40.0), p.col, minf(.3, p.l / 60.0))
		else: hot.dot(Vector3(x, y, 1.6), p.r / 5.5, Color(p.col.r * 2.4, p.col.g * 2.4, p.col.b * 2.4), minf(1, p.l / 10.0))
	# rings of dust and light running out along the floor
	for r in G.rings.duplicate():
		if moved: r[1] += 1.0 / 22
		if r[1] >= 1:
			G.rings.erase(r)
			continue
		var e: float = 1 - pow(1 - r[1], 2.5)
		var a: float = pow(1 - r[1], 1.6) * .8
		var R0: float = 11 * r[2] * e
		var R1: float = R0 + 2.4 * r[2] * (1 - e * .6)
		for i in 32:
			var u := i / 32.0 * TAU
			var v := (i + 1) / 32.0 * TAU
			var c: Color = r[3]
			var o := Vector3(r[0], .12, 0)
			c.a = a
			quad(o + Vector3(cos(u), 0, sin(u)) * R0, o + Vector3(cos(v), 0, sin(v)) * R0, o + Vector3(cos(u), 0, sin(u)) * R1, o + Vector3(cos(v), 0, sin(v)) * R1, Color(c.r, c.g, c.b, 0), c)
	# power gathering round someone about to let go of a Super
	if G.dark > 4 and G.freeze > 0:
		for o in G.f.slice(0, 2):
			if o.st != "cast": continue
			var e: float = 1 - G.freeze / float(maxi(1, G.fz))
			for i in 46:
				var h := fmod(i * .618 + e * 1.7, 1.0)
				var w := i * 2.4 + e * 5
				var R := (1 - h) * 5.5 + .9
				hot.dot(Vector3(o.x / U + cos(w) * R, h * 14, sin(w) * R), .28 + .5 * h, Color(3.2, 1.3, 2.4) if i % 3 else Color(3.4, 2.7, 1.2), minf(1, e * 4) * sin(h * PI))
	for i in mini(G.f.size(), 5):
		var f = G.f[i]
		var b: Fighter3 = f3[i]
		var T: Array = tr[i]
		if b and moved:
			if f.st == "atk" and f.t > f.mv.s - 3 and f.t < f.mv.s + f.mv.n + 5:
				if f.mv.p in ["kick", "low"]:
					var q := Fighter3.FTR
					T.push_front([b.at(q, Vector3(0, -.3, 0)), b.at(q, Vector3(0, .3, .5)), Color(1, .75, .4)])
				elif b.held_lv > 1: T.push_front([b.at(Fighter3.WEP, Vector3(0, 2.4, 0)), b.at(Fighter3.WEP, Vector3(0, 7.4, 0)), Color(2.6, 1.7, .4) if b.held_lv == 2 else Color(.7, 2.4, 3.2)])
				elif G.blade.has(f.d.id): T.push_front([b.at(Fighter3.WEP, Vector3(0, 2.4, 0)), b.at(Fighter3.WEP, Vector3(0, 7, 0)), Color(.8, .95, 1.3)])
				else: T.push_front([b.at(Fighter3.HAR, Vector3(0, -.5, 0)), b.at(Fighter3.HAR, Vector3(0, .3, 0)), Color(1, .75, .4)])
			elif T.size(): T.pop_back()
			if T.size() > 7: T.pop_back()
		for n in T.size() - 1:
			var c0: Color = T[n][2]
			var c1 := c0
			c0.a = .2 * (1 - n / 7.0)
			c1.a = .2 * (1 - (n + 1) / 7.0)
			quad(T[n][0], T[n][1], T[n + 1][0], T[n + 1][1], c0, c1)
	if G.phase == "walk" and G.adv.stops.on(): G.adv.stops.draw(self, t)
	for x in G.arena.fires:
		for i in 3: hot.dot(Vector3(x + rv(-1, 1), 5 + i * 5, -26), 16 - i * 4, Color(2.2, .8, .2), .5)
		if moved: smoke(Vector3(x + rv(-2, 2), rv(1, 5), -26), Vector3(rv(-.05, .05), rv(.3, .6), 0), rv(4, 7), rv(26, 46), Color(.1, .07, .06, .8), rv(.9, 1.5))
	im.surface_end()
	hot.done()
	smk.done()
