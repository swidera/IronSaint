extends SceneTree
func _init():
	var s = load("res://Characters/Teren/Teren.glb").instantiate()
	_walk(s, "")
	quit()
func _walk(n, ind):
	var extra = ""
	if n is Skeleton3D:
		var names = []
		for i in n.get_bone_count(): names.append(n.get_bone_name(i))
		extra = str(names)
	if n is MeshInstance3D:
		extra = "surf=%d blend=%d mats=%s" % [n.mesh.get_surface_count(), n.mesh.get_blend_shape_count(), [n.mesh.surface_get_material(0)]]
	print(ind, n.name, " [", n.get_class(), "] ", extra, " path=", n.owner.get_path_to(n) if n.owner else "")
	for c in n.get_children(): _walk(c, ind + "  ")
