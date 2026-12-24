extends Node
# renders the opening film, frame by frame. args: step (1 = every frame)
var g: Game
var n := 0
var step := 1
var fade: ColorRect
func ease_(x: float) -> float: return x * x * (3 - 2 * x)
func look(p: Vector3, t: Vector3, fov: float):
	g.cam.projection = Camera3D.PROJECTION_PERSPECTIVE
	g.cam.fov = fov
	g.cam.near = 1.0
	g.cam.far = 1800
	g.cam.look_at_from_position(p, t)
func snap(i: int, len_: int):
	fade.color = Color(0, 0, 0, clampf(maxf(1 - i / 9.0, (i - len_ + 9) / 9.0), 0, 1))
	if i % step == 0:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("/home/claude/gd/film/%04d.jpg" % n, .95)
	n += 1
func pair(a: String, b: String, st: String):
	g.pick = [g.ix[a], g.ix[b]]
	g.stage = st
	await g.need([a, b], st)
	g.f = [g.mk(g.pick[0], 0), g.mk(g.pick[1], 1)]
	g.ents = []
	g.fx = []
	g.shown = false
	g.phase = "fight"
	g.time = 9999
	g.auto = ""
func still_tick(ph: String):
	# bodies move, rules stay out of it
	g.t += 1
	for o in g.f:
		o.keep()
		if o.st == "statue": o.turn = minf(1, o.turn + .0085)
		o.t += 1
		if o.y < 0 or o.vy < 0:
			o.vy += .78
			o.y = minf(0, o.y + o.vy)
			if o.y >= 0: o.vy = 0
		o.x += o.vx
		g.target(o)
	for p in g.fx:
		p.l -= 1
		if not p.star:
			p.x += p.vx
			p.y += p.vy
			p.vy += .4 if p.r <= 12 else -.03
	g.fx = g.fx.filter(func(p): return p.l > 0)
	for i in 2: if g.f[i].st != "statue": g.F3[i].spring(g.f[i].vx * g.f[i].f * .6, g.t + i * 40)
	g.phase = ph
