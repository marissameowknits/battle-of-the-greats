extends Node
# the stops that are not walks: c chariot race, s sea battle, h sneaking past the night watch.
# also the bosses' own places: what they look like, what falls from the sky there
const U := 12.4
var V
var G
func on() -> bool: return V.run.get("k", "") in ["c", "s", "h"]
func rv(a: float, b: float) -> float: return randf_range(a, b)
func thing(k: String, what: String, p: Vector3, yaw := 0.0) -> Dictionary:
	G.eid += 1
	var e := {id = G.eid, k = k, x = p.x * U, y = -p.y * U, y0 = 0.0, f = 1, age = 60, big = false, sup = false, delay = 0, vx = 0.0, vy = 0.0, what = what, at3 = p, yaw = yaw}
	V.items.append(e)
	return e
func open(n: Dictionary):
	V.area = {st = n.st, name = n.name, who = "", waves = [], choice = null}
	var mb: Array = V.MOBS
	G.look = {h = "watch"}.get(n.t, "")
	if not await V.set_place([V.S.hero] + (mb if n.t == "c" else [mb[0]]), n.st): return
	for o in G.f.slice(1): o.st = "gone"
	match n.t:
		"c": race()
		"s": sea()
		"h": watch()
	V.walk_on()
	G.cc("music: " + G.D.music[n.st], 150)
func tick():
	for o in G.f:
		if o.flash > 0: o.flash -= 1
	V.run.t += 1
	match V.run.k:
		"c": race_tick()
		"s": sea_tick()
		"h": watch_tick()
func tip(t: String): V.banner_(V.node.name, t)
func touch() -> bool: return G.ui.pad.touch

# ---------- the chariot race: seven laps round a spine, three lanes, two rivals ----------
const S0 := 212.0
const S1 := 1088.0
const TN := 409.0
const ZC := -7.0
const RR := [19.5, 12.3, 5.1]
const CART := .7
const PACE := .7
const LAPS := 7
# rivals by difficulty: pace, how much they wait, how much they chase
const RB := [[7.9, 2.4, 2.8, 620.0], [9.0, 2.6, 3.9, 260.0], [10.6, 2.0, 4.2, 210.0]]
func lap_len() -> float: return 2 * (S1 - S0 + TN)
func track(P: float, l: float) -> Dictionary:
	var S := S1 - S0
	var q := fposmod(P, lap_len())
	var r: float = lerpf(RR[int(l)], RR[mini(2, int(l) + 1)], l - int(l))
	if q < S: return {x = S0 + q, z = ZC + r, h = 0.0}
	if q < S + TN:
		var w := (q - S) / TN * PI
		return {x = S1 + sin(w) * r * U, z = ZC + cos(w) * r, h = w}
	if q < 2 * S + TN: return {x = S1 - (q - S - TN), z = ZC - r, h = PI}
	var w := PI + (q - 2 * S - TN) / TN * PI
	return {x = S0 + sin(w) * r * U, z = ZC + cos(w) * r, h = w}
func race():
	G.fxn.warm(["racer0", "racer1", "racer2", "hurdle", "coin", "obelisk"])
	V.run = {k = "c", t = 0, got = 0, cars = [], obs = [], go = 0, over = 0, tap = 0, ch = 0.0}
	for i in 3:
		var c := {P = -230.0 * i if i == 0 else [0.0, 40.0, 20.0][i], lane = [1, 0, 2][i], l = float([1, 0, 2][i]), v = 0.0, slow = 0, boost = 0, cd = 0, turn = 0, seen = {}, e = thing("racer%d" % i, "mount", Vector3.ZERO)}
		if i == 0: c.P = 0.0
		c.e.sc = CART
		V.run.cars.append(c)
		G.f[i].st = "drive"
		G.f[i].en = 60.0
	for i in 6:
		V.run.obs.append({P = 700.0 + i * 440 + rv(-60, 60), lane = randi() % 3, e = thing("hurdle", "gate", Vector3.ZERO), n = 0})
	for i in 7:
		var P := 480.0 + i * 390 + rv(-50, 50)
		var ln := randi() % 3
		for j in 3: V.run.obs.append({P = P + j * 52, lane = ln, e = thing("coin", "coin", Vector3.ZERO), n = 1})
	# the spine they race around
	var m := (S0 + S1) / 2 / U
	for q in [["ped", 0.0], ["ped", -26.0], ["ped", 26.0]]: thing(q[0], "deco", Vector3(m + q[1], 0, ZC))
	var st := thing("bronze", "deco", Vector3(m, 5.2, ZC))
	st.still = true
	st.sc = .62
	for s in [-1, 1]: thing("obelisk", "deco", Vector3(m + s * 26, 5.2, ZC)).still = true
	cars_place()
	tip(("Left and Right change lanes. Faster uses your energy." if touch() else "Left and right change lanes. Space goes faster.") + " Coins fill it back up. Stay out of the hurdles.")
	V.bt = 190
	G.say("Get ready", "", 70)
