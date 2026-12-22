extends Node
# test: every screen at a phone shape
func snap(n):
	for i in 3: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/tmp/ui_%s.png" % n)
	print("snap ", n)
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	add_child(g)
	g.sv.snd = "off"
	g.sv.intro = true
	for q in ["caes", "joan", "napo", "blac", "nzin"]: g.sv.own[q] = 1 + randi() % 5
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.ui.pad.touch = true
	await snap("menu")
	g.ui.toast("rame")
	g.ui.pause(true)
	await snap("settings")
	g.ui.pause(false)
	g.mode = "single"
	g.begin_match()
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	g.set_process(false)
	for i in 212 + 30: g.tick()
	g.f[0].said = 0
	g.f[1].said = 0
	g.f[0].combo = 3
	g.ui.cc("deep bell", 100)
	g.render(1)
	await snap("round")
	for i in 60: g.tick()
	g.talk(g.f[0])
	g.render(1)
	await snap("fight")
	g.end_round(g.f[0])
	g.win = g.f[0]
	g.finish()
	await snap("over")
	g.sv.own = {caes = 1, joan = 3, napo = 5, blac = 2, nzin = 1, wuze = 5, cura = 1}
	g.sv.by = {caes = "cleo"}
	g.ui.over.visible = false
	for q in ["wuze", "cura"]:
		await g.enter_room(g.ix[q])
		for i in 90:
			await get_tree().process_frame
			if g.stat.has(g.gi) or q == "tesl": break
		g.shown = false
		for i in 3:
			g.room_frame(.02)
			g.shown = false
		await snap("room_" + q)
	get_tree().quit()
