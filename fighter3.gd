class_name Fighter3 extends Node3D
# the 3D body: 25 free bones posed in code, feet that stay planted, weapon, face and springs
const BN := ["pelvis","spine","chest","neck","head","uaR","faR","haR","uaL","faL","haL","thR","shR","ftR","thL","shL","ftL","tail1","tail2","jaw","wep","off","ht","eL","eR"]
enum {PELVIS,SPINE,CHEST,NECK,HEAD,UAR,FAR_,HAR,UAL,FAL,HAL,THR,SHR,FTR,THL,SHL,FTL,TAIL1,TAIL2,JAW,WEP,OFF,HT,EL,ER}
const U := 12.4
const SHAPES := ["blink", "effort", "pain", "smile", "anger", "lift", "oo", "frown"]
# a mood is how much of each shape
const MOOD := {
	calm = [0, 0, 0, .1, .15, 0, 0, 0], glad = [0, 0, 0, 1.15, 0, .45, 0, 0], angry = [0, 0, 0, 0, 1.5, 0, 0, .7], fierce = [0, .32, 0, 0, 1.35, 0, 0, .75],
	hurt = [.05, .1, 1, 0, 0, 0, 0, .35], dizzy = [.25, 0, .55, 0, 0, .3, .3, .2], shock = [0, 0, 0, 0, 0, 1.6, .5, 0], sad = [.18, 0, .3, 0, 0, 0, 0, 1],
	sly = [.12, 0, 0, .8, .8, 0, 0, 0], proud = [.12, 0, 0, .45, .35, .2, 0, 0], grim = [.05, 0, 0, 0, .85, 0, 0, .45], brace = [.1, .2, .4, 0, .7, 0, 0, .3]}
var id := ""
var cape := false
var J := {}
var R: Array[Vector3] = []
var Q: Array[Quaternion] = []
var W: Array[Vector3] = []
var floor_y := 0.0
var sk: RID
var skin: MeshInstance3D
var body: MeshInstance3D
var mats: Array[ShaderMaterial] = []
var sw := [0.0, 0.0, 0.0]
var sv := [0.0, 0.0, 0.0]
var ft := [null, null]
var fk := [2.0, -2.0]
var sf := 0
var sx := 0.0
var gz := [0.0, 0.0]
var f0 := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
var bc := []
var bw := []
var blink := 60.0
var T := Transform3D()
var fs := 0.0
var yaw := 0.0
static var det: TextureLayered
static var hair: Texture2D

static func deg_y(a: float) -> Quaternion: return Quaternion(Vector3.UP, deg_to_rad(a))
static func deg_x(a: float) -> Quaternion: return Quaternion(Vector3.RIGHT, deg_to_rad(a))
static func deg_z(a: float) -> Quaternion: return Quaternion(Vector3.BACK, deg_to_rad(a))
static func between(a: Vector3, b: Vector3) -> Quaternion:
	if a.dot(b) < -.99999: return Quaternion(Vector3.RIGHT, PI)
	return Quaternion(a, b)

static func files(id_: String) -> Array:
	var l := ["res://skins/%s.jpg" % id_, "res://skins/%s_n.jpg" % id_]
	if ResourceLoader.exists("res://pats/%s.webp" % id_): l.append("res://pats/%s.webp" % id_)
	return l