func cars_place():
	for i in 3:
		var c: Dictionary = V.run.cars[i]
		var q := track(c.P, c.l)
		c.e.at3 = Vector3(q.x / U, 0, q.z)
		c.e.yaw = q.h - (c.lane - c.l) * -.35
		c.e.x = q.x
		c.h = c.e.yaw
		c.e.vx = c.v
		G.f[i].x = q.x
		G.f[i].f = 1
		G.f[i].y = 0
	for o in V.run.obs:
		var q := track(o.P, o.lane)
		o.e.at3 = Vector3(q.x / U, 0.0 if o.n == 0 else 5.6, q.z)
		o.e.yaw = q.h if o.n == 0 else V.run.t * .12 + o.P
		o.e.x = q.x
func rank() -> int:
	var c: Array = V.run.cars
	return 1 + int(c[1].P > c[0].P) + int(c[2].P > c[0].P)
func race_tick():
	var r: Dictionary = V.run
	var a: Game.FS = G.f[0]
	var c: Array = r.cars
	if r.t < 200:
		if r.t == 199:
			G.say("Go!", "", 40)
			G.snd.play("bell")
			G.cc("bell rings, crowd cheers")
			G.snd.crowd()
		for i in 3: pose_(G.f[i])
		return
	var me: Dictionary = c[0]
	var up: bool = a.I.get("u", 0) or a.I.get("l", 0)
	var dn: bool = a.I.get("d", 0) or a.I.get("r", 0)
	var k := int(up) - int(dn)
	if r.over: k = 0
	if k and k != r.tap:
		# left is toward the middle of the track
		var n := clampi(me.lane + k, 0, 2)
		if n != me.lane:
			me.lane = n
			me.turn = 24
			G.snd.play("whoosh", .7, 1.2)
	r.tap = k
	var hit: bool = a.buf.get("p", 0) > 0 or a.buf.get("k", 0) > 0 or a.buf.get("s", 0) > 0 or a.buf.get("x", 0) > 0
	for q in a.buf: a.buf[q] = 0
	if hit and me.boost < 10 and not r.over:
		if a.en >= 18:
			a.en -= 18
			me.boost = 62
			G.snd.play("hooves", .8, 1.2)
			G.cc("horses gallop faster", 50)
			G.buzz(25)
		elif r.t % 3 == 0: G.say("", "Catch coins to go faster", 40)
	a.en = minf(100, a.en + .05)
	for i in 3:
		var q: Dictionary = c[i]
		q.boost = maxi(0, q.boost - 1)
		q.turn = maxi(0, q.turn - 1)
		q.slow = maxi(0, q.slow - 1)
		q.cd = maxi(0, q.cd - 1)
		var want := 11.3 + (4.2 if q.boost else 0.0)
		if i:
			# they wait a little for someone who falls behind, and chase someone who gets away
			want = RB[G.lvl][0] + (maxf((me.P - q.P) / 230.0, -RB[G.lvl][1]) if me.P < q.P else minf((me.P - q.P) / RB[G.lvl][3], RB[G.lvl][2])) + (3.0 if q.boost else 0.0) + .3 * sin(r.t * .01 + i * 2)
			if randf() < .0035: q.boost = 50
			for o in r.obs:
				if o.n or q.seen.has(o.e.id + int(o.P)): continue
				var d: float = o.P - q.P
				if d > 60 and d < 300 and o.lane == q.lane:
					q.seen[o.e.id + int(o.P)] = 1
					if randf() < [.8, .9, .95][G.lvl]: q.lane = clampi(q.lane + (1 if q.lane == 0 or q.lane == 1 and randf() < .5 else -1), 0, 2)
			if randf() < .004 and absf(me.P - q.P) < 140 and me.lane != q.lane:
				q.lane += signi(me.lane - q.lane)
				q.turn = 24
		if q.slow: want = 4.0
		q.v += clampf(want - q.v, -.6, .16)
		q.P += q.v * PACE
		q.l = move_toward(q.l, q.lane, .075)
		q.e.age += q.v / 11.0
	# nobody drives through anybody
	for i in 3: for j in 3:
		if i == j: continue
		var p: Dictionary = c[i]
		var q: Dictionary = c[j]
		if absf(p.l - q.l) > .55 or absf(p.P - q.P) > 135: continue
		if p.turn > 0 and absf(p.P - q.P) < 120 and q.cd == 0 and p.lane == q.lane:
			# p steered into q
			q.slow = 46
			q.cd = 90
			var o: int = clampi(q.lane + (1 if q.lane - p.l > 0 else -1), 0, 2)
			if o == q.lane: o = clampi(1, 0, 2) if q.lane != 1 else 0
			q.lane = o
			G.snd.play("clang", 1.0, .8)
			G.cc("wheels crash together", 50)
			G.shake = 9
			G.buzz(60)
			for z in 14: G.fxn.ember(Vector3(q.e.at3.x + rv(-4, 4), 4, q.e.at3.z + rv(-2, 2)), Vector3(rv(-.6, .6), rv(.1, .7), rv(-.3, .3)), 18)
			if i == 0:
				G.say("", "Good hit", 40)
				for z in 3: r.got += 1
			elif j == 0: G.f[0].flash = 6
		elif p.P < q.P and p.turn == 0:
			p.P = minf(p.P, q.P - 125)
			p.v = minf(p.v, q.v)
	for o in r.obs:
		for i in 3:
			var q: Dictionary = c[i]
			if absf(q.P + 40 - o.P) < 14 and absf(q.l - o.lane) < .5:
				if o.n == 0:
					q.slow = 40
					q.boost = 0
					q.v = 4
					G.fxn.rubble(o.e.at3 + Vector3(0, 2, 0), 12, .7, Color(.3, .18, .09), 1.0)
					if absf(q.P - me.P) < 700: G.snd.play("kick", 1.0 if i == 0 else .4)
					if i == 0:
						G.cc("wood breaks", 50)
						G.shake = 12
						G.buzz(80)
						G.f[0].flash = 6
					again(o, me.P)
				elif i == 0:
					r.got += 1
					V.purse = 40
					a.en = minf(100, a.en + 7)
					G.snd.play("click", .5, 1.7)
					G.spark(o.e.x, -70, Color("#ffd76a"), 3)
					again(o, me.P)
		if me.P - o.P > 520: again(o, me.P)
	r.ch += angle_difference(r.ch, track(me.P + 90, 1).h) * .085
	cars_place()
	for i in 3:
		var q: Dictionary = c[i]
		pose_(G.f[i])
		if int(r.t) % 3 == i:
			var p: Vector3 = q.e.at3
			var d := Vector3(cos(q.h), 0, -sin(q.h))
			G.fxn.smoke(p - d * rv(4, 9) + Vector3(0, .8, rv(-2, 2)), -d * .15 + Vector3(0, .07, 0), rv(2, 3.6), rv(26, 46), Color(.62, .5, .34, .4))
	if r.t % 17 == 0: G.snd.play("kick", .3, 1.5)
	var L := lap_len()
	var lp := int(me.P / L)
	if lp > r.go and lp < LAPS:
		r.go = lp
		G.say("Last lap" if lp == LAPS - 1 else "Lap %d" % (lp + 1), ["", "You’re in front", "Second place", "Last place"][rank()], 50)
		if lp == LAPS - 1: G.snd.crowd()
	if me.P >= L * LAPS and not r.over:
		r.over = rank()
		G.snd.crowd()
		G.cc("crowd roars")
		race_end(r.over)
