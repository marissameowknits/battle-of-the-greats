class_name Fx extends Node3D
# projectiles, sparks, dust, lightning and weapon trails
const U := 12.4
const BIG := {lava = 2.2, note = 1.7, apple = 3.2}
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
func model(k: String) -> Node3D:
	if pool.has(k) and pool[k].size(): return pool[k].pop_back()
	if k in ["wbox", "wkeg"]: return prop(k)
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
func clear():
	for e in live.keys(): drop(e)
func drop(id):
	var o: Node3D = live[id][0]
	remove_child(o)
	var k: String = live[id][1]
	if not pool.has(k): pool[k] = []
	pool[k].append(o)
	live.erase(id)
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
		var k: String = e.k
		seen[e.id] = 1
		if not live.has(e.id):
			var o := model(k)
			add_child(o)
			live[e.id] = [o, k]
		var o: Node3D = live[e.id][0]
		var x: float = e.x / U
		var y: float = -e.y / U
		var s: float = BIG.get(k, 1.0) if e.big else (1.35 if k == "ball" and e.sup else 1.0)
		o.transform = Transform3D(Basis.from_scale(Vector3(e.f * s, s, s)), Vector3(x, y, -5 if k in ["fireship", "ship", "train", "boat"] else (-4.2 if k in ["wbox", "wkeg"] else 0)))
		var F: int = o.get_meta("F")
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
			hot.dot(Vector3(x, .6, 0), 24, Color(1, 1.6, 3.4), .8)
		if k in ["ball", "keg"]:
			for i in range(1, 6): smk.dot(Vector3(x - e.vx / U * i * 1.6, y + e.vy / U * i * 1.6, -.4), 2 + i * .7, Color(.5, .5, .52), .3 - .045 * i)
		if k in ["horse", "stallion", "chariot", "bronze", "camel", "elephant", "moose"]:
			for i in 4: smk.dot(Vector3(x - e.f * (4 + i * 2), .8 + i * .5, 1), 4 + i * 1.4, Color(.6, .54, .5), .3 - .06 * i)
		if k == "train":
			for i in 10: smk.dot(Vector3(x + e.f * (7.6 - i * 3.4), 17 + i * 1.1 + sin(t * 6 + i) * .8, -5), 7 + i * 1.9, Color(.75, .8, .92), .4 - .036 * i)
		if k == "flame":
			for i in 3: hot.dot(Vector3(x + (randf() - .5) * 7, randf() * 18, 1), 1, Color(5, 2, .4), 1)
	for id in live.keys(): if not seen.has(id): drop(id)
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
	im.surface_end()
	hot.done()
	smk.done()
