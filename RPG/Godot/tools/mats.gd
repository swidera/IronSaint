extends SceneTree
func _init():
	var s = load("res://Characters/Teren/Teren.glb").instantiate()
	for n in s.find_children("*", "MeshInstance3D", true, false):
		var m: StandardMaterial3D = n.mesh.surface_get_material(0)
		print(n.name, " transp=", m.transparency, " vcol=", m.vertex_color_use_as_albedo, " cull=", m.cull_mode, " tex=", m.albedo_texture, " fmt_has_color=", (n.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_COLOR) != 0)
	quit()
