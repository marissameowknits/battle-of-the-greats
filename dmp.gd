extends Node
# writes joint matrices of fighters in chosen poses, for the soldiers and riders in Supers
func _ready():
	var J: Array = JSON.parse_string(FileAccess.get_file_as_string("/home/claude/sup/want.json"))
	var P: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json")).poses
	var out := {}
	for q in J:
		var b := Fighter3.new()
		add_child(b)
		b.setup(q.id, bool(q.get("cape", false)))
		b.face("calm", [0, 0])
		var fr := []
		for k in q.frames:
			var o := {rot = 0.0, jaw = 0.0, breath = 0.0, look = 30.0, plant = 0.0, dip = 0.0, sz = 0.0, dn = 1}
			var p: Array = (P[q.pose] if q.pose is String else q.pose).duplicate()
			if q.has("clip"): o.cl = [q.clip, k * float(q.len) / q.frames, 1.0, float(q.up), 0.0]
			b.sw = [q.get("sw", [20, 14])[0] + 5 * sin(TAU * k / q.frames), q.get("sw", [20, 14])[1] + 6 * sin(TAU * k / q.frames - 1), 0]
			b.pose(p, o)
			var r := []
			for i in 27:
				var m := RenderingServer.skeleton_bone_get_transform(b.sk, i)
				r.append([m.basis.x.x, m.basis.y.x, m.basis.z.x, m.origin.x, m.basis.x.y, m.basis.y.y, m.basis.z.y, m.origin.y, m.basis.x.z, m.basis.y.z, m.basis.z.z, m.origin.z])
			fr.append(r)
		out[q.name] = fr
	FileAccess.open("/home/claude/sup/bones.json", FileAccess.WRITE).store_string(JSON.stringify(out))
	print("CLIPS ", Fighter3.MV.i if "MV" in Fighter3 else "")
	get_tree().quit()