func _ready():
	step = int(OS.get_cmdline_user_args()[0])
	var only := OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else "123456"
	g = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.sv.snd = "off"
	g.sv.cap = false
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.root.visible = false
	var cl := CanvasLayer.new()
	cl.layer = 5
	add_child(cl)
	var cv := Control.new()
	cl.add_child(cv)
	fade = ColorRect.new()
	fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var fl := CanvasLayer.new()
	fl.layer = 6
	add_child(fl)
	fl.add_child(fade)
	var sz := Vector2(1280, 720)
	var CX := Arena.CX
	# 1. the empty room
	if "1" in only:
		for b in g.F3: b.visible = false
		g.arena.open("museum")
		g.arena.env.tonemap_exposure = g.arena.ex
		for i in 120:
			var k := i / 119.0
			var x := CX + 27 * lerpf(2.2, 5.2, ease_(k) * .5 + k * .5)
			look(Vector3(x, 12 - 2 * k, 44 - 8 * k), Vector3(x + 17 - 9 * k, 5.5, 0), 40)
			g.arena.pt.position.x = x + 12
			await snap(i, 120)
	n = 120
	# 2. the arena and its crowd
	if "2" in only:
		await pair("caes", "spar", "arena")
		g.f[0].x = 560
		g.f[1].x = 740
		for i in 60: still_tick("fight")
		for i in 115:
			for q in 2: still_tick("fight")
			g.render(1)
			g.arena.tick(1.0)
			var k := ease_(i / 114.0)
			look(Vector3(CX - 24 + 30 * k, 26 - 17 * k, 84 - 40 * k), Vector3(CX, 11.5 - 1.5 * k, 0), 34)
			await snap(i, 115)
	n = 235
	# 3. the faces
	if "3" in only:
		var ids := []
		for d in g.roster: ids.append(d.id)
		var bg := ColorRect.new()
		bg.color = Color("#1c0a12")
		bg.size = sz
		cv.add_child(bg)
		var ats := []
		var w := 1280 / 9.0
		for i in 54:
			var at := AtlasTexture.new()
			at.atlas = load("res://faces/s_%s.jpg" % ids[i])
			at.region = Rect2(0, 0, 150, 156)
			var t := TextureRect.new()
			t.texture = at
			t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
			t.size = Vector2(w - 6, w * 1.04 - 6)
			t.pivot_offset = t.size / 2
			t.position = Vector2(i % 9 * w + 3, i / 9 * w * 1.04 + 3)
			cv.add_child(t)
			ats.append([at, t])
		for i in 115:
			cv.position.y = -lerpf(0, 6 * w * 1.04 - 720, ease_(clampf((i - 20) / 90.0, 0, 1)))
			bg.position.y = -cv.position.y
			for j in 54:
				var e := clampf((i - j * .85) / 9.0, 0, 1)
				ats[j][1].modulate.a = e
				ats[j][1].scale = Vector2.ONE * (.7 + .3 * (1 - pow(1 - e, 3)))
				var q := (i / 3 + j * 11) % 40
				ats[j][0].region.position = Vector2(q % 8 * 150, q / 8 * 156)
			await snap(i, 115)
		for c in cv.get_children(): c.queue_free()
		cv.position.y = 0
	n = 350
	# 4. stone
	if "4" in only:
		await pair("joan", "napo", "castle")
		g.f[0].x = 545
		g.f[1].x = 755
		g.set_(g.f[1], "daze")
		for i in 70: still_tick("finish")
		for i in 125:
			for q in 2:
				still_tick("finish")
				if i == 18 and q == 0: g.start(g.f[0], "chop")
				if i > 18 and i < 26: g.f[0].vx = 7.0
				elif g.f[0].st == "atk": g.f[0].vx *= .7
				if g.f[0].st == "atk" and g.f[0].t > 44: g.set_(g.f[0], "idle")
			if i == 32:
				g.set_(g.f[1], "statue")
				g.spark(g.f[1].x, -105, Color("#fff6e6"), 40)
				g.f[1].flash = 5
				g.F3[1].look_param("stone", 1)
				g.f[1].turn = 0.0
			if g.f[1].flash > 0 and i % 2 == 0: g.f[1].flash -= 1
			g.render(1)
			g.arena.tick(0.0)
			var k := ease_(clampf(i / 124.0, 0, 1))
			var sh := maxf(0, 1 - absf(i - 33) / 6.0) * .35
			look(Vector3(CX + 2 + 12 * k + randf_range(-sh, sh), 11 + 2 * k + randf_range(-sh, sh), 50 - 21 * k), Vector3(CX + 1 + 7.5 * k, 9.5 + 3 * k, 0), 34)
			await snap(i, 125)
	n = 475
	# 5. history
	if "5" in only:
		await pair("cleo", "caes", "nile")
		g.f[0].x = 650
		g.f[1].x = 2200
		g.f[0].f = 1
		for i in 40: still_tick("end")
		for i in 105:
			if i == 6: g.set_(g.f[0], "win")
			for q in 2: still_tick("end")
			g.render(1)
			g.F3[1].visible = false
			var k := ease_(i / 104.0)
			look(Vector3(CX + 13 - 9 * k, 6 + 3 * k, 34 - 8 * k), Vector3(CX, 11 + 2.2 * k, 0), 36)
			await snap(i, 105)
	n = 580
	# 6. the name
	if "6" in only:
		g.cam.projection = Camera3D.PROJECTION_PERSPECTIVE
		var gr := Gradient.new()
		gr.set_color(0, Color("#5a1422"))
		gr.set_color(1, Color("#12060b"))
		var gt := GradientTexture2D.new()
		gt.gradient = gr
		gt.width = 640
		gt.height = 360
		gt.fill = GradientTexture2D.FILL_RADIAL
		gt.fill_from = Vector2(.5, .5)
		gt.fill_to = Vector2(1.05, .9)
		var b := TextureRect.new()
		b.texture = gt
		b.size = sz
		cv.add_child(b)
		var t := TextureRect.new()
		t.texture = load("res://title_tall.png")
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		t.position = sz * .13
		t.size = sz * .74
		t.pivot_offset = t.size / 2
		cv.add_child(t)
		var wh := ColorRect.new()
		wh.size = sz
		cv.add_child(wh)
		for i in 95:
			var e := clampf((i - 8) / 9.0, 0, 1)
			t.visible = i >= 8
			t.scale = Vector2.ONE * (lerpf(2.4, 1, 1 - pow(1 - e, 3)) + .00035 * i)
			var sh := maxf(0, 1 - absf(i - 17) / 7.0) * 9 if i >= 15 else 0.0
			t.position = sz * .13 + Vector2(randf_range(-sh, sh), randf_range(-sh, sh))
			wh.color = Color(1, .95, .85, maxf(0, .8 - (i - 15) * .07) if i >= 15 else 0.0)
			await snap(i, 95)
	print("frames ", n)
	get_tree().quit()
