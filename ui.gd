extends CanvasLayer
# menus, health bars, captions, touch pad, keyboard and controller
const INK := Color("#1c0a12")
const DEEP := Color("#6d0a1e")
const RED := Color("#b3172b")
const SUN := Color("#ffd02e")
const SKY := Color("#36c5c0")
const WHITE := Color("#fff6e6")
var G: Game
var root := Control.new()
var th := Theme.new()
var ft: Font
var fb: Font
var fx_: Font
var fc: Font
var world := 0
var slot := 0
var did := {}
var dummy_fights := false
var menu := Control.new()
var row: HBoxContainer
var tabs: HBoxContainer
var modes := {}
var side := []
var hud := Hud.new()
var pad := Pad.new()
var msg := Label.new()
var sub := Label.new()
var cap := Label.new()
var tst := PanelContainer.new()
var tq := []
var tt := 0
var mt := 0
var ct := 0
var bar := ProgressBar.new()
var over := PanelContainer.new()
var pausep := PanelContainer.new()
var pausb: Button
var lvlb: Button
var stb: Button
var roomb: Button
var note := Label.new()
var hint := Label.new()
const MODES := [["adv", "Adventure"], ["arcade", "Arcade ladder"], ["title", "World title"], ["daily", "Daily challenge"], ["single", "Single fight"], ["two", "Two players"], ["practice", "Practice"]]
const LV := ["Easy", "Normal", "Hard"]

func box(c: Color, r := 10, b := 0, bc := INK, m := 12) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = c
	s.set_corner_radius_all(r)
	s.set_border_width_all(b)
	s.border_color = bc
	s.content_margin_left = m
	s.content_margin_right = m
	s.content_margin_top = m * .5
	s.content_margin_bottom = m * .5
	return s
func btn(t: String, f: Callable, main := false) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(0, 58)
	b.pressed.connect(func():
		G.snd.play("click")
		f.call())
	paint(b, main)
	return b
func paint(b: Button, on: bool):
	b.add_theme_stylebox_override("normal", box(SUN if on else DEEP, 10, 2))
	b.add_theme_stylebox_override("hover", box(SUN.lightened(.25) if on else DEEP.lightened(.14), 10, 2))
	b.add_theme_stylebox_override("pressed", box(SUN.darkened(.2) if on else DEEP.darkened(.3), 10, 2))
	b.add_theme_stylebox_override("focus", box(Color(0, 0, 0, 0), 10, 4, WHITE))
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]: b.add_theme_color_override(k, INK if on else WHITE)
func lab(l: Label, f: Font, s: int, c := WHITE, o := 8) -> Label:
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", s)
	l.add_theme_color_override("font_color", c)
	if o:
		l.add_theme_color_override("font_outline_color", INK)
		l.add_theme_constant_override("outline_size", o)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l
func place(c: Control, a: Array, o: Array):
	c.anchor_left = a[0]
	c.anchor_top = a[1]
	c.anchor_right = a[2]
	c.anchor_bottom = a[3]
	c.offset_left = o[0]
	c.offset_top = o[1]
	c.offset_right = o[2]
	c.offset_bottom = o[3]
func _ready():
	ft = load("res://fonts/title.woff2")
	fb = load("res://fonts/bold.woff2")
	fx_ = load("res://fonts/body.woff2")
	fc = load("res://fonts/caption.woff2")
	th.default_font = fb
	th.default_font_size = 25
	root.theme = th
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hud.ui = self
	pad.ui = self
	for c in [hud, pad, menu]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		root.add_child(c)
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for q in [[msg, ft, 76, SUN, 18, -90, 20], [sub, fb, 34, WHITE, 10, 24, 80]]:
		lab(q[0], q[1], q[2], q[3], q[4])
		root.add_child(q[0])
		place(q[0], [0, .34, 1, .34], [20, q[5], -20, q[6]])
		q[0].horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	lab(cap, fc, 27, WHITE, 0)
	cap.add_theme_stylebox_override("normal", box(Color(INK, .82), 8, 0, INK, 16))
	root.add_child(cap)
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	place(cap, [.5, 1, .5, 1], [0, -62, 0, -18])
	cap.grow_horizontal = Control.GROW_DIRECTION_BOTH
	cap.visible = false
	build_menu()
	build_over()
	bar.show_percentage = false
	bar.add_theme_stylebox_override("background", box(INK, 8, 2, WHITE))
	bar.add_theme_stylebox_override("fill", box(SUN, 8))
	root.add_child(bar)
	place(bar, [.5, .5, .5, .5], [-170, -10, 170, 10])
	bar.max_value = 1
	bar.visible = false
	root.add_child(tst)
	tst.add_theme_stylebox_override("panel", box(INK, 12, 3, SUN))
	place(tst, [.5, 0, .5, 0], [0, 90, 0, 90])
	tst.grow_horizontal = Control.GROW_DIRECTION_BOTH
	tst.visible = false
	pausb = btn("II", func(): pause(true))
	root.add_child(pausb)
	place(pausb, [.5, 0, .5, 0], [-32, 92, 32, 148])
	build_pause()
	build_gallery()
	gal.visible = false
	get_tree().root.size_changed.connect(func(): hud.queue_redraw())

