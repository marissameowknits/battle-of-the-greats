extends Node
# test: a finger on the Jump button, a tap elsewhere, the space bar and a mouse click all jump
func _ready():
	var g = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	g.mode = "adv"
	g.sv.adv = {}
	g.adv.load_run()
	g.adv.S.pro = 1
	g.adv.S.hero = "tubm"
	for id in ["a2", "e10"]:
		g.adv.go(g.adv.find(id))
		await get_tree().process_frame
		while g.phase == "load" or g.loading: await get_tree().process_frame
		var pd = g.ui.pad
		pd.touch = true
		g.ui.show_phase()
		for w in ["button", "elsewhere", "space", "mouse", "punch"]:
			for i in 60: g.tick()
			g.adv.run.hearts = 3
			g.adv.run.gap = 400.0
			for on in [true, false]:
				var e
				if w == "space":
					e = InputEventKey.new()
					e.physical_keycode = KEY_SPACE
				elif w == "mouse":
					e = InputEventMouseButton.new()
					e.button_index = MOUSE_BUTTON_LEFT
					e.position = Vector2(700, 500)
				else:
					e = InputEventScreenTouch.new()
					e.position = {button = pd.pos("j"), elsewhere = Vector2(800, 400), punch = pd.pos("p") if id == "e10" else Vector2(500, 300)}[w]
				e.pressed = on
				g.ui._input(e)
			var m := 0.0
			var st := ""
			for i in 45:
				g.tick()
				m = minf(m, g.f[0].y)
				if g.f[0].st == "atk": st = "punched"
			print("JP ", id, " ", w, " highest ", int(m), " ", st, " held ", g.inp[0].u)
	print("JPEND")
	get_tree().quit()