func again(o: Dictionary, P: float):
	o.P = P + lap_len() * .62 + rv(-160, 160)
	o.lane = randi() % 3
	for q in V.run.obs: if q != o and q.lane == o.lane and absf(q.P - o.P) < (150 if o.n == 0 or q.n == 0 else 40): o.lane = (o.lane + 1) % 3
func pose_(o: Game.FS):
	o.st = "drive"
	o.t += 1
	G.target(o)
	G.F3[o.n].spring(5.0, G.t + o.n * 40)
func race_end(p: int):
	var got: int = V.run.got
	V.run = {}
	V.items = []
	var a: Game.FS = G.f[0]
	for i in [1, 2]: G.f[i].st = "gone"
	a.x = 650
	G.set_(a, "win" if p < 3 else "idle")
	if p == 3: return V.show_card("Third of three", "", "The red cart, the green cart, and then a long way back, you.", "Race again", func(): V.go(V.node), true)
	V.pay((70 if p == 1 else 25) + got)
	V.finish(1)
	V.show_card("You win the race" if p == 1 else "Second place", "+%d coins" % ((70 if p == 1 else 25) + got), (("The whole city is shouting your color. " + V.piece()) if p == 1 else "Close. Win it for a piece of marble.") + "\nReal races at the great circus ran seven laps too.", "Back to the map", func(): V.show_camp())

# ---------- the sea battle: run along the rail to aim, dodge what comes back ----------
const CAMX := 52.4
const CZ := 40.0
func sea():
	var n: Dictionary = V.node
	G.fxn.warm([n.m, n.m, "ball"])
	V.run = {k = "s", t = 0, got = 0, left = int(n.n), sunk = 0, all = int(n.n), ships = [], balls = [], cd = 0, inv = 0, end = 0}
	G.f[0].x = 650
	G.f[0].hp = 100
	for i in 2: launch(i)
	tip(("Move to line up your shot, then tap Fire." if touch() else "Move to line up your shot. Space fires.") + " Get off the red rings before a cannonball lands on them.")
	V.bt = 420
func launch(i := 0):
	var r: Dictionary = V.run
	if r.left <= 0: return
	r.left -= 1
	var d := 1 if randf() < .5 else -1
	var last: bool = r.left == 0
	var z: float = -78.0 - 26 * (r.ships.size() % 3) if not last else -74.0
	var q := {d = d, x = CAMX - d * rv(95, 125) * (.45 if r.t < 5 else 1.0), z = z, v = rv(.2, .34) + .02 * V.lv(), hp = 3 if last else 1, last = last, t = randi_range(60, 150), down = 0, e = thing(V.node.m, "ship", Vector3(0, 0, z))}
	q.e.sc = 1.75 if last else rv(1.25, 1.4)
	r.ships.append(q)
	if last and r.t > 5: G.say("The flagship", "Three hits to sink her", 90)
