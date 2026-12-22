extends SceneTree
# tangents and vertex order from the engine, saved for the packer
func _init():
	for f in DirAccess.get_files_at("res://fighters/"):
		if f.ends_with("_skin.res"):
			var a: Array = load("res://fighters/" + f).surface_get_arrays(0)
			var h := FileAccess.open("/home/claude/gd/raw_t/" + f.replace("_skin.res", ".bin"), FileAccess.WRITE)
			h.store_buffer(a[Mesh.ARRAY_TANGENT].to_byte_array())
	print(Image.FORMAT_RGBA16, " ", Image.FORMAT_RG16)
	quit()
