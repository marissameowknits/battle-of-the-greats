extends Node
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.ui.root.visible = false
	g.mode = "practice"
	g.pick = [g.ix["joan"], g.ix["caes"]]
	g.spot = "arena"
	g.begin_match()
	await get_tree().process_frame
	while g.loading or g.phase == "load": await get_tree().process_frame
	for i in 100:
		g.tick()
		g.f[0].x = 570
		g.f[1].x = 720
		g.render(1)
	RenderingServer.render_loop_enabled = true
	for i in 3: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	get_tree().quit()
