extends Node3D
## Practice yard: a walled sand yard behind the ludus at dawn. Built in code so the layout is
## easy to tweak and the art can be swapped piece by piece later (each block is a stand-in).
## Teren spawns here with training dummies. Esc frees the mouse, F5 restarts.

const SAND := Color(0.66, 0.53, 0.38)
const STONE := Color(0.62, 0.56, 0.48)
const PLASTER := Color(0.78, 0.68, 0.55)
const WOOD := Color(0.33, 0.22, 0.14)
const ACCENT := Color(0.62, 0.09, 0.06)    # the one hot colour: banners and cloth
const BRONZE := Color(0.55, 0.38, 0.18)

var player: TerenPlayer
var hud: Label
var hits_label: Label
var total_hits := 0
var best_combo := 0


func _ready() -> void:
	InputSetup.ensure()
	_environment()
	_ground_and_walls()
	_props()
	_dummies()
	player = TerenPlayer.new()
	player.position = Vector3(0, 0.05, 6.0)
	add_child(player)
	player.combo_changed.connect(_on_combo)
	_hud()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("restart"):
		get_tree().reload_current_scene()


# ------------------------------------------------------------------ light + mood
func _environment() -> void:
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.30, 0.42, 0.62)
	sky_mat.sky_horizon_color = Color(0.95, 0.66, 0.44)
	sky_mat.ground_horizon_color = Color(0.55, 0.42, 0.32)
	sky_mat.ground_bottom_color = Color(0.18, 0.14, 0.12)
	sky_mat.sun_angle_max = 18.0
	var sky := Sky.new()
	sky.sky_material = sky_mat
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_color = Color(0.55, 0.66, 0.85)
	env.ambient_light_sky_contribution = 0.7
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.05
	env.ssao_enabled = true
	env.ssao_intensity = 1.6
	env.ssil_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.55
	env.glow_bloom = 0.08
	env.glow_hdr_threshold = 1.1
	env.fog_enabled = true
	env.fog_light_color = Color(0.86, 0.68, 0.52)
	env.fog_density = 0.004
	env.fog_sky_affect = 0.3
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.012
	env.volumetric_fog_albedo = Color(1.0, 0.86, 0.72)
	env.volumetric_fog_anisotropy = 0.6
	env.adjustment_enabled = true
	env.adjustment_saturation = 0.9
	env.adjustment_contrast = 1.08
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	# low warm dawn sun raking across the yard (long shadows + light shafts in the haze)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.72, 0.48)
	sun.light_energy = 2.4
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 45.0
	sun.light_volumetric_fog_energy = 1.4
	add_child(sun)
	sun.look_at_from_position(Vector3(-20, 9, -14), Vector3.ZERO, Vector3.UP)
	# cool bounce from the open sky side
	var fill := DirectionalLight3D.new()
	fill.light_color = Color(0.55, 0.68, 1.0)
	fill.light_energy = 0.35
	add_child(fill)
	fill.look_at_from_position(Vector3(15, 10, 12), Vector3.ZERO, Vector3.UP)