# ---------- choose a fighter ----------
func build_menu():
	var gr := Gradient.new()
	gr.set_color(0, Color(INK, .88))
	gr.set_color(1, Color(INK, 0))
	var gt := GradientTexture2D.new()
	gt.gradient = gr
	gt.fill_to = Vector2(0, 1)
	var sh := TextureRect.new()
	sh.texture = gt
	sh.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.add_child(sh)
	place(sh, [0, 0, 1, 0], [0, 0, 0, 190])
	var t := TextureRect.new()
	t.texture = load("res://title_wide.png")
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.add_child(t)
	place(t, [0, 0, 1, 0], [0, 14, 0, 82])
	for n in 2:
		var b := btn("", func(): pass)
		b.pressed.connect(func():
			slot = n if n == 0 or G.mode in ["single", "two", "practice"] else 0
			redraw())
		b.alignment = HORIZONTAL_ALIGNMENT_CENTER
		menu.add_child(b)
		place(b, [n, 0, n, 0], [16 if n == 0 else -336, 92, 336 if n == 0 else -16, 160])
		b.add_theme_font_size_override("font_size", 27)
		var l := lab(Label.new(), fx_, 22, WHITE, 6)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.horizontal_alignment = b.alignment
		l.add_theme_stylebox_override("normal", box(Color(INK, .72), 10, 0, INK, 12))
		menu.add_child(l)
		place(l, [n, 0, n, 0], [16 if n == 0 else -336, 166, 336 if n == 0 else -16, 170])
		side.append([b, l])
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(Color(RED, .96), 0, 0, INK, 14))
	menu.add_child(p)
	place(p, [0, 1, 1, 1], [0, -356, 0, 0])
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	p.add_child(v)
	tabs = HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 8)
	v.add_child(scroll(tabs, 58))
	for i in G.D.worlds.size():
		var b := btn("", func():
			world = i
			redraw())
		tabs.add_child(b)
	row = HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	v.add_child(scroll(row, 142))
	var m := HBoxContainer.new()
	m.add_theme_constant_override("separation", 8)
	v.add_child(scroll(m, 58))
	for q in MODES:
		var b := btn(q[1], func():
			G.mode = q[0]
			G.ladder = []
			if not G.mode in ["single", "two", "practice"]: slot = 0
			redraw())
		modes[q[0]] = b
		m.add_child(b)
	lvlb = btn("", func():
		G.lvl = (G.lvl + 1) % 3
		redraw())
	stb = btn("", func():
		var l := ["home", "random"]
		for a in G.D.arenas: l.append(a[0])
		G.spot = l[(l.find(G.spot) + 1) % l.size()]
		redraw()
		G.refresh())
	var b2 := HBoxContainer.new()
	b2.add_theme_constant_override("separation", 8)
	v.add_child(b2)
	b2.add_child(lvlb)
	b2.add_child(stb)
	roomb = btn("Statue room", func(): if not G.loading: G.enter_room())
	b2.add_child(roomb)
	fitb = btn("", func():
		var id: String = G.roster[G.pick[slot]].id
		var k := (int(G.sv.fit.get(id, 0)) + 1) % 3
		if not G.fit_open(id, k):
			toast("", "Win 3 fights with " + G.roster[G.pick[slot]].name, "Gold and black outfit")
			k = 0
		G.sv.fit[id] = k
		G.save()
		for i in 2: G.wear(i)
		redraw())
	b2.add_child(fitb)
	armb = btn("", func():
		G.next_arm(slot)
		G.snd.play("clang", .6)
		redraw()
		var w: Dictionary = G.adv.wdat(G.arm_of(slot))
		say_note((w.name + ": " + w.up) if w else "Their own weapon. Markets in the adventure sell %d more." % (G.adv.A.weapons.size() - G.sv.wp.size())))
	b2.add_child(armb)
	storb = btn("", func(): G.adv.show_rivals())
	b2.add_child(storb)
	b2.add_child(btn("Settings", func(): pause(true)))
	note.add_theme_font_override("font", fx_)
	note.add_theme_font_size_override("font_size", 22)
	note.add_theme_color_override("font_color", WHITE)
	note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	note.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.autowrap_mode = TextServer.AUTOWRAP_WORD
	b2.add_child(note)
	var go := btn("Fight", func():
		if not G.loading:
			if G.mode == "adv": G.adv.show_camp()
			else: G.begin_match(), true)
	go.custom_minimum_size = Vector2(190, 58)
	go.add_theme_font_size_override("font_size", 32)
	b2.add_child(go)
	go.name = "Go"
	go.ready.connect(func(): go.grab_focus.call_deferred())
func scroll(c: Control, h: int) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.custom_minimum_size = Vector2(0, h)
	s.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	s.scroll_deadzone = 14
	s.follow_focus = true
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if c is BoxContainer: c.alignment = BoxContainer.ALIGNMENT_CENTER
	s.add_child(c)
	return s
func redraw():
	var W: Array = G.D.worlds
	for i in W.size():
		var b: Button = tabs.get_child(i)
		var o := 0
		for x in W[i][2]: if G.is_open(x): o += 1
		b.text = "%s %d/%d%s" % [W[i][1], o, W[i][2].size(), "  ★" if G.sv.tr.has(W[i][0]) else ""]
		paint(b, i == world)
	for c in row.get_children():
		row.remove_child(c)
		c.queue_free()
	heads.clear()
	for id in W[world][2]: row.add_child(card(id))
	for k in modes: paint(modes[k], k == G.mode)
	lvlb.text = LV[G.lvl]
	storb.text = "Rivals %d/%d" % [G.rfound(), G.adv.A.rivals.size()] if G.adv else "Rivals"
	roomb.text = "Statue room %d/%d" % [G.sv.own.size(), G.roster.size()]
	var sn := "Rival's home"
	if G.spot == "random": sn = "Random arena"
	for a in G.D.arenas: if a[0] == G.spot: sn = a[1]
	stb.text = "Arena: " + sn
	var two := G.mode in ["single", "two", "practice"]
	fitb.disabled = slot == 1 and G.mode != "two"
	fitb.text = "Outfit: " + G.FITS[G.fit_of(slot)].to_lower()
	armb.disabled = G.mode in ["adv", "daily"] or slot == 1 and G.mode != "two"
	armb.text = "Weapon: " + str(G.adv.wname(G.arm_of(slot))).to_lower() if G.adv else "Weapon"
	for n in 2:
		var d: Dictionary = G.roster[G.pick[n]]
		var b: Button = side[n][0]
		var l: Label = side[n][1]
		b.text = ("P%d  " % (n + 1) if G.mode == "two" else "") + d.name
		l.text = "%s\n%s: %s\n%s: %s" % [d.who, d.sp, G.D.desc[d.id][0], d.su, G.D.desc[d.id][1]]
		if n and not two:
			b.text = {adv = "The Curator", arcade = "Seven rivals", title = "Three rivals", daily = "Today's rival"}[G.mode]
			l.text = "He turns great people into statues. Walk, fight, talk, and get them back." if G.mode == "adv" else "Six random rivals, then a dictator." if G.mode == "arcade" else ("Beat %s, then its champion." % W[world][1] if G.mode == "title" else G.roster[G.today().i].name + ". " + G.today().r[1])
		paint(b, two and slot == n)
	var s := G.streak()
	note.text = {adv = G.adv.progress() if G.adv else "", arcade = "Beat seven rivals to see your ending.", title = "Win the trophy for %s." % W[world][1], daily = ("Won today. " if G.sv.day == G.day_key() else "") + "Streak: %d. Every third day opens a fighter." % s, single = "Tap a name above, then pick a fighter.", two = "Share one keyboard, or use two controllers.", practice = "Your Super bar stays full."}[G.mode]
	var go: Button = menu.find_child("Go", true, false)
	if go: go.text = "Fight" if G.mode != "adv" else "Play"
	pad.queue_redraw()
func card(id: String) -> Control:
	var d: Dictionary = G.roster[G.ix[id]]
	var o := G.is_open(id)
	var b := Button.new()
	b.custom_minimum_size = Vector2(240 if not o else 128, 138)
	var me: bool = G.roster[G.pick[slot]].id == id
	for k in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(k, box(Color(d.bg) if o else INK, 10, 5 if me else 2, SUN if me else INK))
	b.add_theme_stylebox_override("focus", box(Color(0, 0, 0, 0), 10, 4, WHITE))
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	var t := TextureRect.new()
	if o:
		var at := AtlasTexture.new()
		at.atlas = load("res://faces/s_%s.jpg" % id)
		at.region = Rect2(0, 0, 150, 156)
		t.texture = at
		heads.append(at)
	else: t.texture = load("res://faces/%s.jpg" % id)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(t)
	place(t, [0, 0, 0, 0], [6, 6, 122, 132])
	if not o: t.modulate = Color(.16, .13, .18)
	var l := lab(Label.new(), fb, 21, WHITE, 7)
	b.add_child(l)
	if o:
		l.text = d.name
		place(l, [0, 1, 1, 1], [4, -34, -4, -5])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.clip_text = true
		if d.name.length() > 13: l.add_theme_font_size_override("font_size", 17)
	else:
		l.text = d.name + "\n" + G.D.unlock.get(id, "")
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		place(l, [0, 0, 1, 1], [126, 8, -6, -6])
	if G.sv.own.has(id):
		var q := lab(Label.new(), fb, 18, SUN, 6)
		q.text = "Statue %d" % G.sv.own[id]
		b.add_child(q)
		place(q, [0, 0, 1, 0], [10, 6, -6, 30])
	b.pressed.connect(func():
		G.snd.play("click")
		if not o:
			toast("", G.D.unlock.get(id, ""))
			return
		G.pick[slot] = G.ix[id]
		if slot == 0 and G.pick[1] == G.pick[0]: G.pick[1] = G.ix.caes if id != "caes" else G.ix.cleo
		redraw()
		G.refresh())
	return b