# unpacks one fighter: pictures -> plain arrays -> two meshes. safe to run on a worker thread
static func unpack(id_: String) -> Array:
	var b := FileAccess.get_file_as_bytes("res://fighters/%s.fig" % id_)
	var hn := b.decode_u32(0)
	var h: Dictionary = JSON.parse_string(b.slice(4, 4 + hn).get_string_from_utf8())
	var at_ := 4 + hn
	var raw := {}
	for k in h.m:
		var im := Image.new()
		im.load_webp_from_buffer(b.slice(at_, at_ + int(h.m[k][1])))
		at_ += int(h.m[k][1])
		im.convert(Image.FORMAT_RGBA8)
		raw[k] = [im.get_data(), im.get_width(), im.get_height(), int(h.m[k][0])]
	# read bytes as one picture format, turn them into another
	var conv := func(k: String, from: int, to: int, px: int) -> PackedByteArray:
		var r: Array = raw[k]
		var im := Image.create_from_data(r[1] / px, r[2], false, from, r[0])
		im.convert(to)
		return im.get_data()
	var v3 := func(k: String, from: int, px: int, t: Transform3D) -> PackedVector3Array:
		var by: PackedByteArray = conv.call(k, from, Image.FORMAT_RGBF, px)
		return t * by.slice(0, raw[k][3] * 12).to_vector3_array()
	var sp: float = h.sp
	var pt := Transform3D(Basis.from_scale(Vector3(sp, sp, sp)), Vector3(h.lo[0], h.lo[1], h.lo[2]))
	var surf := func(s: String) -> Array:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		var n: int = raw[s + "p"][3]
		a[Mesh.ARRAY_VERTEX] = v3.call(s + "p", Image.FORMAT_RGBA16, 2, pt)
		a[Mesh.ARRAY_NORMAL] = s8v(raw[s + "n"][0], raw[s + "n"][1], raw[s + "n"][2], n, 1.0)
		a[Mesh.ARRAY_TEX_UV] = conv.call(s + "u", Image.FORMAT_RG16, Image.FORMAT_RGF, 1).slice(0, n * 8).to_vector2_array()
		a[Mesh.ARRAY_COLOR] = conv.call(s + "c", Image.FORMAT_RGBA8, Image.FORMAT_RGBAF, 1).slice(0, n * 16).to_color_array()
		a[Mesh.ARRAY_BONES] = raw[s + "b"][0].slice(0, n * 16).to_int32_array()
		a[Mesh.ARRAY_WEIGHTS] = conv.call(s + "w", Image.FORMAT_RGBA8, Image.FORMAT_RGBAF, 1).slice(0, n * 16).to_float32_array()
		a[Mesh.ARRAY_INDEX] = raw[s + "i"][0].slice(0, raw[s + "i"][3] * 12).to_int32_array()
		if s != "h":
			a[Mesh.ARRAY_CUSTOM0] = conv.call(s + "p", Image.FORMAT_RGBA16, Image.FORMAT_RGBAH, 2).slice(0, n * 8)
			a[Mesh.ARRAY_CUSTOM1] = raw[s + "n"][0].slice(0, n * 4)
		return a
	const CF := (Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA8_SNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
	var sm := ArrayMesh.new()
	for q in SHAPES: sm.add_blend_shape(q)
	sm.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
	var a: Array = surf.call("s")
	var n: int = raw.sp[3]
	a[Mesh.ARRAY_TANGENT] = s8f(raw.st, n)
	# the skin pictures are drawn upside down compared with how the engine reads them
	a[Mesh.ARRAY_TEX_UV] = Transform2D(Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)) * (a[Mesh.ARRAY_TEX_UV] as PackedVector2Array)
	var base: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var bs := []
	for m in ["smb", "smr", "smp", "sm0", "sm1", "sm2", "sm3", "sm4"]:
		var q := []
		q.resize(Mesh.ARRAY_MAX)
		var mv: PackedVector3Array = s8v(raw[m][0], raw[m][1], raw[m][2], n, .4)
		for i in n: mv[i] += base[i]
		q[Mesh.ARRAY_VERTEX] = mv
		q[Mesh.ARRAY_NORMAL] = a[Mesh.ARRAY_NORMAL]
		q[Mesh.ARRAY_TANGENT] = a[Mesh.ARRAY_TANGENT]
		bs.append(q)
	sm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, bs, {}, CF)
	var bm := ArrayMesh.new()
	a = surf.call("c")
	a[Mesh.ARRAY_TEX_UV2] = conv.call("c2", Image.FORMAT_RGBA8, Image.FORMAT_RGF, 1).slice(0, raw.cp[3] * 8).to_vector2_array()
	bm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, CF)
	a = surf.call("h")
	a[Mesh.ARRAY_TEX_UV2] = conv.call("h2", Image.FORMAT_RGBA8, Image.FORMAT_RGF, 1).slice(0, raw.hp[3] * 8).to_vector2_array()
	bm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	sm.set_meta("info", h)
	return [sm, bm]
# signed bytes: flip the top bit so they read as 0..1, then stretch back to -1..1
static func flip(d: PackedByteArray) -> PackedByteArray:
	var q := d.to_int64_array()
	for i in q.size(): q[i] ^= -9187201950435737472
	return q.to_byte_array()
static func s8v(d: PackedByteArray, w: int, hh: int, n: int, k: float) -> PackedVector3Array:
	var im := Image.create_from_data(w, hh, false, Image.FORMAT_RGBA8, flip(d))
	im.convert(Image.FORMAT_RGBF)
	var s := 255.0 / 127 * k
	var o := -128.0 / 127 * k
	return Transform3D(Basis.from_scale(Vector3(s, s, s)), Vector3(o, o, o)) * im.get_data().slice(0, n * 12).to_vector3_array()
static func s8f(r: Array, n: int) -> PackedFloat32Array:
	var x: PackedVector3Array = s8v(r[0], r[1], r[2], n, 1.0)
	var o := PackedFloat32Array()
	o.resize(n * 4)
	var d: PackedByteArray = r[0]
	for i in n:
		var v := x[i]
		o[i * 4] = v.x
		o[i * 4 + 1] = v.y
		o[i * 4 + 2] = v.z
		o[i * 4 + 3] = -1.0 if d[i * 4 + 3] > 127 else 1.0
	return o