func aim(x: float, z: float) -> float: return CAMX + (x / U - CAMX) * (CZ - z) / CZ
func sea_tick():
	var r: Dictionary = V.run
	var a: Game.FS = G.f[0]
	r.cd = maxi(0, r.cd - 1)
	r.inv = maxi(0, r.inv - 1)
	var fire: bool = a.buf.get("p", 0) > 0 or a.buf.get("k", 0) > 0 or a.buf.get("s", 0) > 0 or a.buf.get("x", 0) > 0
	if fire and r.cd == 0:
		r.cd = 38
		var p := Vector3(a.x / U, 9, -14)
		r.balls.append({p = p, a = p, b = Vector3(aim(a.x, -84), 2, -84), t = 0, n = 42, e = thing("ball", "ball", p), me = true})
		for i in 14: G.fxn.smoke(p + Vector3(rv(-1, 1), rv(-.6, 1), 0), Vector3(rv(-.12, .12), rv(0, .1), rv(-.6, -.1)), rv(2, 4), rv(20, 44), Color(.7, .68, .64, .6), 1.5 if i < 3 else 0.0)
		G.fxn.flash(p, Color(1, .7, .3), 7)
		G.snd.play("boom", .9)
		G.cc("cannon booms", 40)
		G.shake = 8
		G.buzz(40)
	for k in a.buf: if not fire or r.cd < 30: a.buf[k] = 0
	for k in ["u", "d", "b"]: a.I[k] = 0
	if a.I.get("r", 0): V.look = 1
	elif a.I.get("l", 0): V.look = -1
	V.ghost.x = a.x + V.look * 3000
	V.ghost.st = "idle"
	V.ghost.d = a.d
	V.ghost.n = 1
	V.tgt = V.ghost
	a.go = 9.0
	G.step(a, V.ghost)
	a.x = clampf(a.x, 210, 1090)
	G.target(a)
	G.F3[0].spring(a.vx * a.f * .6, G.t)
	for q in r.ships:
		var e: Dictionary = q.e
		if q.down:
			q.down += 1
			e.at3.y = -.0022 * q.down * q.down
			e.roll = minf(.7, q.down * .006) * q.d
			if q.down % 3 == 0 and q.down < 110: G.fxn.smoke(Vector3(q.x + rv(-12, 12), rv(4, 16), q.z), Vector3(rv(-.1, .1), rv(.2, .5), 0), rv(6, 11), rv(40, 70), Color(.08, .07, .065, .8), rv(.7, 1.1) if q.down < 60 else 0.0)
			if q.down > 130: e.age = -9999
			continue
		q.x += q.v * q.d
		if absf(q.x - CAMX) > 128: q.d = -int(signf(q.x - CAMX))
		e.at3 = Vector3(q.x, -.6 + sin(r.t * .03 + e.id) * .35, q.z)
		e.yaw = 0.0 if q.d > 0 else PI
		e.x = q.x * U
		e.age += 1
		q.t -= 1
		if q.t <= 0 and absf(q.x - CAMX) < 110:
			q.t = randi_range(120, 200) - 8 * V.lv() - 12 * G.lvl
			var tx := clampf(a.x + a.vx * 20 + rv(-50, 50), 215, 1085)
			var p := Vector3(q.x, 8, q.z)
			r.balls.append({p = p, a = p, b = Vector3(tx / U, .6, 0), t = 0, n = 74, e = thing("ball", "ball", p), me = false})
			for i in 8: G.fxn.smoke(p + Vector3(rv(-2, 2), rv(-1, 1), 3), Vector3(rv(-.1, .1), .08, .3), rv(3, 6), rv(30, 50), Color(.7, .68, .64, .6), 1.5 if i < 2 else 0.0)
			G.snd.play("boom", .4, .7)
			G.cc("distant cannon", 40)
	r.ships = r.ships.filter(func(q): return q.e.age > -5000)
	for b in r.balls:
		b.t += 1
		var u: float = b.t / float(b.n)
		b.p = b.a.lerp(b.b, u) + Vector3(0, sin(u * PI) * (13.0 if b.me else 30.0), 0)
		b.e.at3 = b.p
		b.e.x = b.p.x * U
		if b.t % 2 == 0: G.fxn.smoke(b.p, Vector3.ZERO, .9, 18, Color(.4, .38, .36, .4))
		if b.me and b.t > 24:
			for q in r.ships:
				if q.down or b.e.age < 0: continue
				# the shot reaches each ship at her own distance
				var at: float = (b.a.z - q.z) / (b.a.z - b.b.z)
				var hx := aim(b.a.x * U, q.z)
				if u >= minf(at, .98) and u < at + .12 and absf(hx - q.x) < 12.2 * q.e.sc / 1.35:
					b.e.age = -9999
					hit_ship(q, Vector3(hx, 5, q.z))
		if b.t >= b.n and b.e.age > -5000:
			b.e.age = -9999
			if b.me:
				for i in 16: G.fxn.spray(b.b + Vector3(rv(-1, 1), 0, 0), 1, rv(2, 4), Vector3(rv(-.2, .2), rv(.4, 1.1), 0))
				G.snd.play("wave", .35, 1.4)
			else:
				G.fxn.boom(b.b, .9, G)
				G.shake = 9
				G.snd.play("boom", .7)
				if absf(a.x - b.b.x * U) < 52 and r.inv == 0 and a.hp > 0:
					a.hp = maxf(0, a.hp - 25)
					r.inv = 70
					a.flash = 6
					G.set_(a, "hit")
					a.stun = 24
					G.buzz(90)
					G.cc("the deck explodes", 50)
	r.balls = r.balls.filter(func(b): return b.e.age > -5000)
	V.items = V.items.filter(func(e): return e.age > -5000)
	var live: int = r.ships.filter(func(q): return not q.down).size()
	if live < (2 if r.sunk < 3 else 3) and r.left > (1 if live else 0) and r.t % 50 == 0: launch()
	if a.hp <= 0 and r.end == 0:
		G.set_(a, "down")
		r.end = -1
		return V.show_card("Sunk", "", "Your ship goes down with all her flags up.", "Try again", func(): V.go(V.node), true)
	if r.sunk >= r.all:
		r.end += 1
		if r.end > 100:
			var hp := a.hp
			V.run = {}
			V.items = []
			V.pay(40 + 5 * r.all)
			var t: String = "Not a scratch on the deck. " + V.piece() if hp >= 75 else "Lose less than half your health for a piece of marble."
			V.finish(1)
			G.set_(a, "win")
			V.show_card("The sea is yours", "+%d coins" % (40 + 5 * r.all), t, "Back to the map", func(): V.show_camp())