# ---------- results, endings, pause ----------
var ob := {}
func build_over():
	root.add_child(over)
	over.add_theme_stylebox_override("panel", box(Color(INK, .93), 16, 3, SUN, 26))
	place(over, [.5, .5, .5, .5], [0, 0, 0, 0])
	over.grow_horizontal = Control.GROW_DIRECTION_BOTH
	over.grow_vertical = Control.GROW_DIRECTION_BOTH
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	over.add_child(v)
	for q in [["t", ft, 40, SUN], ["q", fb, 28, WHITE], ["s", fx_, 21, SKY], ["f", fx_, 24, WHITE], ["u", fb, 25, SUN]]:
		var l := lab(Label.new(), q[1], q[2], q[3], 0)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.custom_minimum_size.x = 640
		v.add_child(l)
		ob[q[0]] = l
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 12)
	v.add_child(h)
	ob.n = btn("Next fight", func():
		over.visible = false
		if G.phase == "ending": G.menu()
		else: G.after_match(), true)
	ob.b = btn("Fighters", func():
		over.visible = false
		G.menu())
	h.add_child(ob.n)
	ob.r = btn("See the statue", func():
		over.visible = false
		G.enter_room(G.won))
	h.add_child(ob.r)
	h.add_child(ob.b)
	over.visible = false
func result():
	var w := G.win
	var me := w.n == 0 or G.mode == "two"
	var last := G.climb() and me and G.top_rung()
	var day := G.mode == "daily" and me
	ob.t.text = "You hold the title" if last and G.mode == "title" else ("Daily challenge won" if day else ("Champion of history" if last else w.d.name + " wins"))
	var q: Array = w.quote if w.quote.size() else w.d.q[0]
	ob.q.text = "“" + q[0] + "”"
	ob.s.text = q[1]
	ob.f.text = w.d.fact
	var l := []
	for id in G.fresh: l.append(G.roster[G.ix[id]].name)
	G.fresh.clear()
	ob.u.text = "Unlocked: " + ", ".join(l)
	ob.u.visible = l.size() > 0
	ob.n.text = "Done" if day or last and G.mode == "title" else ("See your ending" if last else (("Next fight" if me else "Try again") if G.climb() else "Rematch"))
	ob.b.visible = true
	ob.r.visible = G.won >= 0 and G.f[1].st == "statue"
	over.visible = true
	refit(over)
	ob.n.grab_focus()
func ending(id: String):
	G.phase = "ending"
	show_phase()
	var e: Array = G.D.ending[id]
	G.sv.ends[id] = 1
	G.save()
	ob.t.text = G.roster[G.ix[id]].name
	ob.q.text = e[0]
	ob.s.text = "What really happened"
	ob.f.text = e[1]
	ob.u.visible = false
	ob.n.text = "Done"
	ob.b.visible = false
	ob.r.visible = false
	over.visible = true
	refit(over)
	ob.n.grab_focus()
var pv: VBoxContainer
func build_pause():
	root.add_child(pausep)
	pausep.add_theme_stylebox_override("panel", box(Color(INK, .95), 16, 3, SUN, 26))
	place(pausep, [.5, .5, .5, .5], [0, 0, 0, 0])
	pausep.grow_horizontal = Control.GROW_DIRECTION_BOTH
	pausep.grow_vertical = Control.GROW_DIRECTION_BOTH
	pausep.visible = false
	pv = VBoxContainer.new()
	pv.add_theme_constant_override("separation", 10)
	pausep.add_child(pv)
func pause(on: bool):
	G.paused = on
	pausep.visible = on
	pad.reset()
	if not on: return
	for c in pv.get_children():
		pv.remove_child(c)
		c.queue_free()
	var g := G.phase != "select"
	var l := lab(Label.new(), ft, 36, SUN, 0)
	l.text = "Paused" if g else "Settings"
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.custom_minimum_size.x = 460
	pv.add_child(l)
	var again := func(): pause(true)
	pv.add_child(btn("Sound: " + {all = "everything", fx = "effects only", off = "off"}[G.sv.snd], func():
		G.sv.snd = {all = "fx", fx = "off", off = "all"}[G.sv.snd]
		G.snd.set_mode(G.sv.snd)
		G.save()
		again.call()))
	pv.add_child(btn("Captions: " + ("on" if G.sv.cap else "off"), func():
		G.sv.cap = not G.sv.cap
		G.save()
		again.call()))
	if OS.has_feature("mobile"): pv.add_child(btn("Vibration: " + ("on" if G.sv.vib else "off"), func():
		G.sv.vib = not G.sv.vib
		G.save()
		again.call()))
	pv.add_child(btn("Graphics: " + {auto = "automatic", high = "high", light = "light"}[G.sv.gfx] + (" (next start)" if gfxch else ""), func():
		G.sv.gfx = {auto = "high", high = "light", light = "auto"}[G.sv.gfx]
		gfxch = true
		G.save()
		again.call()))
	pv.add_child(btn("Camera: " + ("moves in for big moments" if G.sv.cine else "stays still"), func():
		G.sv.cine = not G.sv.cine
		G.save()
		again.call()))
	if g and G.mode == "adv": pv.add_child(btn("Weapon: " + G.adv.wname(G.adv.S.eq), func():
		G.adv.next_arm()
		again.call()))
	if g and G.mode == "practice": pv.add_child(btn("Rival: " + ("fights back" if dummy_fights else "stands still"), func():
		dummy_fights = not dummy_fights
		G.f[1].I.clear()
		again.call()))
	if not g: pv.add_child(btn("Watch the intro", func():
		pause(false)
		intro()))
	if g: pv.add_child(btn("Leave adventure" if G.mode == "adv" else "Leave fight", func():
		pause(false)
		G.menu()))
	if not OS.has_feature("mobile"): pv.add_child(btn("Quit game", func(): get_tree().quit()))
	var b := btn("Back to the fight" if g else "Done", func(): pause(false), true)
	pv.add_child(b)
	refit(pausep)
	b.grab_focus()
var gfxch := false
var fitb: Button
var armb: Button
var storb: Button
var noted := ""
func say_note(t: String):
	note.text = t
# the portraits in the picker breathe and blink: 40 pictures, 10 a second
var heads := []
func _process(_d):
	reel()
	if not menu.visible: return
	var k := int(Time.get_ticks_msec() / 100) % 40
	for i in heads.size():
		var q := (k + i * 11) % 40
		heads[i].region.position = Vector2(q % 8 * 150, q / 8 * 156)

# a box that held longer text keeps its old width. this lets it shrink, still centered
func refit(c: Control):
	c.offset_left = 0
	c.offset_right = 0
	if c.anchor_top == c.anchor_bottom and c != cap: c.offset_bottom = c.offset_top