func setup(id_: String, cape_: bool, ms := []):
	id = id_
	cape = cape_
	if det == null:
		det = load("res://tex/detail.png")
		hair = load("res://tex/hair.png")
	var fs := files(id)
	if ms.is_empty(): ms = unpack(id)
	var sm: ArrayMesh = ms[0]
	var bm: ArrayMesh = ms[1]
	var inf: Dictionary = sm.get_meta("info")
	for k in inf.j: J[k] = Vector3(inf.j[k][0], inf.j[k][1], inf.j[k][2])
	floor_y = inf.floor
	bc = inf.bc
	bw = inf.bw
	for n in BN:
		R.append(J.get(n, Vector3.ZERO))
		Q.append(Quaternion.IDENTITY)
		W.append(Vector3.ZERO)
	R[TAIL1] = Vector3(0, J.uaR.y + .3, -.7) if cape else Vector3(0, J.thR.y + .3, -.7)
	R[TAIL2] = Vector3(0, J.uaR.y - 4.3, -1.3) if cape else Vector3(0, J.thR.y - 2.2, -1)
	R[HT] = Vector3(0, J.head.y + .3, J.head.z - 1.1)
	sk = RenderingServer.skeleton_create()
	RenderingServer.skeleton_allocate_data(sk, 27)
	for p in ["skin", "cloth", "hair"]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % p)
		mats.append(m)
	mats[0].set_shader_parameter("map", load(fs[0]))
	mats[0].set_shader_parameter("nm", load(fs[1]))
	mats[0].set_shader_parameter("det", det)
	mats[1].set_shader_parameter("det", det)
	mats[2].set_shader_parameter("map", hair)
	hr = inf.hr
	hc = Vector3(0, inf.e[1] - .6, inf.e[2] - 1.5)
	mats[2].set_shader_parameter("el", Vector4(hr[1], hr[2], hr[3], hr[4]))
	mats[2].set_shader_parameter("sg", hr[0] / 6)
	if inf.get("pt", []).size():
		mats[1].set_shader_parameter("pat", load("res://pats/%s.webp" % id_))
		var pv := []
		for q in inf.pt: pv.append(Vector4(q[0], q[1], q[2], q[3]))
		while pv.size() < 3: pv.append(Vector4(0, 1, 0, 1))
		mats[1].set_shader_parameter("pr", pv)
	for i in 2:
		mats[i].set_shader_parameter("ro", Vector3(inf.lo[0], inf.lo[1], inf.lo[2]))
		mats[i].set_shader_parameter("rs", inf.sp)
	look_param("yr", Vector2(floor_y, J.top.y + 1.2))
	bite()
	skin = MeshInstance3D.new()
	skin.mesh = sm
	skin.set_surface_override_material(0, mats[0])
	body = MeshInstance3D.new()
	body.mesh = bm
	body.set_surface_override_material(0, mats[1])
	body.set_surface_override_material(1, mats[2])
	for m in [skin, body]:
		m.custom_aabb = AABB(Vector3(-30, -25, -30), Vector3(60, 60, 60))
		add_child(m)
		RenderingServer.instance_attach_skeleton(m.get_instance(), sk)
	rotation = Vector3.ZERO

func _notification(w):
	if w == NOTIFICATION_PREDELETE and sk.is_valid(): RenderingServer.free_rid(sk)

func look_param(k: String, v):
	for m in mats: m.set_shader_parameter(k, v)

# mood: a name from MOOD. mouth: how open while talking, 0 when quiet
func face(mood: String, look: Array, mouth := 0.0, quick := .22):
	var e: Array = MOOD[mood]
	blink -= 1
	if blink < 0: blink = 70 + randf() * 190
	var bl := sin((7 - blink) / 7 * PI) if blink < 7 else 0.0
	for i in 8: f0[i] += (e[i] - f0[i]) * quick
	var w: Array = f0.duplicate()
	w[0] = clampf(f0[0] + bl * (1 - f0[2] * .7 - f0[0]), 0, 1)
	if mouth > 0:
		w[6] += .75 * maxf(0, sin(blink * .83)) * mouth
		w[3] *= .75
		w[5] += .35 * maxf(0, sin(blink * .19))
	for i in 8: skin.set_blend_shape_value(i, w[i])
	fw = w
	gz[0] += (look[0] - gz[0]) * .2
	gz[1] += (look[1] - gz[1]) * .2
var fw := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

func spring(vx: float, t: float):
	var w := [16 + minf(60, maxf(-14, vx * 7)) + 4 * sin(t / 13), minf(50, maxf(-10, vx * 6)) + 7 * sin(t / 9 + 1), 5 * sin(t / 17)]
	for i in 3:
		sv[i] = (sv[i] + (w[i] - sw[i]) * .05) * .86
		sw[i] += sv[i]