func hit_ship(q: Dictionary, p: Vector3):
	q.hp -= 1
	G.fxn.boom(p, 2.4, G)
	for i in 10: G.fxn.ember(p + Vector3(rv(-6, 6), rv(-2, 6), 2), Vector3(rv(-.6, .6), rv(.2, 1.0), 0), 40)
	G.fxn.rubble(p, 14, 1.6, Color(.2, .12, .06), 1.4)
	G.snd.play("boom", .8, .8)
	G.cc("wood splinters", 50)
	G.shake = 6
	if q.hp > 0: return G.say("", "%d more" % q.hp, 40)
	q.down = 1
	V.run.sunk += 1
	V.pay(3)
	G.say("", "%d of %d" % [V.run.sunk, V.run.all], 50)

# ---------- the night watch: be a statue when the lamp comes by ----------
const SEE := 250.0
func watch():
	G.fxn.warm(["watch" if V.node.st == "museum" else "agent", "ped", "key"])
	V.run = {k = "h", t = 0, got = 0, room = 0, keys = 0, men = [], peds = [], al = 0, inv = 0, st = 0.0, wipe = 0}
	G.f[0].hp = 100
	room()
	tip(("Hold Freeze next to a pedestal" if touch() else "Hold Space next to a pedestal") + " and the guards will think you’re a statue. Three keys open the door.")
	V.bt = 460
func room():
	var r: Dictionary = V.run
	V.items = []
	r.men = []
	r.peds = []
	var lo: float = V.lo
	var hi: float = V.hi
	var a: Game.FS = G.f[0]
	a.x = lo + 60
	a.y = 0
	var n := int((hi - lo) / 330)
	for i in n:
		var x := lo + (hi - lo) * (i + .75) / (n + .3)
		r.peds.append(x)
		thing("ped", "deco", Vector3(x / U, 0, -7.0)).still = true
	var g := int(V.node.get("g", 2)) - int(r.room == 0)
	for i in g:
		var w := (hi - lo - 380) / g
		var m := {x0 = lo + 330 + w * i, x1 = lo + 330 + w * (i + 1) + 40, x = lo + 330 + w * (i + rv(.4, .9)), d = -1 if randf() < .5 else 1, v = rv(2.3, 2.9) + .15 * G.lvl, stop = 0, e = thing("watch" if V.node.st == "museum" else "agent", "man", Vector3.ZERO)}
		r.men.append(m)
	for i in ([1, 2][r.room]):
		var x: float = lo + (hi - lo) * ([.8] if r.room == 0 else [.45, .88])[i]
		thing("key", "key", Vector3(x / U, 7, .5))
