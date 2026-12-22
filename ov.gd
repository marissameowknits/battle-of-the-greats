extends Node
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	add_child(g)
	g.sv.snd = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	print("first start opens film: ", g.ui.tale != null, " 3d off: ", get_viewport().disable_3d)
	if g.ui.tale == null: g.ui.intro()
	while g.ui.tn < 2: await get_tree().process_frame
	await get_tree().create_timer(1.5).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/tmp/ob0.png")
	g.ui.beat(99)
	print("closed: ", g.ui.tale == null, " 3d off: ", get_viewport().disable_3d)
	g.mode = "single"
	g.ui.menu.find_child("Go", true, false).pressed.emit()
	while g.phase == "select" or g.loading: await get_tree().process_frame
	for i in 6: await get_tree().process_frame
	g.f[0].quote = g.roster[g.pick[0]].q[0]
	g.f[0].said = 300
	g.ui.cc("cannon booms", 300)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/tmp/ob1.png")
	print(g.phase)
	get_tree().quit()
