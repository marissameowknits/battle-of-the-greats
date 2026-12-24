extends Node
# test: block at the last moment, and too early
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	add_child(g)
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	for early in [40, 14, 6, 3, 1]:
		g.mode = "two"
		g.pick = [0, 1]
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		g.phase = "fight"
		g.f[1].x = g.f[0].x + 90
		g.f[0].en = 0
		var k := 0
		var hitat: int = 60 + int(g.f[1].kit.M.punch.s)
		var r := ""
		while k < 100:
			g.inp[0].b = int(k >= hitat - early)
			g.f[0].I = g.inp[0]
			if k == 60: g.press(1, "p")
			g.tick()
			if g.f[1].st == "hit": r = "counter"
			k += 1
		g.inp[0].b = 0
		print("block ", early, " ticks early: hp ", snappedf(g.f[0].hp, .1), " ", r if r else "plain block or hit")
	get_tree().quit()