func show_phase():
	var s := G.phase == "select"
	var fight := not G.phase in ["select", "over", "ending", "load", "gallery", "scene", "camp"]
	if gal: gal.visible = G.phase == "gallery"
	safe()
	menu.visible = s
	hud.visible = fight
	pausb.visible = fight
	pad.visible = fight and (pad.touch or not pad.run().is_empty())
	pad.reset()
	if s:
		msg.text = ""
		sub.text = ""
		over.visible = false
		redraw()
		var go := menu.find_child("Go", true, false)
		if go: go.grab_focus()
	if G.phase == "over": result()
func load_bar(v: float):
	bar.visible = v >= 0
	bar.value = v
func say(a: String, b: String, n: int):
	msg.text = a
	sub.text = b
	mt = n
	msg.add_theme_font_size_override("font_size", 76 if a.length() < 16 else 54)
func cc(a: String, n: int):
	cap.text = "[" + a + "]"
	refit(cap)
	var up := 118 if G.phase == "gallery" else (int(root.size.y) - 98 if G.adv and (G.adv.talkp.visible or G.adv.card.visible) else 0)
	cap.offset_top = -62 - up
	cap.offset_bottom = -18 - up
	cap.visible = true
	ct = n
func toast(id: String, t := "", h := "How to unlock"):
	tq.append([id, t, h])
	if tt <= 0: next_toast()
func next_toast():
	if tq.is_empty():
		tst.visible = false
		tt = 0
		return
	var q: Array = tq.pop_front()
	for c in tst.get_children():
		tst.remove_child(c)
		c.queue_free()
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	tst.add_child(h)
	if q[0]:
		var r := TextureRect.new()
		r.texture = load("res://faces/%s.jpg" % q[0])
		r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		r.custom_minimum_size = Vector2(66, 68)
		h.add_child(r)
	var l := lab(Label.new(), fb, 26, WHITE, 0)
	l.text = "New fighter\n" + G.roster[G.ix[q[0]]].name if q[0] else q[2] + "\n" + q[1]
	h.add_child(l)
	tst.visible = true
	refit(tst)
	tt = 180
func tick():
	if cap.visible and G.adv.talkp.visible and cap.offset_bottom > -120: ct = mini(ct, 1)
	if mt > 0:
		mt -= 1
		if mt == 0:
			msg.text = ""
			sub.text = ""
	if ct > 0:
		ct -= 1
		if ct == 0: cap.visible = false
	if tt > 0:
		tt -= 1
		if tt == 0: next_toast()
func frame():
	if hud.visible: hud.queue_redraw()
	# big words drop to the lower third while the camera is close
	var dy: float = root.size.y * .33 * (0.0 if G.adv.stops.on() else G.cw)
	msg.position.y = root.size.y * .34 - 90 + dy
	sub.position.y = root.size.y * .34 + 24 + dy
	var cl: float = 0.0 if G.adv.stops.on() else G.cw
	pausb.modulate.a = 1 - cl
	pad.modulate.a = 1 - cl

# ---------- input ----------
const K1 := {KEY_A: "l", KEY_D: "r", KEY_W: "u", KEY_S: "d", KEY_F: "p", KEY_G: "k", KEY_H: "b", KEY_R: "s", KEY_T: "x", KEY_Y: "t", KEY_E: "a"}
const K2 := {KEY_LEFT: "l", KEY_RIGHT: "r", KEY_UP: "u", KEY_DOWN: "d", KEY_K: "p", KEY_L: "k", KEY_J: "b", KEY_O: "s", KEY_P: "x", KEY_I: "t"}
const JB := {JOY_BUTTON_DPAD_LEFT: "l", JOY_BUTTON_DPAD_RIGHT: "r", JOY_BUTTON_DPAD_UP: "u", JOY_BUTTON_DPAD_DOWN: "d", JOY_BUTTON_X: "p", JOY_BUTTON_A: "k", JOY_BUTTON_RIGHT_SHOULDER: "b", JOY_BUTTON_LEFT_SHOULDER: "b", JOY_BUTTON_Y: "s", JOY_BUTTON_B: "t", JOY_BUTTON_RIGHT_STICK: "a"}
var ax := {}
func act(n: int, k: String, on: bool):
	if k in ["l", "r", "u", "d", "b"]: G.inp[n][k] = int(on)
	elif k == "j": G.adv.jump(on)
	elif k == "a":
		if on: G.adv.ally()
	elif on: G.press(n, k)
# ---------- the picture of a scene: bars, a name, a line, one tap to go on ----------
class Tale extends Control:
	var ui
	func skip_box() -> Rect2: return Rect2(size.x - 170, 18, 146, 58)
	func _gui_input(e: InputEvent):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			if skip_box().grow(14).has_point(e.position): ui.G.tale_end()
			else: ui.G.tale_next()
			accept_event()
	func _process(_d): if visible: queue_redraw()
	func _draw():
		var T: Dictionary = ui.G.tale
		if T.is_empty() or not T.has("s"): return
		var h := minf(size.y * .1, 84)
		draw_rect(Rect2(0, 0, size.x, h), ui.INK)
		var s: String = T.s
		var z := 38
		var W := minf(size.x - 120, 1080)
		var n: float = ui.fc.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_CENTER, W, z).y
		var bh: float = maxf(h, n + 74 + (84 if T.small else 0))
		for i in 12: draw_rect(Rect2(0, size.y - bh - 12 * (i + 1), size.x, 12), Color(ui.INK, .8 * (1 - (i + 1) / 13.0)))
		draw_rect(Rect2(0, size.y - bh, size.x, bh), Color(ui.INK, .94))
		draw_string(ui.ft, Vector2(28, h * .5 + 12), T.head, HORIZONTAL_ALIGNMENT_LEFT, size.x - 220, 32, ui.SUN)
		var y := size.y - bh + 36
		draw_string(ui.fb, Vector2(0, y), T.o.d.name, HORIZONTAL_ALIGNMENT_CENTER, size.x, 27, ui.SUN)
		draw_multiline_string(ui.fc, Vector2((size.x - W) / 2, y + 40), s, HORIZONTAL_ALIGNMENT_CENTER, W, z, -1, ui.WHITE)
		if T.small: draw_multiline_string(ui.fx_, Vector2((size.x - W) / 2, size.y - 62), "What really happened: " + T.small, HORIZONTAL_ALIGNMENT_CENTER, W, 25, -1, ui.SKY)
		var b := skip_box()
		draw_style_box(ui.box(ui.DEEP, 10, 2, ui.WHITE), b)
		draw_string(ui.fb, b.position + Vector2(0, 38), "Skip", HORIZONTAL_ALIGNMENT_CENTER, b.size.x, 26, ui.WHITE)
var talev: Tale
func taleon(on: bool):
	if talev == null:
		talev = Tale.new()
		talev.ui = self
		root.add_child(talev)
		talev.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	talev.visible = on
	talev.move_to_front()
	pad.reset()
	if on:
		cap.visible = false
		tst.move_to_front()
	G.adv.purse_l.visible = not on and G.mode == "adv" and G.phase != "camp"
	pausb.visible = not on and hud.visible
	pad.visible = not on and hud.visible and (pad.touch or not pad.run().is_empty())