func steps(x: float, f: int, vx: float, on: bool):
	var X := x / U
	var want := []
	for z in fk: want.append(z + clampf(vx * f / U * 7, -2.6, 2.6))
	if not on or ft[0] == null or sf != f or absf(X - sx) > 6:
		sf = f
		ft = []
		for w in want: ft.append({w = X + w * f, z = w, lift = 0.0, t = 1.0, a = 0.0})
		sx = X
		return
	sx = X
	var fast := absf(vx) > .4
	var sp := .13 if fast else .085
	var e0 := absf((ft[0].w - X) * f - want[0])
	var e1 := absf((ft[1].w - X) * f - want[1])
	if not (ft[0].t < 1 or ft[1].t < 1) or maxf(e0, e1) > 6.5:
		var i := 0 if e0 > e1 else 1
		if [e0, e1][i] > (1.5 if fast else 1.15) and ft[i].t >= 1:
			ft[i].t = 0.0
			ft[i].a = ft[i].w
	for i in 2:
		var q: Dictionary = ft[i]
		if q.t < 1:
			q.t = minf(1, q.t + sp)
			var e: float = q.t * q.t * (3 - 2 * q.t)
			q.w = q.a + ((X + want[i] * f) - q.a) * e
			q.lift = sin(q.t * PI) * minf(1.1, .25 + absf(want[i] * f + X - q.a) * .22)
		else: q.lift = 0.0
		q.z = (q.w - X) * f

# ---------- recorded movement: every joint can lean towards a frame of a real person ----------
static var MV := {}
static var MD := PackedByteArray()
static func moves():
	if MV.size(): return
	MD = FileAccess.get_file_as_bytes("res://data/moves.bin")
	var n := MD.decode_u32(0)
	MV = JSON.parse_string(MD.slice(4, 4 + n).get_string_from_utf8())
	MD = MD.slice(4 + n)
var cq := {}
var cw := 0.0
var cp := Vector3.ZERO
# after a change of clip the old pose melts into the new one instead of jumping
var px: Array[Quaternion] = []
var xf := 0.0
var xk := -1
var cu := 1.0
func clip(name_: String, fr: float, w: float):
	cw = w
	cq = {}
	if w <= 0: return
	moves()
	var m: Array = MV[name_]
	var N := int(m[1])
	var i0 := clampi(int(fr), 0, N - 1)
	var i1 := mini(i0 + 1, N - 1) if not name_ in ["run", "walk", "wback"] else (i0 + 1) % N
	var u := clampf(fr - i0, 0, 1)
	var a := []
	var o0 := (int(m[0]) + i0 * 45) * 2
	var o1 := (int(m[0]) + i1 * 45) * 2
	for k in 45: a.append(lerpf(MD.decode_s16(o0 + k * 2), MD.decode_s16(o1 + k * 2), u) / 8000.0)
	var qs := []
	for k in 3: qs.append(Quaternion(a[k * 4], a[k * 4 + 1], a[k * 4 + 2], a[k * 4 + 3]).normalized())
	cq[PELVIS] = qs[0]
	cq[SPINE] = qs[0].slerp(qs[1], .5)
	cq[CHEST] = qs[1]
	cq[NECK] = qs[1].slerp(qs[2], .5)
	cq[HEAD] = qs[2]
	for l in [[THL, SHL, 0, 0], [SHL, FTL, 1, 0], [THR, SHR, 2, 0], [SHR, FTR, 3, 0], [UAL, FAL, 4, 1], [FAL, HAL, 5, 1], [UAR, FAR_, 6, 1], [FAR_, HAR, 7, 1]]:
		var d := Vector3(a[12 + l[2] * 3], a[13 + l[2] * 3], a[14 + l[2] * 3]).normalized()
		cq[l[0]] = between(qs[l[3]] * (R[l[1]] - R[l[0]]).normalized(), d) * qs[l[3]]
	cq[HAL] = cq[FAL]
	cq[HAR] = cq[FAR_]
	for l in [[FTL, SHL, 8], [FTR, SHR, 9]]:
		var d := Vector3(a[12 + l[2] * 3], a[13 + l[2] * 3], a[14 + l[2] * 3]).normalized()
		cq[l[0]] = between(cq[l[1]] * Vector3(0, -.187, .982), d) * cq[l[1]]
	cp = Vector3(a[42], a[43], a[44])
func S(i: int, q: Quaternion, par: int, jp: Vector3):
	if cw > 0 and cq.has(i): q = q.slerp(cq[i], cw * (1.0 if i >= THR or i == PELVIS else cu))
	if xf > 0 and px.size(): q = q.slerp(px[i], xf * xf * (3 - 2 * xf))
	Q[i] = q
	W[i] = Q[par] * (jp - R[par]) + W[par]

