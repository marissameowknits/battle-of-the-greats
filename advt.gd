extends Node
# test: a robot plays the whole adventure
func press(g, want := -1):
	var b := []
	for q in g.adv.opts.get_children(): if not q.is_queued_for_deletion(): b.append(q)
	if b.size(): b[want if want >= 0 and want < b.size() else randi() % b.size()].pressed.emit()
func deep(c: Node) -> Array:
	var o := []
	for q in c.get_children():
		if q is Button: o.append(q)
		o.append_array(deep(q))
	return o
func _ready():
	var a := OS.get_cmdline_user_args()
	seed(int(a[0]))
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.sv = {w = 0, un = {}, th = 0, st = 0, wl = {}, tr = {}, day = "", ds = 0, own = {}, snd = "off", cap = true, vib = true, gfx = "auto", all = false, intro = true, by = {}, ends = {}, adv = {}, cine = true, fit = {}, fw = {}}
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	g.set_process(false)
	Engine.time_scale = 30
	g.mode = "adv"
	g.lvl = 1
	g.adv.show_camp()
	if a.size() > 1:
		g.adv.S.ch = int(a[1])
		g.adv.S.ar = int(a[2])
		g.adv.show_camp()
	var ticks := 0
	var last := ""
	var at := 0
	var deaths := 0
	var area := ""
	var t0 := 0
	var fr := 0
	while true:
		fr += 1
		if fr % 300 == 0: print("f ", fr, " ", g.phase, " loading ", g.loading, " ticks ", ticks, " ei ", g.adv.ei, " x ", g.f[0].x if g.f.size() else 0, " ", g.f[0].st, " cards ", g.adv.card.visible, g.adv.talkp.visible)
		await get_tree().process_frame
		if g.loading or g.phase == "load": continue
		if g.phase == "camp":
			var bs := deep(g.adv.camp)
			if bs.size() > 5 and randf() < .5: bs[randi() % (bs.size() - 3)].pressed.emit()
			bs[-1].pressed.emit()
			continue
		if g.phase == "select": break
		for k in 12:
			if g.phase in ["load", "camp", "select"]: break
			if g.adv.card.visible:
				var bs := deep(g.adv.card)
				if bs[0].text == "Try again": deaths += 1
				if bs[0].text == "The end":
					print("ENDING ", g.adv.S.seen, " tyrants ", g.adv.S.tyr, " free ", g.adv.S.free.size(), " pages ", g.adv.S.pages.size(), " stars ", g.adv.S.stars, " perks ", g.adv.S.perk)
				bs[0].pressed.emit()
				break
			if g.adv.talkp.visible:
				if g.adv.more.visible: g.adv.tapped()
				else: press(g)
			if g.phase == "walk":
				var p := g.f[0]
				if randf() < .01: g.adv.ally()
				if g.adv.gate and g.adv.tgt and g.adv.tgt != g.adv.ghost: g.cpu(p, g.adv.tgt)
				else:
					for q in ["l", "u", "d", "b"]: p.I[q] = 0
					p.I.r = 1
					for e in g.adv.items: if e.what == "box" and e.x > p.x and e.x - p.x < 90: p.buf.k = 5
			elif g.phase == "fight": g.cpu(g.f[0], g.f[1])
			g.tick()
			ticks += 1
			if g.adv.area.get("name", "") != area:
				if area: print(area, " ", (ticks - t0) / 60, "s hero ", g.f[0].d.id, " deaths ", deaths)
				area = g.adv.area.name
				t0 = ticks
			var now := "%s %d %s" % [g.phase, g.adv.ei, area]
			if now != last:
				last = now
				at = ticks
			elif ticks - at > 9000:
				print("STUCK ", now, " x ", g.f[0].x, " st ", g.f[0].st, " hp ", g.f[0].hp, " gate ", g.adv.gate, " mobs ", g.f[2].st if g.f.size() > 2 else "", " ", g.f[3].st if g.f.size() > 3 else "")
				get_tree().quit()
				return
		if g.f.size() and g.F3[0] and not g.phase in ["load", "camp", "select"]: g.render(1)
	print("DONE ", ticks / 60, "s deaths ", deaths, " open ", g.sv.un.size(), " statues ", g.sv.own.size())
	get_tree().quit()
