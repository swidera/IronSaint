@tool
extends EditorScenePostImport
## Fixes what glTF can't carry for Teren: hair cards use their vertex colour (tint + edge fade) and an
## alpha-tested, double-sided material; the eyes blend their transparent cornea; skin gets a softer sheen.

func _post_import(scene: Node) -> Object:
	for n in scene.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i) as StandardMaterial3D
			if m == null:
				continue
			match String(mi.name):
				"Teren_HairCards":
					m.vertex_color_use_as_albedo = true
					m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
					m.alpha_scissor_threshold = 0.35
					m.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE
					m.cull_mode = BaseMaterial3D.CULL_DISABLED
					m.roughness = 0.8
					m.metallic_specular = 0.25
				"Teren_Eyes":
					m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					m.roughness = 0.08
				"Teren_Body":
					m.roughness = 0.62
					m.metallic_specular = 0.35
					m.cull_mode = BaseMaterial3D.CULL_BACK
				"Teren_Eyebrows", "Teren_Eyelashes":
					m.roughness = 0.7
					m.metallic_specular = 0.2
	return scene