func aim(a: Vector3, b: Vector3, yaw: float, side: float, ang: float) -> Quaternion:
	var y := deg_y(yaw)
	var r := y * (b - a).normalized()
	var d := Vector3(side, -cos(deg_to_rad(ang)), sin(deg_to_rad(ang))).normalized()
	return between(r, d) * y

func turn(a: Vector3, b: Vector3, dir: Vector3, yaw: float) -> Quaternion:
	var y := deg_y(yaw)
	return between(y * (b - a).normalized(), dir) * y

func low() -> float:
	var lo := 0.0
	for i in [FTR, FTL]:
		for z in [-.45, 1.7]: lo = minf(lo, (Q[i] * Vector3(0, floor_y - R[i].y - .05, z) + W[i]).y)
	return lo

func pose(p: Array, o: Dictionary):
	var tw: float = p[11]
	var ln: float = p[0]
	var br: float = o.breath
	var cl = o.get("cl")
	if o.has("seq"):
		if o.seq != xk:
			xk = o.seq
			px = Q.duplicate()
			xf = 1.0
		xf = maxf(0, xf - .17 * o.dn)
	else: xf = 0.0
	cu = cl[3] if cl and cl.size() > 3 else 1.0
	if cl: clip(cl[0], cl[1], cl[2])
	else: cw = 0.0
	var leg := R[SHR].distance_to(R[THR]) + R[FTR].distance_to(R[SHR])
	W[0] = Vector3(cp.x * leg * cw * .5, 0, o.sz * (1 - cw) + (clampf(cp.z * leg * .55, -3, 4.5) * cw if cl[0] in ["slip", "rug", "getup"] else (cl[4] if cl.size() > 4 else 0.0))) if cw > 0 else Vector3(0, 0, o.sz)
	Q[0] = deg_y(-26 + tw * .35) * deg_x(ln * .35)
	if cw > 0: Q[0] = Q[0].slerp(cq[PELVIS], cw)
	if xf > 0 and px.size(): Q[0] = Q[0].slerp(px[0], xf * xf * (3 - 2 * xf))
	S(SPINE, deg_y(-30 + tw * .65) * deg_x(ln * .75), PELVIS, R[SPINE])
	S(CHEST, deg_y(-34 + tw) * deg_x(ln * 1.05 - br * 1.2), SPINE, R[CHEST])
	S(NECK, deg_y(-34 + tw * .4) * deg_x(ln * .6 + p[1] * .4 + 8), CHEST, R[NECK])
	var cy := -34 + tw
	var hy := clampf(-36 + tw * .1 + o.look, cy - 30, cy + 30)
	var np: float = ln * .6 + p[1] * .4 + 8
	S(HEAD, deg_y(hy) * deg_x(clampf(ln * .22 + p[1] + 4, np - 20, np + 22)), NECK, R[HEAD])
	S(JAW, Q[HEAD] * deg_x(o.jaw * 16), HEAD, R[JAW])
	for l in [[THR, SHR, FTR, p[4], p[5], -1], [THL, SHL, FTL, p[2], p[3], 1]]:
		var a: float = l[3]
		var b: float = l[4]
		var up := maxf(0, sin(deg_to_rad(maxf(0, a - 45))))
		var rt: bool = l[5] < 0
		S(l[0], aim(R[l[0]], R[l[1]], -22, l[5] * (.2 - .16 * up + o.get("sit", 0.0)) + (p[12] if rt else 0.0), a), PELVIS, R[l[0]])
		S(l[1], aim(R[l[1]], R[l[2]], -22, l[5] * .05, b), l[0], R[l[1]])
		var k := .3 + .7 * smoothstep(45, 85, absf(b))
		S(l[2], deg_y(-22 if rt else -48) * deg_x(-b * k + (6 if b < -15 and k < .6 else 0)), l[1], R[l[2]])
	for l in [[UAR, FAR_, HAR, p[8], p[9], -1], [UAL, FAL, HAL, p[6], p[7], 1]]:
		var a: float = l[3]
		var b: float = l[4]
		var rt: bool = l[5] < 0
		var c := absf(cos(deg_to_rad(a)))
		var ex := maxf(0, sin(deg_to_rad(a)) * sin(deg_to_rad(b)))
		S(l[0], aim(R[l[0]], R[l[1]], -30 + tw, l[5] * (.46 * c + .12 - .2 * ex * (1.0 if rt else .3)), a), CHEST, R[l[0]])
		S(l[1], aim(R[l[1]], R[l[2]], -30 + tw, -l[5] * (.42 * (1 - ex) - .06) + (-.1 if rt else 0.0), b), l[0], R[l[1]])
		S(l[2], Q[l[1]], l[1], R[l[2]])
	var ey := Q[HEAD] * deg_y(gz[0]) * deg_x(gz[1])
	S(EL, ey, HEAD, R[EL])
	S(ER, ey, HEAD, R[ER])
	W[WEP] = Q[HAR] * (J.grR - R[HAR]) + W[HAR]
	var wa := deg_to_rad(p[10])
	Q[WEP] = between(Vector3.UP, Vector3(-.16, -cos(wa), sin(wa)).normalized())
	if cw > 0:
		var fd := cq[FAR_] * (R[HAR] - R[FAR_]) as Vector3
		if Vector2(fd.x, fd.z).length() > .3: Q[WEP] = Quaternion(Vector3.UP, atan2(fd.x, fd.z) * cw) * Q[WEP]
	W[OFF] = Q[HAL] * (J.grL - R[HAL]) + W[HAL]
	Q[OFF] = deg_y(-14) * deg_x(ln * .5 - 6)
	var par := CHEST if cape else PELVIS
	var sway: float = clampf(sw[0] - 16, -14, 34)
	S(TAIL1, deg_y(-32 + tw * .8 if cape else -26.0) * deg_x(ln * (.55 if cape else .2) + 5 + sway * (.5 if cape else .3)), par, R[TAIL1])
	S(TAIL2, Q[TAIL1] * deg_x(3 + sway * .6), TAIL1, R[TAIL2])
	S(HT, deg_y(-24) * deg_x(sw[1] * .7 - 4) * deg_z(sw[2]), HEAD, R[HT])
	var an := Q[HT].angle_to(Q[HEAD])
	if an > .42: Q[HT] = Q[HT].slerp(Q[HEAD], 1 - .42 / an)
	var rot: float = o.rot * (1 - cw)
	var k: float = o.plant
	var lo := low()
	fk = [W[FTR].z, W[FTL].z]
	var h := -lo * (1 - rot) + 1.15 * rot
	if cw > 0:
		# close to the floor the body rests on its back, not on its feet
		h = lerpf(h, maxf(cp.y, .14) * leg - .4, cw * smoothstep(.8, .5, cp.y))
	if k > 0:
		h -= o.dip
		var fl0 := W[FTL].y
		var fr0 := W[FTR].y
		for i in 2:
			var F = ft[i]
			if F == null: continue
			var th := THR if i == 0 else THL
			var sh := th + 1
			var fo := th + 2
			var w := W[fo]
			# a planted foot stays on the floor and never further away than the leg can reach
			var wy := minf(w.y, minf(fr0, fl0) + .35)
			var ty: float = (-lo + wy) + F.lift - h
			var rz := sqrt(maxf(1, pow((R[sh].distance_to(R[th]) + R[fo].distance_to(R[sh])) * .985, 2) - pow(ty - W[th].y, 2) - pow(w.x - W[th].x, 2)))
			var tg := w.lerp(Vector3(w.x, ty, clampf(F.z + fs, W[th].z - rz, W[th].z + rz)), k)
			var a := W[th]
			var l1 := R[sh].distance_to(R[th])
			var l2 := R[fo].distance_to(R[sh])
			var d := tg - a
			var L := d.length()
			var mx := (l1 + l2) * .995
			if L > mx:
				d *= mx / L
				L = mx
			var n := d.normalized()
			var ang := acos(clampf((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1))
			var pole := Vector3((-1 if i == 0 else 1) * .28, .15, 1).normalized()
			pole = (pole - n * pole.dot(n)).normalized()
			var kd := n * cos(ang) + pole * sin(ang)
			var kn := a + kd * l1
			var sd := (a + d - kn).normalized()
			S(th, turn(R[th], R[sh], kd, -22), PELVIS, R[th])
			S(sh, turn(R[sh], R[fo], sd, -22), th, R[sh])
			var fq := Q[fo]
			if F.lift > .02: fq = fq * deg_x(minf(26, F.lift * 16))
			S(fo, fq, sh, R[fo])
	T = Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-90 * rot)), Vector3(0, h, 0))
	for i in 25:
		var m := T * Transform3D(Basis(Q[i]), W[i])
		if i != WEP and i != OFF: m = m * Transform3D(Basis(), -R[i])
		elif i == WEP and held:
			held.transform = m * Transform3D(Basis(Vector3.UP, -PI / 2).scaled(Vector3.ONE * 1.12), Vector3.ZERO)
			m = m.scaled_local(Vector3.ONE * .001)
		RenderingServer.skeleton_bone_set_transform(sk, i, m)
	strands(o.get("dn", 1))
	if tee.size():
		var on: bool = o.jaw > .05 or fw[6] > .15 or fw[0] < .9 and (fw[2] > .3 or fw[3] > .3)
		for i in 2:
			tee[i].visible = on
			if on:
				var b := [HEAD, JAW][i] as int
				tee[i].transform = T * Transform3D(Basis(Q[b]), W[b] + Q[b] * (mo - R[b]))
	var hd := T * Transform3D(Basis(Q[HEAD]), W[HEAD] - Q[HEAD] * R[HEAD])
	for i in 2:
		if bc.is_empty():
			RenderingServer.skeleton_bone_set_transform(sk, 25 + i, hd)
			continue
		var c := Vector3(bc[i][0], bc[i][1], bc[i][2])
		var v := Vector3.ZERO
		for q in 8: v += Vector3(bw[q][0], bw[q][1], bw[q][2]) * fw[q]
		RenderingServer.skeleton_bone_set_transform(sk, 25 + i, hd * Transform3D(Basis(Vector3.BACK, atan(v.y) * (1 if i == 0 else -1)), c + Vector3(0, v.x, v.z)) * Transform3D(Basis(), -c))