func watch_tick():
	var r: Dictionary = V.run
	var a: Game.FS = G.f[0]
	r.inv = maxi(0, r.inv - 1)
	if r.wipe > 0:
		r.wipe += 1
		V.shade.color = Color(0, 0, 0, clampf(1 - absf(r.wipe - 14) / 11.0, 0, 1))
		if r.wipe == 14:
			r.room += 1
			room()
			G.shown = false
		if r.wipe > 26:
			r.wipe = 0
			V.shade.color.a = 0
		return
	var hold: bool = a.I.get("b", 0)
	var pd := -1e9
	for p in r.peds: if absf(p - a.x) < absf(pd - a.x): pd = p
	var near := absf(pd - a.x) < 85
	var up: bool = hold and near and a.st in ["idle", "walk", "statue", "crouch", "block", "land"]
	if up:
		# one hop up, and then not a muscle moves
		if a.st != "statue":
			G.set_(a, "statue")
			G.F3[0].look_param("stone", 1)
			a.turn = 0.0
			a.vx = 0
			G.snd.play("stone", .5, 1.4)
			G.cc("stone settles", 40)
		a.turn = minf(1, a.turn + .09)
		r.st = minf(1, r.st + .11)
		a.x += clampf(pd - a.x, -7, 7)
		a.y = -5.2 * U * r.st - sin(r.st * PI) * 14
		a.t += 1
		for k in a.buf: a.buf[k] = 0
	else:
		if a.st == "statue":
			G.set_(a, "idle")
			G.F3[0].look_param("stone", 0)
			G.F3[0].look_param("turn", 1.0)
			a.turn = 1.0
		r.st = maxf(0, r.st - .14)
		a.y = -5.2 * U * r.st
		for k in a.buf: a.buf[k] = 0
		for k in ["u", "d", "b"]: a.I[k] = 0 if k != "b" else a.I.get("b", 0)
		if hold and not near and r.t % 90 == 0: G.say("", "Too far from a pedestal", 40)
		if a.I.get("r", 0): V.look = 1
		elif a.I.get("l", 0): V.look = -1
		V.ghost.x = a.x + V.look * 3000
		V.ghost.st = "idle"
		V.ghost.d = a.d
		V.ghost.n = 1
		V.tgt = V.ghost
		a.go = 6.2
		var b0: int = a.I.get("b", 0)
		a.I.b = 0
		if r.st == 0: G.step(a, V.ghost)
		a.I.b = b0
	a.x = clampf(a.x, V.lo + 20, V.hi)
	G.target(a)
	if a.st != "statue": G.F3[0].spring(a.vx * a.f * .6, G.t)
	var seen := false
	for m in r.men:
		var e: Dictionary = m.e
		if m.stop > 0:
			m.stop -= 1
			if m.stop == 0: m.d = -m.d if m.get("flip") else m.d
		else:
			m.x += m.v * m.d
			e.age += m.v / 6.6
			if m.d > 0 and m.x > m.x1 or m.d < 0 and m.x < m.x0:
				m.stop = randi_range(24, 70)
				m.flip = true
			elif randf() < .0035:
				# a long look at the statues
				m.stop = randi_range(50, 100)
				m.flip = false
		e.at3 = Vector3(m.x / U, 0, 1.5)
		e.yaw = move_toward(e.yaw, 0.0 if m.d > 0 else PI, .14)
		e.x = m.x
		if int(e.age) % 16 == 0 and m.stop == 0 and absf(m.x - a.x) < 420: G.snd.play("step_stone", .4)
		var d: float = (a.x - m.x) * m.d
		if d > -30 and d < SEE and a.st != "statue" and r.inv == 0: seen = true
	r.al = mini(30, r.al + 1) if seen else maxi(0, r.al - 1)
	if seen and r.al == 3:
		G.snd.play("clang", .5, 1.6)
		G.cc("“Who’s there?”", 60)
	if r.al >= 20: caught()
	for e in V.items:
		if e.what != "key": continue
		e.yaw = r.t * .05
		e.at3.y = 7 + sin(r.t * .06) * .5
		if absf(e.x - a.x) < 40 and a.st != "statue":
			e.age = -9999
			r.keys += 1
			G.spark(e.x, -90, Color("#ffd76a"), 12)
			G.snd.play("unlock", .7, 1.3)
			G.cc("keys jingle", 50)
			G.say("", "Key %d of 3" % r.keys, 60)
	V.items = V.items.filter(func(e): return e.age > -5000)
	if a.x > V.hi - 30:
		if V.items.any(func(e): return e.what == "key"):
			if r.t % 80 == 0: G.say("", "There is still a key in this room", 60)
		elif r.room == 0: r.wipe = 1
		else:
			var hp := a.hp
			V.run = {}
			V.items = []
			G.look = ""
			V.pay(60)
			var t: String = "Nobody saw a thing. " + V.piece() if hp > 90 else "Don’t get caught once for a piece of marble."
			V.finish(1)
			G.set_(a, "win")
			V.show_card("The lock turns", "+60 coins", t, "Back to the map", func(): V.show_camp())
func caught():
	var r: Dictionary = V.run
	var a: Game.FS = G.f[0]
	r.al = 0
	r.inv = 110
	a.hp = maxf(0, a.hp - 34)
	a.flash = 6
	G.shake = 10
	G.buzz(120)
	G.snd.play("horn", .8)
	G.cc("whistle blows", 70)
	if a.hp <= 0:
		G.set_(a, "statue")
		G.F3[0].look_param("stone", 1)
		a.turn = 1.0
		return V.show_card("Caught", "", "They were short one statue. Not anymore.", "Try again", func(): V.go(V.node), true)
	G.say("Caught", "", 60)
	# back to the last pedestal, and the guards walk off
	var b: float = V.lo + 60
	for p in r.peds: if p < a.x - 60: b = p
	a.x = b
	a.y = 0
	for m in r.men:
		m.stop = 0
		m.d = 1 if m.x > a.x else -1
		if absf(m.x - a.x) < 330: m.x = clampf(a.x + m.d * 380, V.lo + 40, V.hi)

