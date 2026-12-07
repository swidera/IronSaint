class_name TerenPlayer
extends CharacterBody3D
## Third-person controller for Teren: camera-relative movement, sprint, jump, dodge,
## a 3-hit light combo, a heavy attack and hold-to-block. Hits land on anything in the
## "hittable" group that has take_hit(). While the Mixamo clips are not in yet, a small
## procedural animator (TerenPoser) poses the skeleton; once an AnimationPlayer with the
## clip names below exists on the model, it is used instead.

signal combo_changed(step: int)
signal state_changed(state: String)

const WALK_SPEED := 2.4
const RUN_SPEED := 5.2
const SPRINT_SPEED := 7.6
const ACCEL := 14.0
const AIR_ACCEL := 3.0
const TURN_SPEED := 12.0
const JUMP_VELOCITY := 4.6
const DODGE_SPEED := 9.5
const DODGE_TIME := 0.38
const DODGE_COOLDOWN := 0.25
const BLOCK_SPEED := 1.6

## Light combo: [windup, active, recovery, damage, reach, lunge], seconds/metres.
const COMBO := [
	[0.10, 0.12, 0.22, 18, 1.5, 1.2],
	[0.10, 0.12, 0.24, 22, 1.5, 1.4],
	[0.16, 0.14, 0.38, 34, 1.7, 2.2],
]
const HEAVY := [0.32, 0.16, 0.5, 55, 1.8, 2.6]
const COMBO_WINDOW := 0.35   # after a hit's recovery starts, next click continues the chain

@export var model_scene: PackedScene = preload("res://Characters/Teren/Teren.glb")
@export var mouse_sensitivity := 0.0025
@export var camera_distance := 3.6
@export var camera_height := 1.55

var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity", 9.8)
var state := "move"          # move | attack | dodge | block
var combo_step := -1
var _atk: Array = []
var _atk_t := 0.0
var _atk_hit_done := false
var _queued_attack := false
var _queued_heavy := false
var _dodge_t := 0.0
var _dodge_cd := 0.0
var _dodge_dir := Vector3.ZERO
var _yaw := 0.0
var _pitch := -0.18
var _move_amount := 0.0      # 0..1 of run speed, drives the walk cycle

var model: Node3D
var poser: TerenPoser
var anim: AnimationPlayer
var cam_yaw: Node3D
var cam_pitch: Node3D
var spring: SpringArm3D
var camera: Camera3D


