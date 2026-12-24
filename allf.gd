extends Node
# every fighter plays full matches with no picture; reports anything odd
func _ready():
	var g: Game = load("res://main.tscn").instantiate()
	add_child(g)
	g.sv.snd = "off"
	g.sv.all = true
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	g.set_process(false)
	var st := 0
	var n := 14
	var specials := {}
	for i in n:
		g.mode = "single"
		g.auto = "1"
		g.lvl = 2
		g.pick = [g.ix[["ruth","fdro","kenn","arms","chis","lbjo","nixo","reag","that","gorb","qeii","cast","amin","gadd","ceau"][i]], (i * 5) % 55]
		g.spot = ["moon", "berl"][i % 2]
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		var k := 0
		var bad := ""
		while k < 14000 and g.phase != "over":
			if k == 400:
				g.f[0].en = 100
				g.f[1].en = 100
			g.tick()
			if k % 4 == 0: g.render(1)
			k += 1
			for e in g.ents: specials[e.k] = 1
			for o in g.f:
				if not is_finite(o.x) or not is_finite(o.y) or o.x < 0 or o.x > 1300 or not is_finite(o.pose[0]): bad = "bad place"
		if g.phase != "over": bad += " never ended in " + g.phase
		if g.f[0].st == "statue" or g.f[1].st == "statue": st += 1
		print(g.f[0].d.id, " v ", g.f[1].d.id, " ", k, " win ", g.win.d.id if g.win else "-", " ", bad)
	print("statues ", st, " projectile kinds ", specials.size(), " ", specials.keys())
	get_tree().quit()