# ---------- shared by all three ----------
# drivers stand in their carts, statues stand on their pedestals
func seat(i: int, m):
	match V.run.get("k", ""):
		"c":
			var c: Dictionary = V.run.cars[i]
			var b := Basis(Vector3.UP, c.h)
			m.transform = Transform3D(b, c.e.at3 + b * Vector3(3.4, 4.7 + sin(c.e.age * .8 + i) * .12, 0) * CART) * Transform3D(Basis(Vector3.UP, PI / 2).scaled(Vector3.ONE * CART), Vector3.ZERO)
		"h": m.position.z = -7.0 * V.run.st
func cam() -> Dictionary:
	match V.run.get("k", ""):
		"c":
			# above and behind the cart, turning with it, so the hurdles ahead are always in view
			var vs := get_viewport().get_visible_rect().size
			var tall := vs.x < vs.y
			var q := track(V.run.cars[0].P, 1)
			var d := Vector3(cos(V.run.ch), 0, -sin(V.run.ch))
			var at := Vector3(q.x / U, 0, q.z)
			return {k = "race", p = at - d * (22.0 if tall else 25.0) + Vector3(0, 43 if tall else 29, 0), l = at + d * 25, v = 62.0 if tall else 52.0, near = 31.0 if tall else 22.0, cut = true}
		"s": return {k = "sea", p = Vector3(CAMX, 25, CZ), l = Vector3(CAMX, 4.5, -46), v = 48.0, cut = true}
	return {}
func draw(fx, _t: float):
	var r: Dictionary = V.run
	match r.get("k", ""):
		"s":
			var a: Game.FS = G.f[0]
			var p := Vector3(a.x / U, 9, -14)
			var q := Vector3(aim(a.x, -84), 2, -84)
			var ok: bool = r.cd == 0
			for i in range(3, 15):
				var u := i / 15.0
				fx.hot.dot(p.lerp(q, u) + Vector3(0, sin(u * PI) * 13, 0), .9 + u * 1.6, Color(3.2, 2.6, 1) if ok else Color(.8, .8, .8), .75)
			hoop(fx, q + Vector3(0, -1.4, 0), 7, Color(1, .85, .3, .9) if ok else Color(.7, .7, .7, .5), 1.4)
			for b in r.balls: if not b.me: hoop(fx, Vector3(b.b.x, .15, 0), 4.3, Color(1, .15, .08, .95), .9 + .5 * sin(r.t * .3))
		"h":
			for m in r.men:
				var x: float = m.x / U
				var d: float = m.d * absf(cos(m.e.yaw))
				var e := x + d * SEE / U
				var c := Color(1, .72, .3, .34) if r.al < 3 else Color(1, .2, .1, .5)
				var z := Color(c.r, c.g, c.b, 0)
				var h := Vector3(x + d * 3.4, 8.6, 1.5)
				# light in the air, and light on the floor
				fx.quad(h + Vector3(0, .4, 0), h - Vector3(0, .4, 0), Vector3(e, 15, .8), Vector3(e, .2, .8), c, z)
				fx.quad(Vector3(x + d * 3, .16, -.5), Vector3(x + d * 3, .16, 3.5), Vector3(e, .16, -6), Vector3(e, .16, 9), c, z)
				fx.hot.dot(h, 3.2, Color(3, 2.1, .9), .9)
func hoop(fx, p: Vector3, R: float, c: Color, w: float):
	for i in 28:
		var u := i / 28.0 * TAU
		var v := (i + 1) / 28.0 * TAU
		fx.quad(p + Vector3(cos(u), 0, sin(u)) * R, p + Vector3(cos(v), 0, sin(v)) * R, p + Vector3(cos(u), 0, sin(u)) * (R + w), p + Vector3(cos(v), 0, sin(v)) * (R + w), c, c)
func hud(h):
	var ui = G.ui
	var r: Dictionary = V.run
	var x := 40.0
	match r.get("k", ""):
		"c":
			h.txt(Vector2(x, 222), ["", "First", "Second", "Third"][rank()], 46, ui.SUN, ui.ft)
			h.txt(Vector2(x, 262), "Lap %d of %d" % [mini(LAPS, r.go + 1), LAPS], 30, ui.WHITE, ui.fb)
		"s": h.txt(Vector2(x, 216), "Ships sunk: %d of %d" % [r.sunk, r.all], 34, ui.SUN, ui.fb)
		"h":
			h.txt(Vector2(x, 216), "Keys: %d of 3" % r.keys, 34, ui.SUN, ui.fb)
			if r.al > 2:
				var a: Game.FS = G.f[0]
				var q: Vector2 = G.cam.unproject_position(G.F3[0].at(4, Vector3(0, 4.2, 0)))
				h.txt(q, "!", 40 + r.al * 2, Color("#ff5a3a"), ui.ft, 1)