# ---------- teeth, gums and tongue: two small pieces, one on the head and one on the jaw ----------
static var MO := {}
static var TM := []
var tee := []
var mo := Vector3.ZERO
static func teeth() -> Array:
	if TM.size(): return TM
	for low in 2:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var q := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3, na: Vector3, nb: Vector3, c0: Color, c1: Color):
			for v in [[a, na, c0], [b, nb, c0], [c, na, c1], [c, na, c1], [b, nb, c0], [d, nb, c1]]:
				st.set_color(v[2])
				st.set_normal(v[1])
				st.add_vertex(v[0])
		var arc := func(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z - x * x * 1.9)
		var hw := .25 if low else .29
		var w := [.048, .044, .046, .05, .05] if low else [.066, .054, .058, .056, .056]
		var x := 0.0
		for k in 5:
			var x1: float = x + w[k]
			var h: float = ([.085, .085, .095, .08, .075] if low else [.125, .108, .122, .1, .09])[k]
			for s in [-1, 1]:
				for u in 4:
					# each tooth is a little rounded, with a dark line between it and the next
					var p0 := lerpf(x, x1, u / 4.0)
					var p1 := lerpf(x, x1, (u + 1) / 4.0)
					var bul := func(f: float) -> float: return .012 * (1 - pow(absf(f * 2 - 1), 3))
					var z0: float = bul.call(u / 4.0)
					var z1: float = bul.call((u + 1) / 4.0)
					var c := Color(.93, .89, .8) * (.86 if u in [0, 3] else 1.0) * (1 - k * .06)
					var n0 := Vector3(s * (p0 * 2.6 + (u / 4.0 - .5) * .9), 0, 1).normalized()
					var n1 := Vector3(s * (p1 * 2.6 + ((u + 1) / 4.0 - .5) * .9), 0, 1).normalized()
					var y0 := (-.012 if low else -.052)
					var y1: float = y0 + (-h if low else h)
					q.call(arc.call(p0 * s, y0, z0), arc.call(p1 * s, y0, z1), arc.call(p0 * s, y1, z0 * .4), arc.call(p1 * s, y1, z1 * .4), n0, n1, c, c * Color(.95, .86, .78))
					var g := Color(.5, .17, .16)
					q.call(arc.call(p0 * s, y1, .008), arc.call(p1 * s, y1, .008), arc.call(p0 * s, y1 + (-.09 if low else .09), -.02), arc.call(p1 * s, y1 + (-.09 if low else .09), -.02), n0, n1, g, g * .5)
			x = x1
		if low:
			for i in 8:
				for j in 10:
					var P := func(a: int, b: int) -> Vector3:
						var th := a / 8.0 * PI
						var ph := b / 10.0 * TAU
						return Vector3(cos(ph) * sin(th), cos(th), sin(ph) * sin(th))
					var o := Vector3(0, -.1, -.3)
					var e := Vector3(.17, .065, .25)
					var a: Vector3 = P.call(i, j)
					var b: Vector3 = P.call(i, j + 1)
					var c: Vector3 = P.call(i + 1, j)
					var d: Vector3 = P.call(i + 1, j + 1)
					for v in [a, b, c, c, b, d]:
						st.set_color(Color(.55, .2, .2))
						st.set_normal(v)
						st.add_vertex(o + v * e)
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.vertex_color_is_srgb = true
		m.roughness = .3
		m.emission_enabled = true
		m.emission = Color(.2, .18, .15)
		m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
		m.metallic_specular = .5
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		st.set_material(m)
		TM.append(st.commit())
	return TM