func _input(e: InputEvent):
	if G == null: return
	if G.tale:
		var go: bool = e is InputEventKey and e.pressed and not e.echo or e is InputEventJoypadButton and e.pressed
		if go:
			if e is InputEventKey and e.physical_keycode == KEY_ESCAPE or e is InputEventJoypadButton and e.button_index == JOY_BUTTON_B: G.tale_end()
			else: G.tale_next()
			get_viewport().set_input_as_handled()
		return
	var playing := hud.visible and not G.paused
	if e is InputEventKey and not e.echo:
		var c: int = e.physical_keycode
		if e.pressed and G.phase == "gallery" and c in [KEY_ESCAPE, KEY_LEFT, KEY_RIGHT]:
			if c == KEY_ESCAPE: G.menu()
			else: G.visit(G.gi + (1 if c == KEY_RIGHT else -1))
			get_viewport().set_input_as_handled()
			return
		if e.pressed and c == KEY_ESCAPE and (hud.visible or pausep.visible):
			pause(not G.paused)
			get_viewport().set_input_as_handled()
			return
		if e.pressed and c in [KEY_F11]: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
		if c == KEY_SPACE and playing and pad.run():
			var j: String = pad.main_key()
			act(0, j, e.pressed)
			if e.pressed: pad.held[j] = true
			else: pad.held.erase(j)
			get_viewport().set_input_as_handled()
		if K1.has(c) and (playing or not e.pressed): act(0, K1[c], e.pressed)
		if K2.has(c) and (playing or not e.pressed):
			if G.mode == "two": act(1, K2[c], e.pressed)
			elif c in [KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN]: act(0, K2[c], e.pressed)
		if playing and (K1.has(c) or K2.has(c)): get_viewport().set_input_as_handled()
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.device != InputEvent.DEVICE_ID_EMULATION and playing and pad.run():
		var t := InputEventScreenTouch.new()
		t.index = 90
		t.position = e.position
		t.pressed = e.pressed
		pad.feed(t)
	if e is InputEventJoypadButton and e.button_index == JOY_BUTTON_A and playing and pad.run() and pad.run().k == "r":
		act(0, "j", e.pressed)
		get_viewport().set_input_as_handled()
	elif e is InputEventJoypadButton:
		var n := mini(1, e.device) if G.mode == "two" else 0
		if e.pressed and e.button_index == JOY_BUTTON_START and (hud.visible or pausep.visible): pause(not G.paused)
		elif JB.has(e.button_index) and (playing or not e.pressed):
			act(n, JB[e.button_index], e.pressed)
			get_viewport().set_input_as_handled()
	if e is InputEventJoypadMotion and playing:
		var n := mini(1, e.device) if G.mode == "two" else 0
		if e.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
			var q := ["l", "r"] if e.axis == JOY_AXIS_LEFT_X else ["u", "d"]
			for i in 2:
				var on: bool = e.axis_value < -.45 if i == 0 else e.axis_value > .45
				var id := str(n, q[i])
				if ax.get(id, false) != on:
					ax[id] = on
					act(n, q[i], on)
		if e.axis == JOY_AXIS_TRIGGER_RIGHT and e.axis_value > .6: act(n, "x", true)
	if (e is InputEventScreenTouch or e is InputEventScreenDrag) and not pad.touch:
		pad.touch = true
		show_phase() if hud.visible else null
	if playing and (e is InputEventScreenTouch or e is InputEventScreenDrag): pad.feed(e)
func _notification(w):
	if w == NOTIFICATION_APPLICATION_PAUSED or w == NOTIFICATION_WM_GO_BACK_REQUEST:
		if hud and hud.visible: pause(true)
		elif w == NOTIFICATION_WM_GO_BACK_REQUEST and G and G.phase == "gallery": G.menu()

class Pad extends Control:
	var ui
	var touch := DisplayServer.is_touchscreen_available() and OS.has_feature("mobile")
	var own := {}
	var held := {}
	const B := {p = [-250, -118, 62, "Punch"], k = [-112, -118, 62, "Kick"], b = [-385, -90, 54, "Block"], s = [-190, -248, 52, "Special"], x = [-68, -248, 52, "Super"], t = [-312, -222, 48, "Throw"], a = [-432, -214, 46, "Ally"]}
	# rides need one big button, escapes need two
	const R1 := {j = [176, -176, 112, "Jump"]}
	const R3 := {l = [112, -150, 84, "Left"], r = [300, -150, 84, "Right"], p = [-160, -160, 108, "Faster"]}
	const R4 := {p = [-160, -160, 112, "Fire"]}
	const R5 := {b = [-160, -160, 112, "Freeze"]}
	func main_key() -> String: return {c = "p", s = "p", h = "b"}.get(run().get("k", ""), "j")
	func sticky() -> bool: return run().is_empty() or run().k in ["s", "h"]
	const R2 := {j = [176, -176, 112, "Jump"], p = [-130, -130, 74, "Punch"]}
	func run() -> Dictionary:
		if not ui.G or ui.G.mode != "adv" or not ui.G.adv: return {}
		var q: Dictionary = ui.G.adv.run
		return q if q.get("k", "") in ["r", "e", "c", "s", "h"] else {}
	func set_() -> Dictionary:
		var q := run()
		return B if q.is_empty() else {r = R1, e = R2, c = R3, s = R4, h = R5}[q.k]
	func on_ally() -> bool: return ui.G and ui.G.mode == "adv" and ui.G.f.size() > 1 and ui.G.adv.helpers().size() > 0
	func c0() -> Vector2: return Vector2(150, size.y - 150)
	func pos(k: String) -> Vector2: return Vector2(wrapf(set_()[k][0], 0, size.x), size.y + set_()[k][1])
	func reset():
		own.clear()
		held.clear()
		if ui and ui.G: for k in ["l", "r", "u", "d", "b"]: ui.G.inp[0][k] = 0
		queue_redraw()
	func feed(e):
		var p: Vector2 = get_viewport().get_canvas_transform().affine_inverse() * e.position
		if e is InputEventScreenTouch:
			if e.pressed:
				if run() and run().k in ["r", "e"]:
					# a tap anywhere jumps, unless it is the punch button
					if p.y > size.y * .22:
						var k := "p" if run().k == "e" and p.distance_to(pos("p")) < R2.p[2] + 20 else "j"
						own[e.index] = k
						ui.act(0, k, true)
						held[k] = true
				elif sticky() and p.x < size.x * .42 and p.y > size.y * .3: own[e.index] = "stick"
				else:
					var best := ""
					var bd := 1e9
					var B := set_()
					for k in B:
						if k == "a" and not on_ally(): continue
						var d: float = p.distance_to(pos(k)) - B[k][2]
						if d < bd:
							bd = d
							best = k
					if bd < 26:
						own[e.index] = best
						ui.act(0, best, true)
						held[best] = true
			elif own.has(e.index):
				var k: String = own[e.index]
				own.erase(e.index)
				if k == "stick": for q in ["l", "r", "u", "d"]: set_dir(q, false)
				else:
					ui.act(0, k, false)
					held.erase(k)
		if own.get(e.index, "") == "stick":
			var v := p - c0()
			var on := v.length() > 22
			set_dir("l", on and v.x < -absf(v.y) * .45)
			set_dir("r", on and v.x > absf(v.y) * .45)
			set_dir("u", on and v.y < -absf(v.x) * .6)
			set_dir("d", on and v.y > absf(v.x) * .6)
		queue_redraw()
	func set_dir(k: String, v: bool):
		ui.act(0, k, v)
		if v: held[k] = true
		else: held.erase(k)
	func _draw():
		var c := c0()
		var B := set_()
		var free := sticky()
		if free:
			draw_circle(c, 118, Color(ui.INK, .42))
			draw_arc(c, 118, 0, TAU, 64, Color(ui.WHITE, .5), 3, true)
		for q in [] if not free else [["l", Vector2(-1, 0)], ["r", Vector2(1, 0)], ["u", Vector2(0, -1)], ["d", Vector2(0, 1)]]:
			var d: Vector2 = q[1]
			var n := Vector2(-d.y, d.x)
			draw_colored_polygon(PackedVector2Array([c + d * 98, c + d * 62 + n * 24, c + d * 62 - n * 24]), ui.SUN if held.has(q[0]) else Color(ui.WHITE, .75))
		for k in B:
			if k == "a" and not on_ally(): continue
			var p := pos(k)
			var r: float = B[k][2]
			var full: bool = run() or ui.G and ui.G.f.size() and ui.G.f[0].en >= (100 if k == "x" else (25 if k == "s" else 0))
			if run() and run().k == "c" and k == "p": full = ui.G.f[0].en >= 18
			if run() and run().k == "s": full = run().cd == 0
			if k == "a": full = ui.G.adv.ally_t <= 0
			var col: Color = {p = ui.RED, k = ui.RED, b = Color("#1f6a80"), s = Color("#b06a10"), x = Color("#b02a88"), t = Color("#4a3a6a"), a = Color("#2f7a4a"), j = Color("#1f6a80"), l = Color("#1f6a80"), r = Color("#1f6a80"), u = Color("#1f6a80"), d = Color("#1f6a80")}[k]
			draw_circle(p, r, Color(col.lightened(.3) if held.has(k) else col, .82 if full else .35))
			if k == "j" and ui.G.adv.jump_now():
				draw_circle(p, r, Color(ui.SUN, .95))
				draw_arc(p, r + 10, 0, TAU, 64, ui.SUN, 8, true)
			draw_arc(p, r, 0, TAU, 48, Color(ui.WHITE, .8 if full else .3), 3, true)
			if k == "a" and not full: draw_arc(p, r - 5, -PI / 2, -PI / 2 + TAU * (1 - float(ui.G.adv.ally_t) / ui.G.adv.ally_max()), 40, ui.SUN, 6, true)
			var z := 46 if k == "j" or r > 100 else (32 if r > 76 else 25)
			var w: float = ui.fb.get_string_size(B[k][3], HORIZONTAL_ALIGNMENT_LEFT, -1, z).x
			draw_string(ui.fb, p + Vector2(-w / 2, z * .33), B[k][3], HORIZONTAL_ALIGNMENT_LEFT, -1, z, ui.INK if k == "j" and ui.G.adv.jump_now() else Color(ui.WHITE, 1.0 if full else .5))