# ---------- the bosses' own places ----------
var marks := []
var hz := 0
func reset():
	marks = []
	hz = 0
func boss() -> Dictionary: return V.A.boss.get(V.area.get("who", ""), {}) if V.node.get("boss") and not V.pro else {}
func boss_tick():
	var b := boss()
	if b.is_empty(): return
	weather(G.look)
	var g: Game.FS = G.f[1]
	var a: Game.FS = G.f[0]
	for m in marks:
		m.t += 1
		if m.t % 11 == 1: G.ring(m.x, .42, Color(1, .22, .1))
		if m.t == 48:
			var kd: Dictionary = {arrow = {k = "rain", vy = 17.0, w = 16.0, h = 40.0, d = 7.0}, flame = {k = "flame", y = -90.0, w = 40.0, h = 90.0, d = 9.0, life = 26}, wind = {k = "tornado", y = -112.0, vx = 1.2 * signf(a.x - m.x), w = 40.0, h = 108.0, d = 9.0, life = 70}, ball = {k = "ball", vy = 14.0, d = 10.0}, shell = {k = "ball", vy = 16.0, d = 10.0}, ice = {k = "icicle", vy = 13.0, w = 18.0, h = 40.0, d = 9.0}, medal = {k = "medl", vy = 11.0, w = 22.0, h = 30.0, d = 8.0}, plinth = {k = "plinth", vy = 12.0, w = 32.0, h = 34.0, d = 10.0}}[b.h].duplicate()
			var vy: float = kd.get("vy", 0.0)
			kd.merge({x = m.x, y = -vy * 14.0 - 60, vx = 0.0, life = 60, kd = 1, push = 5.0, all = 1, sp = true})
			G.shot(g, kd)
			if b.h in ["flame", "wind"]: G.snd.play({flame = "fire", wind = "wind"}[b.h], .7)
		elif m.t == 62 and b.h in ["ball", "shell"]: G.snd.play("boom", .7)
	marks = marks.filter(func(m): return m.t < 64)
	if g.hp > 70 or g.hp <= 0 or a.hp <= 0: return
	hz += 1
	if hz == 1:
		G.say(b.hn, "Stay off the red rings. They hit your rival too.", 110)
		G.cc(b.hc)
	if hz % (250 if g.hp > 35 else 175) == 40:
		var n := 1 + int(g.hp < 40) + int(G.lvl > 0 and randf() < .5)
		for i in n: marks.append({x = clampf((a.x if i == 0 else a.x + rv(-260, 260)), G.B0 + 20, G.B1 - 20), t = -8 * i})
		G.cc(b.hc, 60)
func weather(k: String):
	var x: float = G.CM.x
	var fx = G.fxn
	match k:
		"nero", "napo":
			if G.t % (2 if k == "nero" else 5) == 0: fx.ember(Vector3(x + rv(-36, 36), rv(0, 6), rv(-16, 8)), Vector3(rv(-.05, .15), rv(.1, .32), 0), rv(60, 120), Color(3.4, 1.4, .4))
			if G.t % (7 if k == "nero" else 4) == 0: fx.smoke(Vector3(x + rv(-46, 46), rv(0, 9), rv(-26, -14)), Vector3(rv(.03, .12), .06, 0), rv(7, 13), rv(80, 130), Color(.1, .08, .07, .34) if k == "nero" else Color(.42, .4, .37, .3), 0.0)
		"blac":
			for i in 5: fx.add(3, Vector3(x + rv(-44, 44), rv(24, 40), rv(-14, 14)), Vector3(-.35, -2.0, 0), .16, 0, 20, Color(.5, .62, .8, .5), 0, 0, 1.0)
			if G.t % 420 == 0:
				G.arena.env.tonemap_exposure *= 3.2
				G.snd.play("boom", .5, .5)
				G.cc("thunder", 60)
		"stal", "ceau":
			for i in (4 if k == "stal" else 2): fx.add(3, Vector3(x + rv(-50, 40), rv(10, 34), rv(-16, 14)), Vector3(rv(.15, .6), rv(-.4, -.2), 0), rv(.16, .34), 0, 90, Color(1.1, 1.2, 1.35, .8), 0, 0, 1.0)
		"wuze":
			if G.t % 3 == 0: fx.slips(Vector3(x + rv(-50, 10), rv(4, 26), rv(-10, 8)), 1, .5, [Color(.95, .55, .62, .1), Color(1, .8, .84, .1), Color(.85, .7, .2, .1)], .1, 110)
		"alex":
			if G.t % 6 == 0: fx.smoke(Vector3(x + rv(-46, 46), .6, rv(-22, -10)), Vector3(.12, .03, 0), rv(4, 8), rv(60, 100), Color(.6, .44, .28, .25))
		"cura":
			if G.t % 4 == 0: fx.ember(Vector3(x + rv(-34, 34), rv(0, 20), rv(-12, 6)), Vector3(rv(-.03, .03), rv(.02, .1), 0), rv(80, 140), Color(1.2, 1.9, 1.5))