func bite():
	if MO.is_empty(): MO = JSON.parse_string(FileAccess.get_file_as_string("res://data/mouth.json"))
	if not MO.has(id): return
	mo = Vector3(0, MO[id][0], MO[id][1] - .15)
	for m in teeth():
		var i := MeshInstance3D.new()
		i.mesh = m
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		i.visible = false
		add_child(i)
		tee.append(i)
# ---------- hair: one hanging chain per head, worked out every step. each strand follows it by how loose it is ----------
var hr := [0.0]
var hc := Vector3.ZERO
var hp: PackedVector3Array = []
var hq: PackedVector3Array = []
var hl: PackedVector3Array = []
var hm := Vector3.ZERO
var ht := 0.0
var lx := 0.0
var ly := 0.0
func strands(n: int):
	if hr[0] < .1: return
	var H := T * Transform3D(Basis(Q[HEAD]), W[HEAD])
	var a := H * (hc - R[HEAD])
	var rd := H.basis * Vector3.DOWN
	var g: float = hr[0] / 6
	var ch := (T * Transform3D(Basis(Q[CHEST]), W[CHEST] - Q[CHEST] * R[CHEST]))
	var ci := ch.affine_inverse()
	if hp.is_empty():
		for i in 7: hp.append(a + rd * g * i)
		hq = hp.duplicate()
		hl.resize(7)
		n = 70
		hm = Vector3.ZERO
	n = mini(n, 70)
	var k := lerpf(.1, .01, smoothstep(.3, 2.6, hr[0]))
	# long hair hangs by its own weight, short hair keeps its cut
	var td := (rd + (Vector3.DOWN - rd) * lerpf(.3, .92, smoothstep(.3, 2.6, hr[0])))
	td = td.normalized() if td.length() > .05 else rd
	var mv := hm / maxi(n, 1)
	if n: hm = Vector3.ZERO
	for j in n:
		ht += 1 / 60.0
		var wd := Vector3(sin(ht * 1.3 + lx) * .0012, 0, sin(ht * .9 + sin(ht * .37)) * .0022)
		hp[0] = a
		for i in range(1, 7):
			var p := hp[i] - mv
			var v := (p - (hq[i] - mv)).limit_length(1.2)
			hq[i] = p
			p += v * .94 + Vector3(0, -.035, 0) + wd
			p += (a + td * g * i - p) * k
			hp[i] = p
		# keep every piece its own length, pulling on both ends like a rope
		for z in 5:
			for i in range(1, 7):
				var e := hp[i] - hp[i - 1]
				var l := maxf(e.length(), .0001)
				e *= (l - g) / l
				if i > 1:
					hp[i] -= e * .5
					hp[i - 1] += e * .5
				else: hp[i] -= e
		for i in range(1, 7):
			# the back and shoulders are in the way
			var c := ci * hp[i]
			var u := clampf(c.y - (hr[1] - 1), 0, 1)
			var e := Vector2(c.x / hr[3], (c.z - hr[2]) / hr[4])
			var r := sqrt(maxf(0, 1 - u * u)) * 1.05
			if e.length() < r and c.y > hr[1] - 7 and rd.y < -.6:
				e = e.normalized() * r if e.length() > .01 else Vector2(0, -r)
				var w := (ch * Vector3(e.x * hr[3], c.y, e.y * hr[4] + hr[2]) - hp[i]) * .5
				hp[i] += w
				hq[i] += w * .9
	var d := PackedVector3Array()
	for i in 7:
		d.append(hp[i] - a - rd * g * i)
		hl[i] = hl[i].lerp(d[i], 1 - pow(.78, n))
	mats[2].set_shader_parameter("hd", d)
	mats[2].set_shader_parameter("hl", hl)
	mats[2].set_shader_parameter("ht", ht)
	mats[2].set_shader_parameter("ci", Projection(ci))
	mats[2].set_shader_parameter("cf", Projection(ch))