class Hud extends Control:
	var ui
	var lag := [100.0, 100.0]
	func txt(p: Vector2, s: String, z: int, c: Color, f: Font, al := 0):
		var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, z).x
		if al == 1: p.x -= w / 2
		if al == 2: p.x -= w
		draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, 8, ui.INK)
		draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, c)
	func _draw():
		var G: Game = ui.G
		if G.f.size() < 2 or G.tale: return
		if G.cw > .02 and not G.adv.stops.on():
			var h: float = minf(size.y * .09, 76) * G.cw
			draw_rect(Rect2(0, 0, size.x, h), ui.INK)
			draw_rect(Rect2(0, size.y - h, size.x, h), ui.INK)
		if G.cw > .5 and not G.adv.stops.on():
			if G.phase == "intro": card(G)
			# words go under the picture instead of over a face
			for f in G.f.slice(0, 2):
				if f.said > 0 and f.quote.size() and G.phase != "ko": say_low(G, f)
			return
		var m := size.x / 2
		var L := minf(520, m - 80)
		var walk := G.phase == "walk"
		for n in (1 if walk else 2):
			var f := G.f[n]
			var s := 1 if n else -1
			var x0 := m + s * 52
			lag[n] = maxf(f.hp, lag[n] - .5) if lag[n] > f.hp else f.hp
			var R := func(y, h, v, c): draw_rect(Rect2(x0 if n else x0 - L * v, y, L * v, h), c)
			draw_rect(Rect2((x0 if n else x0 - L) - 4, 22, L + 8, 36), ui.INK)
			R.call(26, 28, 1.0, Color("#3a1420"))
			R.call(26, 28, lag[n] / 100.0, Color("#fff6e6"))
			R.call(26, 28, f.hp / 100.0, ui.SUN if f.hp > 30 else Color("#ff5a3a"))
			draw_rect(Rect2((x0 if n else x0 - L * .7) - 3, 62, L * .7 + 6, 16), ui.INK)
			var full := f.en >= 100
			draw_rect(Rect2(x0 if n else x0 - L * .7 * f.en / 100, 65, L * .7 * f.en / 100, 10), Color("#ff7ad0") if full and G.t % 20 < 14 else ui.SKY)
			for q in [.25, .5, .75]: draw_rect(Rect2(x0 + s * L * .7 * q - 1, 65, 2, 10), ui.INK)
			txt(Vector2(x0 + s * L, 106), f.d.name, 32, ui.WHITE, ui.fb, 2 if n else 0)
			for w in (0 if G.mode == "adv" else 2):
				var c := Vector2(x0 + s * (L * .78 + w * 28), 70)
				draw_circle(c, 10, ui.INK)
				if f.wins > w: draw_circle(c, 7, ui.SUN)
			if f.combo > 1: txt(Vector2(26 if n == 0 else size.x - 26, 210), "%d hits" % f.combo, 46, ui.SUN, ui.ft, 2 if n else 0)
		if walk:
			for k in range(2, 0 if G.adv.stops.on() else mini(4, G.f.size())):
				var o := G.f[k]
				if o.st == "gone" or o.y < -200: continue
				var q := G.cam.unproject_position(G.F3[k].at(4, Vector3(0, 2.6, 0)))
				draw_rect(Rect2(q.x - 45, q.y - 8, 90, 11), ui.INK)
				draw_rect(Rect2(q.x - 43, q.y - 6, 86 * maxf(0, o.hp) / 100, 7), Color("#e8dcc0"))
			pad_tick()
			if G.adv.stops.on():
				G.adv.stops.hud(self)
				return
			if G.adv.go_t > 0 and not G.adv.gate and G.t % 40 < 28: txt(Vector2(size.x - 40, size.y * .45), "Go  >", 54, ui.SUN, ui.ft, 2)
			return
		txt(Vector2(m, 62), str(maxi(0, ceili(G.time / 60.0))) if G.mode != "practice" else "∞", 44, ui.WHITE, ui.ft, 1)
		for n in 2: bubble(G, n)
		if G.mode == "practice" and G.phase == "fight":
			txt(Vector2(m, 190), "Down + Punch: uppercut.  Down + Kick: sweep.  Block + direction: dodge.  Block just before a hit lands: counter.", 24, ui.WHITE, ui.fb, 1)
		elif not ui.pad.visible and G.rnd == 1 and G.phase in ["intro", "fight"] and G.time > 60 * 50:
			txt(Vector2(m, size.y - 84), "WASD move   F punch   G kick   H block   R special   T super   Y throw" + ("   E ally" if G.mode == "adv" else "") + ("   |   P2: arrows, K L J O P I" if G.mode == "two" else ""), 24, ui.WHITE, ui.fb, 1)
	# the name card when somebody walks in
	func card(G: Game):
		var n := 0 if G.cn == "in0" else 1
		var k: int = G.pt - (0 if n == 0 or G.mode == "adv" else 106)
		var e := clampf((k - 8) / 18.0, 0, 1)
		e = 1 - pow(1 - e, 3)
		if G.pt > G.t0 - 12: return
		var d: Dictionary = G.f[n].d
		var x := 64.0 - 90 * (1 - e) if n == 0 else size.x - 64 + 90 * (1 - e)
		var y := size.y * .7
		var c := Color(ui.SUN, e)
		var z := 74 if d.name.length() < 15 else 56
		draw_rect(Rect2(x if n == 0 else x - 330 * e, y + 16, 330 * e, 5), c)
		txt(Vector2(x, y), d.name, z, c, ui.ft, 2 if n else 0)
		txt(Vector2(x, y + 58), d.who, 28, Color(ui.WHITE, e), ui.fb, 2 if n else 0)
	func say_low(G: Game, f):
		var a := minf(1, f.said / 10.0)
		var fo: Font = ui.fc
		var s := "“" + String(f.quote[0]) + "”"
		var z := 36
		while z > 22 and fo.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, z).x > size.x - 80: z -= 1
		var w := fo.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, z).x
		var p := Vector2((size.x - w) / 2, size.y * .7 + 108)
		draw_string_outline(fo, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, 9, Color(ui.INK, a))
		draw_string(fo, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, Color(ui.WHITE, a))
	func pad_tick(): if ui.pad.visible and ui.G.t % (2 if ui.pad.run() else 6) == 0: ui.pad.queue_redraw()
	func bubble(G: Game, n: int):
		var f := G.f[n]
		if f.said <= 0 or f.quote.is_empty() or G.F3[n] == null: return
		var w3: Vector3 = G.F3[n].at(4, Vector3(0, 3.9 if f.d.id == "linc" else 2.7, 0))
		var p := G.cam.unproject_position(w3)
		var fo: Font = ui.fc
		var ls := []
		var l := ""
		for w in String(f.quote[0]).split(" "):
			var q: String = l + " " + w if l else w
			if fo.get_string_size(q, HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x > 300 and l:
				ls.append(l)
				l = w
			else: l = q
		ls.append(l)
		var W := 0.0
		for q in ls: W = maxf(W, fo.get_string_size(q, HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x)
		W += 32
		var H := ls.size() * 29 + 20.0
		var x := clampf(p.x - W / 2, 12, size.x - W - 12)
		var y := clampf(p.y - H - 18, 158, size.y - H - 20)
		var a := minf(1, f.said / 10.0)
		var sb: StyleBoxFlat = ui.box(Color(ui.WHITE, .95 * a), 14)
		draw_style_box(sb, Rect2(x, y, W, H))
		var px := clampf(p.x, x + 24, x + W - 24)
		draw_colored_polygon(PackedVector2Array([Vector2(px - 9, y + H - 1), Vector2(px + 11, y + H - 1), Vector2(px + 1, y + H + 15)]), Color(ui.WHITE, .95 * a))
		for i in ls.size(): draw_string(fo, Vector2(x + 16, y + 32 + i * 29), ls[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 25, Color(ui.INK, a))

# ---------- opening film: the film's own clock picks the line. plays once by itself ----------
const TALE := [[0.0, "Outside of time, there is a room full of empty pedestals.", "bell rings"], [4.0, "Fifty-four figures from history have been called to fill it.", "horn blows, crowd cheers"], [7.83, "Twenty stages, from a pirate deck to the pyramids.", "brass and war drums"], [17.43, "And the Moon. And the Berlin Wall.", "slow, lonely synth"], [18.5, "Queens and pirates. Painters and presidents. Thinkers and tyrants.", "marching feet"], [22.33, "Meet them face to face.", "marimba, kora and drums"], [26.33, "Everyone fights in their own way.", "swords clash, punches land"], [29.0, "Block at the last moment to turn an attack around.", "metal rings, sharp and bright"], [31.07, "Fill your energy, then let go of a Super.", "marching feet, train whistle, waves crash"], [38.07, "Every fighter has one of their own.", "rocket roars, stone breaks, dogs bark, hooves pound"], [43.53, "A knockout slows everything down.", "deep bell"], [46.33, "Wear new colors, and win your way to gold.", "lyre and double pipes"], [49.63, "In the adventure, the Curator throws you into the past.", "glass bells, stone rumbles"], [52.3, "Fight your way home through seven eras.", "strings and a reed pipe"], [55.5, "Some of them have a past.", "strings and a reed pipe"], [56.83, "Caesar: And you came in rolled up in the bedding. I called it an entrance.", ""], [58.3, "Cleopatra: Egypt fed people before Rome had walls.", ""], [59.7, "Ride.", "hooves pound, coins ring"], [62.5, "Run.", "train whistle"], [65.3, "Race seven laps at the great circus.", "hooves pound, wheels rattle"], [68.77, "Sink a fleet before it sinks you.", "cannons boom, wood splinters"], [72.7, "Hold still, and the night watch takes you for a statue.", "stone settles, footsteps"], [76.57, "Break crates for coins, and buy new weapons.", "wood breaks, coins ring"], [78.9, "Take your weapon to the smith.", "hammer rings on metal"], [81.03, "Make it legendary.", "blade rings"], [82.57, "Bring back the greats you freed to fight beside you.", "heavy steps, metal rings"], [85.9, "Every boss waits on home ground.", "fire roars, thunder, wind howls"], [90.3, "Decide who deserves to leave the stone.", "stone cracks and hardens"], [92.97, "He is waiting for you in the museum.", "glass bells, keys rattle"], [95.77, "Lose, and you turn to stone.", "stone cracks"], [99.93, "Win, and you make history.", "crowd cheers"], [103.43, "", ""]]
const FILM := 106.7
var tale: Control
var tn := 0
var film: VideoStreamPlayer
var t0 := 0
var tl: Label
var tc: Label
func intro():
	if tale: return
	tale = Control.new()
	root.add_child(tale)
	tale.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tale.clip_contents = true
	var bg := ColorRect.new()
	bg.color = Color.BLACK
	tale.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	film = VideoStreamPlayer.new()
	film.stream = load("res://intro/open.ogv")
	film.expand = true
	film.mouse_filter = Control.MOUSE_FILTER_IGNORE
	film.volume_db = -80.0 if G.snd.mode == "off" else 0.0
	tale.add_child(film)
	var sh := TextureRect.new()
	var gr := Gradient.new()
	gr.set_color(0, Color(0, 0, 0, 0))
	gr.set_color(1, Color(0, 0, 0, .8))
	var gt := GradientTexture2D.new()
	gt.gradient = gr
	gt.fill_to = Vector2(0, 1)
	sh.texture = gt
	sh.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sh.name = "shade"
	tale.add_child(sh)
	place(sh, [0, .66, 1, 1], [0, 0, 0, 0])
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_END
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 2)
	tale.add_child(v)
	place(v, [.08, .6, .92, 1], [0, 0, 0, -24])
	tl = lab(Label.new(), fc, 46, Color("#ffe9b8"), 8)
	tc = lab(Label.new(), fc, 28, WHITE, 6)
	for l in [tl, tc]:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(l)
	var sk := btn("Skip", func(): beat(99))
	tale.add_child(sk)
	place(sk, [1, 0, 1, 0], [-124, 18, -18, 76])
	sk.grab_focus()
	G.sv.intro = true
	G.save()
	G.snd.film(true)
	get_viewport().disable_3d = true
	tn = -1
	t0 = Time.get_ticks_msec()
	film.play()
	reel()
func beat(n: int):
	if tale == null or n <= TALE.size(): return
	film.stop()
	tale.queue_free()
	tale = null
	G.snd.film(false)
	get_viewport().disable_3d = false
	var go := menu.find_child("Go", true, false)
	if go: go.grab_focus()
func reel():
	if tale == null: return
	var sz := tale.size
	var k := maxf(sz.x / 16, sz.y / 9)
	film.size = Vector2(16, 9) * k
	film.position = (sz - film.size) / 2
	# if a phone can't play the film, it still closes on time
	if (Time.get_ticks_msec() - t0) / 1000.0 > .5 and not film.is_playing(): return beat(99)
	if (Time.get_ticks_msec() - t0) / 1000.0 > FILM + 6: return beat(99)
	var n := 0
	while n + 1 < TALE.size() and film.stream_position >= TALE[n + 1][0]: n += 1
	if n == tn: return
	tn = n
	tl.text = TALE[n][1]
	tc.text = "[" + TALE[n][2] + "]" if TALE[n][2] else ""
	tc.visible = G.sv.cap
	tale.get_node("shade").visible = tl.text != ""
func pic(p: String, m: int) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(p)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = m
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t

# keeps everything clear of a camera hole or rounded corners, by the same amount on both sides
func safe():
	var w := DisplayServer.window_get_size()
	var r := DisplayServer.get_display_safe_area()
	var m := 0.0
	if OS.has_feature("mobile") and w.x > 0 and r.size.x > 0: m = clampf(maxf(r.position.x, w.x - r.end.x), 0, w.x * .08) * get_viewport().get_visible_rect().size.x / w.x
	for c in [hud, pad]:
		c.offset_left = m
		c.offset_right = -m
	menu.offset_left = 0
	menu.offset_right = 0
	if gal:
		gal.offset_left = m
		gal.offset_right = -m

# ---------- statue room ----------
var gal: Control
var gl := {}
var grow: HBoxContainer
func build_gallery():
	gal = Control.new()
	root.add_child(gal)
	root.move_child(gal, 0)
	gal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	gal.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT: G.gheld = e.pressed
		if e is InputEventMouseMotion and G.gheld: G.ga += e.relative.x * .011)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(Color(INK, .84), 14, 0, INK, 20))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	gal.add_child(p)
	place(p, [0, 0, 0, 0], [18, 18, 398, 18])
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(v)
	for q in [["n", ft, 34, SUN], ["w", fx_, 21, WHITE], ["t", fb, 23, WHITE], ["q", fb, 24, SKY], ["f", fx_, 21, WHITE]]:
		var l := lab(Label.new(), q[1], q[2], q[3], 0)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.custom_minimum_size.x = 340
		v.add_child(l)
		gl[q[0]] = l
	var r := VBoxContainer.new()
	r.add_theme_constant_override("separation", 10)
	gal.add_child(r)
	place(r, [1, 0, 1, 0], [-258, 18, -18, 18])
	r.add_child(btn("Back", func(): G.menu()))
	gl.b = btn("", func(): G.fight_statue(), true)
	r.add_child(gl.b)
	gl.e = btn("See the ending", func():
		var id: String = G.roster[G.gi].id
		G.pick[0] = G.gi
		G.leave_room()
		G.mode = "arcade"
		await G.menu()
		while G.loading: await get_tree().process_frame
		ending(id))
	r.add_child(gl.e)
	for q in [[0, "<", -1, 18, 90], [1, ">", 1, -90, -18]]:
		var b := btn(q[1], func(): G.visit(G.gi + q[2]))
		gal.add_child(b)
		b.add_theme_font_size_override("font_size", 36)
		place(b, [q[0], 1, q[0], 1], [q[3], -108, q[4], -18])
	grow = HBoxContainer.new()
	grow.add_theme_constant_override("separation", 6)
	var s := scroll(grow, 94)
	gal.add_child(s)
	place(s, [0, 1, 1, 1], [102, -112, -102, -14])
	for i in G.roster.size():
		var b := Button.new()
		b.custom_minimum_size = Vector2(84, 90)
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		var t := pic("res://faces/%s.jpg" % G.roster[i].id, TextureRect.STRETCH_KEEP_ASPECT_COVERED)
		b.add_child(t)
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 5)
		b.pressed.connect(func():
			G.snd.play("click")
			G.visit(i))
		grow.add_child(b)
