class_name TrainingDummy
extends StaticBody3D
## A straw training dummy on a post. Takes hits, wobbles on a spring, flashes, and counts damage.

signal hit_taken(dummy: TrainingDummy, amount: int, total: int)

@export var max_hp := 300
var hp := 300
var _tilt := Vector2.ZERO      # current wobble (x: around X axis, y: around Z axis), radians
var _tilt_vel := Vector2.ZERO
var _flash := 0.0
var _pivot: Node3D
var _mat: StandardMaterial3D
var _label: Label3D


func _ready() -> void:
	hp = max_hp
	add_to_group("hittable")
	_build()


func _build() -> void:
	var post_mat := StandardMaterial3D.new()
	post_mat.albedo_color = Color(0.32, 0.22, 0.14)
	post_mat.roughness = 0.9
	var post := MeshInstance3D.new()
	var pm := CylinderMesh.new()
	pm.top_radius = 0.06
	pm.bottom_radius = 0.07
	pm.height = 0.5
	post.mesh = pm
	post.material_override = post_mat
	post.position.y = 0.25
	add_child(post)

	_pivot = Node3D.new()
	_pivot.position.y = 0.45
	add_child(_pivot)
	_mat = StandardMaterial3D.new()
	_mat.albedo_color = Color(0.72, 0.6, 0.38)
	_mat.roughness = 0.95
	var body := MeshInstance3D.new()
	var bm := CapsuleMesh.new()
	bm.radius = 0.24
	bm.height = 1.1
	body.mesh = bm
	body.material_override = _mat
	body.position.y = 0.6
	_pivot.add_child(body)
	var head := MeshInstance3D.new()
	var hm := SphereMesh.new()
	hm.radius = 0.17
	hm.height = 0.34
	head.mesh = hm
	head.material_override = _mat
	head.position.y = 1.32
	_pivot.add_child(head)
	var arm := MeshInstance3D.new()
	var am := CylinderMesh.new()
	am.top_radius = 0.04
	am.bottom_radius = 0.04
	am.height = 0.9
	arm.mesh = am
	arm.material_override = post_mat
	arm.rotation.z = PI / 2
	arm.position.y = 0.95
	_pivot.add_child(arm)
	for c in [body, head, arm, post]:
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

	var shape := CollisionShape3D.new()
	var cs := CapsuleShape3D.new()
	cs.radius = 0.28
	cs.height = 1.9
	shape.shape = cs
	shape.position.y = 0.95
	add_child(shape)

	_label = Label3D.new()
	_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_label.position.y = 2.05
	_label.font_size = 48
	_label.outline_size = 10
	_label.modulate = Color(1, 0.9, 0.75)
	_label.text = ""
	add_child(_label)


## Called by the player's attack. `from` is the attacker's position, used for the wobble direction.
func take_hit(amount: int, from: Vector3, force: float = 1.0) -> void:
	hp = max(hp - amount, 0)
	var away := global_position - from
	away.y = 0.0
	away = away.normalized()
	var local := global_transform.basis.inverse() * away
	_tilt_vel += Vector2(local.z, -local.x) * 4.0 * force
	_flash = 1.0
	_label.text = "-%d" % amount
	_label.modulate.a = 1.0
	hit_taken.emit(self, amount, max_hp - hp)
	if hp == 0:
		hp = max_hp   # training dummies reset instead of dying


func _process(delta: float) -> void:
	# damped spring back to upright
	_tilt_vel += -_tilt * 60.0 * delta
	_tilt_vel *= exp(-5.0 * delta)
	_tilt += _tilt_vel * delta
	_tilt = _tilt.limit_length(0.6)
	_pivot.rotation = Vector3(_tilt.x, 0.0, _tilt.y)
	_flash = max(_flash - delta * 4.0, 0.0)
	_mat.emission_enabled = _flash > 0.0
	_mat.emission = Color(1.0, 0.55, 0.25) * _flash * 0.8
	if _label.modulate.a > 0.0:
		_label.modulate.a = max(_label.modulate.a - delta * 1.2, 0.0)
		_label.position.y = 2.05 + (1.0 - _label.modulate.a) * 0.4