# ------------------------------------------------------------------ yard
func _mat(c: Color, rough := 0.9, noise_amt := 0.18, uv_scale := 6.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	if noise_amt > 0.0:
		var n := FastNoiseLite.new()
		n.frequency = 0.02
		n.fractal_octaves = 4
		var tex := NoiseTexture2D.new()
		tex.noise = n
		tex.seamless = true
		tex.width = 512
		tex.height = 512
		var grad := Gradient.new()
		grad.set_color(0, Color(1 - noise_amt, 1 - noise_amt, 1 - noise_amt))
		grad.set_color(1, Color(1, 1, 1))
		tex.color_ramp = grad
		m.albedo_texture = tex
		m.uv1_scale = Vector3(uv_scale, uv_scale, uv_scale)
		m.uv1_triplanar = true
		var bump := NoiseTexture2D.new()
		bump.noise = n
		bump.seamless = true
		bump.as_normal_map = true
		bump.bump_strength = 4.0
		m.normal_enabled = true
		m.normal_texture = bump
		m.normal_scale = 0.5
	return m


func _box(size: Vector3, pos: Vector3, mat: Material, collide := true, rot_y := 0.0) -> Node3D:
	var root: Node3D
	if collide:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = size
		cs.shape = bs
		sb.add_child(cs)
		root = sb
	else:
		root = Node3D.new()
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	root.add_child(mi)
	root.position = pos
	root.rotation.y = rot_y
	add_child(root)
	return root


func _cyl(r: float, h: float, pos: Vector3, mat: Material, collide := true) -> Node3D:
	var root: Node3D
	if collide:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var sh := CylinderShape3D.new()
		sh.radius = r
		sh.height = h
		cs.shape = sh
		sb.add_child(cs)
		root = sb
	else:
		root = Node3D.new()
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r * 0.92
	cm.bottom_radius = r
	cm.height = h
	cm.radial_segments = 20
	mi.mesh = cm
	mi.material_override = mat
	root.add_child(mi)
	root.position = pos
	add_child(root)
	return root


func _ground_and_walls() -> void:
	var sand := _mat(SAND, 0.97, 0.22, 10.0)
	var ground := _box(Vector3(80, 1, 80), Vector3(0, -0.5, 0), sand)
	ground.name = "Ground"
	var stone := _mat(STONE, 0.9, 0.25, 2.0)
	var plaster := _mat(PLASTER, 0.92, 0.2, 1.5)
	# yard is 24 x 30 m; plastered walls on a stone plinth, open archway at the south end
	var w := 12.0
	var d := 15.0
	var h := 4.2
	for side in [-1.0, 1.0]:
		_box(Vector3(0.6, h, 2 * d), Vector3(side * w, h / 2, 0), plaster)
		_box(Vector3(0.75, 0.6, 2 * d), Vector3(side * w, 0.3, 0), stone)
	_box(Vector3(2 * w, h, 0.6), Vector3(0, h / 2, -d), plaster)
	_box(Vector3(2 * w, 0.6, 0.75), Vector3(0, 0.3, -d), stone)
	for side in [-1.0, 1.0]:
		_box(Vector3(w - 2.0, h, 0.6), Vector3(side * (w + 2.0) / 2, h / 2, d), plaster)
	_box(Vector3(4.6, 0.8, 0.8), Vector3(0, h - 0.4, d), stone)   # lintel over the gate
	# colonnade along the north wall (shade, depth, rhythm)
	for i in 9:
		var x := -9.6 + i * 2.4
		_cyl(0.26, 3.6, Vector3(x, 1.8, -d + 2.6), stone)
		_box(Vector3(0.7, 0.25, 0.7), Vector3(x, 3.72, -d + 2.6), stone, false)
	_box(Vector3(2 * w - 1, 0.35, 3.2), Vector3(0, 3.95, -d + 1.5), _mat(WOOD, 0.85, 0.2, 3.0))
	# roof tiles stand-in over the colonnade
	var tile := _mat(Color(0.55, 0.26, 0.16), 0.8, 0.2, 4.0)
	var roof := _box(Vector3(2 * w - 1, 0.2, 3.6), Vector3(0, 4.35, -d + 1.4), tile, false)
	roof.rotation.x = -0.25


func _props() -> void:
	var wood := _mat(WOOD, 0.85, 0.2, 3.0)
	var bronze := _mat(BRONZE, 0.35, 0.1, 2.0)
	bronze.metallic = 0.85
	var cloth := _mat(ACCENT, 0.9, 0.15, 2.0)
	# hanging banners on the walls: the hot accent against stone and sand
	for z in [-9.0, -3.0, 3.0, 9.0]:
		for side in [-1.0, 1.0]:
			var b := _box(Vector3(0.05, 2.4, 1.0), Vector3(side * 11.62, 2.6, z), cloth, false)
			b.rotation.z = 0.0
			_box(Vector3(0.1, 0.08, 1.3), Vector3(side * 11.6, 3.85, z), bronze, false)
	# weapon racks
	for i in 3:
		var x := -7.0 + i * 1.6
		_box(Vector3(1.2, 0.1, 0.3), Vector3(x, 1.1, -11.6), wood)
		_box(Vector3(0.1, 1.2, 0.1), Vector3(x - 0.55, 0.6, -11.6), wood, false)
		_box(Vector3(0.1, 1.2, 0.1), Vector3(x + 0.55, 0.6, -11.6), wood, false)
		for k in 3:
			var sword := _box(Vector3(0.05, 1.0, 0.08), Vector3(x - 0.35 + k * 0.35, 0.85, -11.45), bronze, false)
			sword.rotation.x = 0.18
	# brazier with a live flame (warm practical light in the shaded colonnade)
	for x in [-6.0, 6.0]:
		_cyl(0.35, 0.18, Vector3(x, 1.0, -11.2), bronze, false)
		_cyl(0.06, 1.0, Vector3(x, 0.5, -11.2), bronze)
		var fire := OmniLight3D.new()
		fire.light_color = Color(1.0, 0.55, 0.22)
		fire.light_energy = 3.0
		fire.omni_range = 6.0
		fire.shadow_enabled = true
		fire.position = Vector3(x, 1.35, -11.2)
		add_child(fire)
		var glow := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.22
		sm.height = 0.3
		glow.mesh = sm
		var gm := StandardMaterial3D.new()
		gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		gm.albedo_color = Color(1.0, 0.5, 0.15)
		gm.emission_enabled = true
		gm.emission = Color(1.0, 0.45, 0.12)
		gm.emission_energy_multiplier = 4.0
		glow.material_override = gm
		glow.position = Vector3(x, 1.18, -11.2)
		add_child(glow)
	# crates, amphorae, a water trough
	_box(Vector3(0.8, 0.8, 0.8), Vector3(9.5, 0.4, 11.5), wood, true, 0.3)
	_box(Vector3(0.7, 0.7, 0.7), Vector3(10.4, 0.35, 12.4), wood, true, -0.2)
	_box(Vector3(0.6, 0.6, 0.6), Vector3(9.8, 1.1, 11.6), wood, true, 0.5)
	_box(Vector3(2.4, 0.6, 0.8), Vector3(-10.2, 0.3, 8.0), _mat(STONE, 0.8, 0.25, 2.0))
	var terra := _mat(Color(0.62, 0.32, 0.2), 0.8, 0.15, 2.0)
	for i in 4:
		_cyl(0.22, 0.9, Vector3(-10.8 + (i % 2) * 0.5, 0.45, 11.0 + i * 0.45), terra)


func _dummies() -> void:
	var spots := [Vector3(-3.5, 0, -2.0), Vector3(0, 0, -3.0), Vector3(3.5, 0, -2.0), Vector3(0, 0, 1.5)]
	for p in spots:
		var dm := TrainingDummy.new()
		dm.position = p
		dm.rotation.y = randf_range(-0.4, 0.4)
		add_child(dm)
		dm.hit_taken.connect(_on_hit)


# ------------------------------------------------------------------ HUD
func _hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Label.new()
	hud.position = Vector2(24, 20)
	hud.add_theme_font_size_override("font_size", 18)
	hud.add_theme_color_override("font_color", Color(1, 0.93, 0.82))
	hud.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	hud.add_theme_constant_override("outline_size", 6)
	hud.text = "WASD move   Shift sprint   Space jump   Ctrl dodge\nLeft click combo   F heavy   Right click (hold) block\nMouse camera   Esc free mouse   F5 restart"
	layer.add_child(hud)
	hits_label = Label.new()
	hits_label.position = Vector2(24, 110)
	hits_label.add_theme_font_size_override("font_size", 22)
	hits_label.add_theme_color_override("font_color", Color(1, 0.75, 0.45))
	hits_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	hits_label.add_theme_constant_override("outline_size", 6)
	layer.add_child(hits_label)
	_refresh_hits(0)


func _on_hit(_d: TrainingDummy, _amount: int, _total: int) -> void:
	total_hits += 1
	_refresh_hits(player.combo_step + 1 if player.combo_step >= 0 else 0)


func _on_combo(step: int) -> void:
	best_combo = max(best_combo, step)
	_refresh_hits(step)


func _refresh_hits(step: int) -> void:
	var c := "" if step <= 0 else "   Combo %d" % step
	hits_label.text = "Hits %d%s" % [total_hits, c]
