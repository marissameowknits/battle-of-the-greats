extends Node
# test: one frozen moment of a fight. ids stage hp
func _ready():
	var a := OS.get_cmdline_user_args()
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	var n := 0
	for q in a:
		var z := q.split(":")
		g.mode = "single"
		g.pick = [g.ix[z[0]], g.ix[z[1]]]
		g.spot = z[2]
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		g.f[0].buf.p = 5
		for i in 20: g.tick()
		for i in 110: g.tick()
		g.phase = "fight"
		g.ui.msg.text = ""
		g.ui.sub.text = ""
		for o in g.f:
			o.said = 0
			o.hp = float(z[3])
			o.dm = 1.05 - o.hp / 100
		g.f[0].x = 610
		g.f[1].x = 705
		g.start(g.f[0], z[4])
		for i in 60:
			g.step(g.f[0], g.f[1])
			g.f[1].t += 1
			for o in g.f:
				o.keep()
				g.target(o)
			g.t += 1
			if g.freeze > 0: break
		for i in 3:
			for o in g.f: g.target(o)
		g.freeze = 0
		g.CM = {x = 53.0, w = 33.0, y = 0.0}
		g.shown = false
		g.render(1)
		for i in 5:
			g.render(1)
			for k in 2: g.F3[k].face(g.mood_of(g.f[k]), [20, 0])
		for i in 3: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("/tmp/gf_%d.png" % n)
		n += 1
	get_tree().quit()
