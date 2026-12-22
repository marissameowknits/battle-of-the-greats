extends SceneTree
# marble shard and falling pedestal for the Curator
func keep(n: Node3D, p: String):
	n.set_meta("F", 0)
	for c in n.get_children(): c.owner = n
	var s := PackedScene.new()
	s.pack(n)
	ResourceSaver.save(s, p, ResourceSaver.FLAG_COMPRESS)
	print(p)
func mat(c: String, r: float, m := 0.0) -> StandardMaterial3D:
	var q := StandardMaterial3D.new()
	q.albedo_color = Color(c)
	q.roughness = r
	q.metallic = m
	return q
func add(n: Node3D, m: Mesh, t: Transform3D, k: Material):
	var i := MeshInstance3D.new()
	i.mesh = m
	i.transform = t
	i.material_override = k
	n.add_child(i)
func _init():
	var mb := mat("#d8d2c6", .4)
	var au := mat("#e0aa3e", .28, 1.0)
	var n := Node3D.new()
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 4
	for i in 5:
		var c := PrismMesh.new()
		c.size = Vector3(.9 - i * .1, 3.4 - i * .45, .7)
		add(n, c, Transform3D(Basis(Vector3.BACK, -PI / 2 + rnd.randf_range(-.3, .3)) * Basis(Vector3.UP, i * 1.3), Vector3(rnd.randf_range(-.7, .7), rnd.randf_range(-.7, .7), rnd.randf_range(-.5, .5))), mb if i % 3 else au)
	keep(n, "res://fxm/shard.scn")
	n = Node3D.new()
	for q in [[4.6, .7, -2.6, mb], [3.7, 4.2, -.2, mb], [4.5, .7, 2.2, mb], [4.0, .16, 1.75, au], [4.0, .16, -2.1, au]]:
		var b := BoxMesh.new()
		b.size = Vector3(q[0], q[1], q[0])
		add(n, b, Transform3D(Basis(), Vector3(0, q[2], 0)), q[3])
	var pl := BoxMesh.new()
	pl.size = Vector3(1.8, .7, .1)
	add(n, pl, Transform3D(Basis(), Vector3(0, .2, 1.9)), au)
	keep(n, "res://fxm/plinth.scn")
	quit()
