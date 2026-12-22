extends Node
# test driver: menu picture, then a computer-run match with pictures
func snap(n):
	RenderingServer.render_loop_enabled = true
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/tmp/pl_%s.png" % n)
	print("snap ", n)
	RenderingServer.render_loop_enabled = false
func _ready():
	var a := OS.get_cmdline_user_args()
	var g: Game = load("res://main.tscn").instantiate()
	add_child(g)
	g.sv.snd = "off"
	if not g.ui.tale: g.ui.intro()
	g.sv.cap = true
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	for i in 4: await get_tree().process_frame
	if g.ui.tale:
		for k in [0, 2, 3]:
			g.ui.beat(k)
			g.ui.tw.custom_step(2.2)
			await snap('intro_%d' % k)
		g.ui.beat(99)
	g.set_process(false)
	for i in 30: g.tick()
	g.render(1)
	g.ui.world = 6
	g.ui.redraw()
	await snap("menu")
	g.ui.pad.touch = true
	g.mode = "single"
	g.auto = "1"
	g.pick = [g.ix[a[0]], g.ix[a[1]]]
	if a.size() > 2: g.spot = a[2]
	if OS.has_environment("QUICK"):
		get_tree().quit()
		return
	g.begin_match()
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	var k := 0
	var i := 0
	var last := ""
	while i < 9000 and g.phase != "over":
		if g.slo > 0: g.slo -= 1
		g.tick()
		g.render(1)
		i += 1
		var tag := ""
		if g.pt == 60 and g.phase == "intro" and g.rnd == 1: tag = "talk"
		elif g.phase == "fight" and g.f[0].st == "atk" and g.f[0].hit and last != "hit" and k < 6: tag = "hit"
		elif g.phase == "fight" and g.ents.size() and g.ents[0].age == 14 and k < 9: tag = "ent"
		elif g.phase == "end" and g.pt == 60: tag = "end"
		if tag:
			last = tag
			k += 1
			await snap(str(k, tag))
	print("match over ", i, " ", g.phase, " ", g.f[0].hp, " ", g.f[1].hp, " wins ", g.f[0].wins, g.f[1].wins)
	g.render(1)
	await snap("over")
	get_tree().quit()