func gallery():
	var i := G.gi
	var d: Dictionary = G.roster[i]
	var n: int = G.sv.own.get(d.id, 0)
	gl.n.text = d.name
	gl.w.text = G.D.worlds[G.world_of(d.id)][1] + ". " + d.who
	var s := ""
	if n:
		s = ("Gold statue. " if n >= 5 else ("Bronze statue. " if n >= 3 else "Stone statue. ")) + "Set in stone " + ("once" if n == 1 else "%d times" % n)
		if G.sv.by.has(d.id): s += ", first by " + G.roster[G.ix[G.sv.by[d.id]]].name
		s += "."
		if n < 3: s += " Reach 3 for bronze."
		elif n < 5: s += " Reach 5 for gold."
	else: s = "This plinth is empty. Win the match, then land your Special when \u201cMake history!\u201d appears."
	var op := G.is_open(d.id)
	if not op: s += "\nTo unlock: " + G.D.unlock.get(d.id, "") + "."
	gl.t.text = s
	gl.q.text = "\u201c" + d.q[0][0] + "\u201d"
	gl.q.visible = n > 0
	gl.f.text = d.fact
	gl.f.visible = n > 0
	gl.b.text = "Fight this rival" if op else "Locked"
	gl.b.disabled = not op
	gl.e.visible = G.sv.ends.has(d.id)
	var pn: Control = gl.n.get_parent().get_parent()
	pn.offset_bottom = pn.offset_top
	for k in grow.get_child_count():
		var b: Button = grow.get_child(k)
		var m: int = G.sv.own.get(G.roster[k].id, 0)
		var c: Color = INK if m == 0 else [Color("#b9b4a8"), Color("#b06a34"), SUN][Game.tier(m) - 1]
		for q in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(q, box(c, 8, 4 if k == i else 0, WHITE))
		b.add_theme_stylebox_override("focus", box(Color(0, 0, 0, 0), 8, 3, WHITE))
		b.get_child(0).modulate = Color.WHITE if m else Color(.22, .2, .24)
		if k == i: (func(): grow.get_parent().scroll_horizontal = int(b.position.x + 42 - grow.get_parent().size.x / 2)).call_deferred()