func _ready() -> void:
	InputSetup.ensure()
	_build()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _build() -> void:
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.8
	col.shape = cap
	col.position.y = 0.9
	add_child(col)

	model = model_scene.instantiate()
	add_child(model)
	anim = model.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if anim and not anim.has_animation("idle"):
		anim = null   # glb has no game clips yet
	var skel := model.find_child("*Skeleton*", true, false) as Skeleton3D
	if skel == null:
		for n in model.find_children("*", "Skeleton3D", true, false):
			skel = n
			break
	poser = TerenPoser.new(skel, self)

	cam_yaw = Node3D.new()
	cam_yaw.top_level = true
	add_child(cam_yaw)
	cam_pitch = Node3D.new()
	cam_yaw.add_child(cam_pitch)
	spring = SpringArm3D.new()
	spring.spring_length = camera_distance
	spring.margin = 0.2
	var probe := SphereShape3D.new()
	probe.radius = 0.25
	spring.shape = probe
	spring.add_excluded_object(get_rid())
	cam_pitch.add_child(spring)
	camera = Camera3D.new()
	camera.fov = 58.0
	camera.position = Vector3(0.45, 0.0, 0.0)   # over-the-shoulder offset
	spring.add_child(camera)
	camera.current = true
	# start facing into the scene (-Z) with the camera behind him
	model.rotation.y = PI
	_yaw = 0.0


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_yaw -= event.relative.x * mouse_sensitivity
		_pitch = clamp(_pitch - event.relative.y * mouse_sensitivity, -1.1, 0.55)
	elif event.is_action_pressed("toggle_mouse"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED else Input.MOUSE_MODE_CAPTURED
	elif event is InputEventMouseButton and event.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		get_viewport().set_input_as_handled()


func _physics_process(delta: float) -> void:
	# right stick also turns the camera
	var rs := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if rs.length() > 0.15:
		_yaw -= rs.x * 2.6 * delta
		_pitch = clamp(_pitch - rs.y * 1.8 * delta, -1.1, 0.55)

	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var cam_basis := Basis(Vector3.UP, _yaw)
	var wish := cam_basis * Vector3(input.x, 0.0, input.y)
	wish.y = 0.0
	if wish.length() > 1.0:
		wish = wish.normalized()

	_dodge_cd = max(_dodge_cd - delta, 0.0)
	if not is_on_floor():
		velocity.y -= gravity * delta

	match state:
		"move", "block":
			_state_move(delta, wish)
		"attack":
			_state_attack(delta, wish)
		"dodge":
			_state_dodge(delta)

	move_and_slide()
	_update_camera(delta)
	poser.update(delta, _pose_info())
	if anim:
		_drive_anim()


func _state_move(delta: float, wish: Vector3) -> void:
	var blocking := Input.is_action_pressed("block") and is_on_floor()
	_set_state("block" if blocking else "move")
	var speed := RUN_SPEED
	if blocking:
		speed = BLOCK_SPEED
	elif Input.is_action_pressed("sprint"):
		speed = SPRINT_SPEED
	# analog stick: a light push walks, a full push runs
	var target := Vector3.ZERO
	if wish.length() > 0.05:
		target = wish.normalized() * (WALK_SPEED if wish.length() < 0.5 and not blocking else speed)
	var a := ACCEL if is_on_floor() else AIR_ACCEL
	var hv := Vector3(velocity.x, 0, velocity.z).lerp(target, 1.0 - exp(-a * delta))
	velocity.x = hv.x
	velocity.z = hv.z
	_move_amount = hv.length() / RUN_SPEED

	if blocking:
		_face(Basis(Vector3.UP, _yaw) * Vector3.FORWARD, delta)   # guard faces where the camera looks
	elif hv.length() > 0.3:
		_face(hv, delta)

	if is_on_floor() and Input.is_action_just_pressed("jump") and not blocking:
		velocity.y = JUMP_VELOCITY
	if Input.is_action_just_pressed("dodge") and _dodge_cd == 0.0 and is_on_floor():
		_start_dodge(wish)
	elif Input.is_action_just_pressed("attack") and is_on_floor():
		_start_attack(0)
	elif Input.is_action_just_pressed("heavy") and is_on_floor():
		_start_attack(-2)


func _start_attack(step: int) -> void:
	_set_state("attack")
	combo_step = step
	_atk = HEAVY if step == -2 else COMBO[step]
	_atk_t = 0.0
	_atk_hit_done = false
	_queued_attack = false
	_queued_heavy = false
	# snap toward the nearest target in front of the camera, so combos connect
	var tgt := _nearest_target(4.0)
	if tgt:
		var d := tgt.global_position - global_position
		d.y = 0.0
		if d.length() > 0.01:
			_face(d, 1.0, true)
	combo_changed.emit(step + 1 if step >= 0 else 0)


func _state_attack(delta: float, wish: Vector3) -> void:
	_atk_t += delta
	var wind: float = _atk[0]
	var active: float = _atk[1]
	var rec: float = _atk[2]
	var fwd := model_forward()
	# lunge during windup+active, then plant the feet
	var lunge: float = _atk[5]
	var v := fwd * lunge * 2.2 if _atk_t < wind + active else Vector3.ZERO
	var hv := Vector3(velocity.x, 0, velocity.z).lerp(v, 1.0 - exp(-18.0 * delta))
	velocity.x = hv.x
	velocity.z = hv.z
	_move_amount = 0.0
	if not _atk_hit_done and _atk_t >= wind:
		_atk_hit_done = true
		_deal_damage(int(_atk[3]), float(_atk[4]))
	if Input.is_action_just_pressed("attack"):
		_queued_attack = true
	if Input.is_action_just_pressed("heavy"):
		_queued_heavy = true
	if Input.is_action_just_pressed("dodge") and _atk_t > wind + active:
		_start_dodge(wish)   # dodge cancels recovery
		return
	var t_end := wind + active + rec
	if _atk_t >= wind + active and combo_step >= 0 and combo_step < COMBO.size() - 1 and _queued_attack:
		_start_attack(combo_step + 1)
		return
	if _atk_t >= wind + active and combo_step >= 0 and _queued_heavy:
		_start_attack(-2)
		return
	if _atk_t >= t_end + (COMBO_WINDOW if _queued_attack else 0.0):
		combo_step = -1
		combo_changed.emit(0)
		_set_state("move")


func _deal_damage(amount: int, reach: float) -> void:
	var origin := global_position + Vector3.UP * 1.1
	var fwd := model_forward()
	for n in get_tree().get_nodes_in_group("hittable"):
		var t := n as Node3D
		if t == null or not t.has_method("take_hit"):
			continue
		var d := t.global_position + Vector3.UP * 1.0 - origin
		var flat := Vector3(d.x, 0, d.z)
		if flat.length() > reach + 0.35:
			continue
		if flat.length() > 0.2 and fwd.dot(flat.normalized()) < 0.35:
			continue   # only things roughly in front
		t.take_hit(amount, global_position, 1.6 if combo_step == -2 or combo_step == 2 else 1.0)
		poser.impact()


func _start_dodge(wish: Vector3) -> void:
	_set_state("dodge")
	_dodge_t = 0.0
	_dodge_dir = wish.normalized() if wish.length() > 0.1 else -model_forward()   # no input: hop back
	if wish.length() > 0.1:
		_face(_dodge_dir, 1.0, true)


func _state_dodge(delta: float) -> void:
	_dodge_t += delta
	var k := 1.0 - smoothstep(0.55, 1.0, _dodge_t / DODGE_TIME)
	velocity.x = _dodge_dir.x * DODGE_SPEED * k
	velocity.z = _dodge_dir.z * DODGE_SPEED * k
	_move_amount = 0.0
	if _dodge_t >= DODGE_TIME:
		_dodge_cd = DODGE_COOLDOWN
		_set_state("move")


func _face(dir: Vector3, delta: float, instant := false) -> void:
	dir.y = 0.0
	if dir.length() < 0.001:
		return
	# the imported model faces +Z
	var target_yaw := atan2(dir.x, dir.z)
	model.rotation.y = target_yaw if instant else lerp_angle(model.rotation.y, target_yaw, 1.0 - exp(-TURN_SPEED * delta))


func model_forward() -> Vector3:
	return Vector3(sin(model.rotation.y), 0.0, cos(model.rotation.y))


func _nearest_target(max_dist: float) -> Node3D:
	var best: Node3D = null
	var best_score := INF
	var look := Basis(Vector3.UP, _yaw) * Vector3.FORWARD
	for n in get_tree().get_nodes_in_group("hittable"):
		var t := n as Node3D
		if t == null:
			continue
		var d := t.global_position - global_position
		d.y = 0.0
		var dist := d.length()
		if dist > max_dist or dist < 0.01:
			continue
		var score := dist * (1.6 - look.dot(d / dist))
		if score < best_score:
			best_score = score
			best = t
	return best


func _update_camera(delta: float) -> void:
	cam_yaw.global_position = cam_yaw.global_position.lerp(global_position + Vector3.UP * camera_height, 1.0 - exp(-14.0 * delta))
	cam_yaw.rotation.y = _yaw
	cam_pitch.rotation.x = _pitch
	var want := camera_distance * (0.85 if state == "block" else 1.0)
	spring.spring_length = lerp(spring.spring_length, want, 1.0 - exp(-6.0 * delta))


func _set_state(s: String) -> void:
	if s != state:
		state = s
		state_changed.emit(s)


func _pose_info() -> Dictionary:
	var info := {
		"state": state,
		"move": _move_amount,
		"air": not is_on_floor(),
		"vy": velocity.y,
		"combo": combo_step,
		"atk_t": _atk_t,
		"dodge_t": _dodge_t / DODGE_TIME,
	}
	if state == "attack":
		info["wind"] = _atk[0]
		info["active"] = _atk[1]
		info["rec"] = _atk[2]
	return info


## When the Mixamo clips are imported into the model's AnimationPlayer with these names,
## they take over from the procedural poses (TerenPoser then stands down).
func _drive_anim() -> void:
	poser.enabled = false
	var clip := "idle"
	match state:
		"attack":
			clip = "heavy_attack" if combo_step == -2 else "attack_%d" % (combo_step + 1)
			if not anim.has_animation(clip):
				clip = "attack"
		"dodge":
			clip = "dodge" if anim.has_animation("dodge") else "jump"
		"block":
			clip = "block" if anim.has_animation("block") else "idle"
		_:
			if not is_on_floor():
				clip = "jump"
			elif _move_amount > 1.2:
				clip = "sprint" if anim.has_animation("sprint") else "run"
			elif _move_amount > 0.55:
				clip = "run"
			elif _move_amount > 0.08:
				clip = "walk"
	if anim.has_animation(clip) and anim.current_animation != clip:
		anim.play(clip, 0.15)
