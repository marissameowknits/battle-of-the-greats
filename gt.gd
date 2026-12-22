extends Node
func w(n): for i in n: await get_tree().process_frame
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	add_child(g)
	g.sv.snd = "off"
	g.sv.own = {}
	g.sv.by = {}
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	await g.enter_room()
	await w(5)
	print("empty room ", g.phase, " ", g.gi, " statues ", g.stat.size())
	await g.menu()
	g.mode = "single"
	g.auto = "1"
	g.sv.all = true
	for r in 2:
		if r == 0: await g.begin_match()
		var k := 0
		g.set_process(false)
		while k < 14000 and g.phase != "over":
			g.tick()
			if k % 6 == 0: g.render(1)
			k += 1
		g.set_process(true)
		print("match ", r, " ", g.f[1].st, g.f[0].st, " own ", g.sv.own, " by ", g.sv.by, " won ", g.won, " see btn ", g.ui.ob.r.visible)
		g.ui.over.visible = false
		await g.enter_room(g.won)
		for i in 60: await get_tree().process_frame
		print("room at ", g.gi, " statues ", g.stat.size(), " text ", g.ui.gl.t.text)
		for i in 6: g.visit(g.gi + 1)
		await w(40)
		g.visit(g.gi - 6)
		await w(60)
		print("back at ", g.gi, " statues ", g.stat.size())
		if r == 0:
			await g.fight_statue()
			await w(5)
			print("now ", g.phase, " vs ", g.f[1].d.id, " children statues ", g.stat.size())
	await g.menu()
	await w(5)
	print("menu ", g.phase, " ", g.arena.id, " visible ", g.ui.menu.visible, g.ui.gal.visible)
	get_tree().quit()
