extends Node
# saves every move of a fighter as bone places, 60 per second, for other engines
func _ready():
	var ids := OS.get_cmdline_user_args()[0].split(",")
	var g: Game = load("res://main.tscn").instantiate()
	g.sv.intro = true
	add_child(g)
	g.snd.mode = "off"
	while g.f.size() < 2 or g.loading: await get_tree().process_frame
	if g.ui.tale: g.ui.beat(99)
	g.set_process(false)
	for id in ids:
		g.mode = "practice"
		g.pick = [g.ix[id], g.ix["caes" if id != "caes" else "joan"]]
		g.spot = "arena"
		g.begin_match()
		await get_tree().process_frame
		while g.loading or g.phase == "load": await get_tree().process_frame
		for i in 120: g.tick()
		var o = g.f[0]
		var B: Fighter3 = g.F3[0]
		var out := FileAccess.open("/home/claude/ue/anim/%s.bin" % id, FileAccess.WRITE)
		var meta := {}
		var L := [["idle", 160], ["walk", 200], ["wback", 200], ["run", 140], ["crouch", 30], ["block", 24], ["punch", 0], ["punch", 1], ["punch", 2], ["kick", 0], ["low", 0], ["up", 0], ["chop", 0], ["jump", 44], ["air", 44], ["hit", 30], ["gut", 30], ["knock", 112], ["launch", 126], ["dash", 26], ["cast", 36], ["win", 150], ["daze", 100]]
		var total := 0
		for q in L:
			var nm: String = q[0]
			g.set_(o, "idle")
			o.x = 500
			o.f = 1
			o.y = 0
			o.vy = 0
			o.vx = 0
			o.go = 0
			o.hp = 100
			o.said = 0
			o.used = false
			o.low = false
			g.f[1].x = 580
			g.phase = "fight"
			g.freeze = 0
			o.t = 0
			for i in 60: one(g, o)
			var n := int(q[1])
			if nm in ["punch", "kick", "low", "up", "chop"]:
				o.alt = n
				g.start(o, nm)
				if nm != "punch": nm = nm
				else: nm = "punch%d" % (int(q[1]) + 1)
				n = int(o.mv.s + o.mv.n + o.mv.r) + 1
				meta[nm + "_m"] = {s = o.mv.s, n = o.mv.n, r = o.mv.r, d = o.mv.d, w = o.mv.w, y = o.mv.y, push = o.mv.push, st = o.mv.st, kd = o.mv.get("kd", 0), vy = o.mv.get("vy", 0)}
			elif nm in ["walk", "wback"]: o.vx = (1 if nm == "walk" else -1) * o.d.spd
			elif nm == "run":
				o.vx = 7.4
				o.go = 7.4
			elif nm == "air":
				g.set_(o, "jump")
			elif nm == "gut":
				g.set_(o, "hit")
				o.hk = true
			elif nm == "hit":
				g.set_(o, "hit")
				o.hk = false
			elif nm in ["knock", "launch"]:
				g.set_(o, "fly")
				o.vy = -7.0 if nm == "launch" else -5.0
			else: g.set_(o, nm)
			var st := total
			if nm in ["walk", "wback", "run"]: for i in 60: one(g, o)
			var keep: bool = nm in ["punch1", "punch2", "punch3", "kick", "low", "up", "chop", "hit", "gut", "cast", "dash", "jump", "air"]
			for i in n + (12 if keep else 0):
				if i == n: g.set_(o, "idle")
				if nm == "air" and o.t == 6:
					o.used = true
					o.at = o.t
				if nm in ["knock", "launch"]:
					var a := i
					if o.st == "fly" and a > (38 if nm == "launch" else 26): g.set_(o, "down")
					elif o.st == "down" and o.t > 24: g.set_(o, "up")
					elif o.st == "up" and o.t > 26: g.set_(o, "idle")
				one(g, o)
				for b in 27:
					var tr: Transform3D
					if b < 25: tr = B.T * Transform3D(Basis(B.Q[b]), B.W[b])
					else: tr = B.T * Transform3D(Basis(B.Q[4]), B.W[4] + B.Q[4] * (Vector3(B.bc[b - 25][0], B.bc[b - 25][1], B.bc[b - 25][2]) - B.R[4])) if B.bc.size() else B.T
					var u := tr.basis.get_rotation_quaternion()
					for v in [u.x, u.y, u.z, u.w, tr.origin.x, tr.origin.y, tr.origin.z]: out.store_float(v)
				total += 1
			meta[nm] = [st, total - st]
		var R := []
		for b in 27: R.append([B.R[b].x, B.R[b].y, B.R[b].z] if b < 25 else (B.bc[b - 25] if B.bc.size() else [0, 0, 0]))
		meta["_R"] = R
		meta["_yaw"] = B.yaw
		meta["_sc"] = B.sc
		meta["_spd"] = o.d.spd
		meta["_pow"] = o.d.pow
		meta["_name"] = o.d.name
		var mf := FileAccess.open("/home/claude/ue/anim/%s.json" % id, FileAccess.WRITE)
		mf.store_string(JSON.stringify(meta))
		print(id, " ", total)
	get_tree().quit()
func one(g, o):
	o.t += 1
	g.t += 1
	o.keep()
	g.target(o)
	g.render(1)