var sc := 1.0
# something bought at a market takes the place of their own weapon
var held: Node3D
var held_id := ""
var held_lv := 0
func hold(id: String, lv := 0):
	if id + str(lv) == held_id: return
	held_id = id + str(lv)
	held_lv = lv if id else 0
	if held: held.queue_free()
	held = null
	if id == "": return
	held = load("res://fxm/w_%s.scn" % id).instantiate()
	held.material_override = held.material_override.duplicate()
	held.material_override.set_shader_parameter("rim", [Vector3.ZERO, Vector3(.25, .3, .36), Vector3(.5, .34, .1), Vector3(.4, .9, 1.1)][lv])
	held.material_override.set_shader_parameter("gild", [0.0, .35, 1.0, 1.0][lv])
	held.material_override.set_shader_parameter("fine", [0.0, 0.0, 0.0, 1.0][lv])
	add_child(held)
func place(x: float, y: float, f: int):
	var m := Vector3(0, (y - ly) / U * .45, (x - lx) * f / U)
	hm = hm + m if m.length() < 4 else Vector3.ZERO
	lx = x
	ly = y
	transform = Transform3D(Basis.from_scale(Vector3(f * sc, sc, sc)), Vector3(x / U, y / U, 0)) * Transform3D(Basis(Vector3.UP, PI / 2 - yaw), Vector3.ZERO)

func at(i: int, off := Vector3.ZERO) -> Vector3:
	return transform * (T * (Q[i] * off + W[i]))
