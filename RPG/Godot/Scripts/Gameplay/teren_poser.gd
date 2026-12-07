class_name TerenPoser
extends RefCounted
## Stand-in animation until the Mixamo clips are imported: aims Teren's limbs each frame
## (walk/run cycle, jump tuck, dodge crouch, punches, guard) by bone direction, so it works
## whatever the bones' local axes are. Directions are in model space: +Z forward, +X his left, +Y up.

var enabled := true
var skel: Skeleton3D
var owner_body: TerenPlayer
var _b := {}            # humanoid bone name -> index
var _dirs := {}         # smoothed current directions per chain
var _phase := 0.0
var _impact := 0.0
var _crouch := 0.0

const CHAINS := [
	# bone, child, smoothing rate
	["Spine", "Neck", 10.0],
	["LeftUpperArm", "LeftLowerArm", 18.0],
	["LeftLowerArm", "LeftHand", 18.0],
	["RightUpperArm", "RightLowerArm", 18.0],
	["RightLowerArm", "RightHand", 18.0],
	["LeftUpperLeg", "LeftLowerLeg", 16.0],
	["LeftLowerLeg", "LeftFoot", 16.0],
	["RightUpperLeg", "RightLowerLeg", 16.0],
	["RightLowerLeg", "RightFoot", 16.0],
]


func _init(skeleton: Skeleton3D, body: TerenPlayer) -> void:
	skel = skeleton
	owner_body = body
	if skel == null:
		push_warning("TerenPoser: no Skeleton3D found, procedural animation off")
		enabled = false
		return
	for c in CHAINS:
		for n in [c[0], c[1]]:
			if not _b.has(n):
				var i := skel.find_bone(n)
				if i < 0:
					i = skel.find_bone("mixamorig_" + _mixamo_name(n))
				_b[n] = i


func impact() -> void:
	_impact = 1.0


func update(delta: float, info: Dictionary) -> void:
	if not enabled or skel == null:
		return
	var st: String = info["state"]
	var move: float = info["move"]
	_phase += delta * (5.2 + 3.0 * clampf(move, 0.0, 1.6)) * clampf(move * 2.0, 0.0, 1.0)
	_impact = max(_impact - delta * 6.0, 0.0)

	var s := sin(_phase)
	var amp: float = clampf(move, 0.0, 1.5)
	var t := {}
	# --- base stance: arms relaxed at the sides, legs straight
	t["Spine"] = Vector3(0, 1, 0.06 + 0.16 * min(amp, 1.2))
	t["LeftUpperArm"] = Vector3(0.22, -1, 0.04 - 0.55 * s * amp)
	t["LeftLowerArm"] = Vector3(0.1, -1, 0.25 + 0.35 * amp)
	t["RightUpperArm"] = Vector3(-0.22, -1, 0.04 + 0.55 * s * amp)
	t["RightLowerArm"] = Vector3(-0.1, -1, 0.25 + 0.35 * amp)
	var lift_l: float = max(0.0, -cos(_phase)) * amp
	var lift_r: float = max(0.0, cos(_phase)) * amp
	t["LeftUpperLeg"] = Vector3(0.02, -1, 0.5 * s * amp + 0.25 * lift_l)
	t["LeftLowerLeg"] = Vector3(0.0, -1, -0.9 * lift_l + 0.1 * amp)
	t["RightUpperLeg"] = Vector3(-0.02, -1, -0.5 * s * amp + 0.25 * lift_r)
	t["RightLowerLeg"] = Vector3(0.0, -1, -0.9 * lift_r + 0.1 * amp)
	var crouch := 0.0

	if info["air"]:
		var up: float = clampf(info["vy"] / 4.0, -1.0, 1.0)
		t["LeftUpperLeg"] = Vector3(0.05, -1, 0.55 + 0.2 * up)
		t["LeftLowerLeg"] = Vector3(0, -1, -0.7)
		t["RightUpperLeg"] = Vector3(-0.05, -1, 0.1)
		t["RightLowerLeg"] = Vector3(0, -1, -0.5)
		t["LeftUpperArm"] = Vector3(0.6, -0.6, 0.2)
		t["RightUpperArm"] = Vector3(-0.6, -0.6, 0.2)

	match st:
		"block":
			t["Spine"] = Vector3(0, 1, 0.18)
			t["LeftUpperArm"] = Vector3(0.45, -0.55, 0.7)
			t["LeftLowerArm"] = Vector3(-0.35, 1.0, 0.25)
			t["RightUpperArm"] = Vector3(-0.45, -0.55, 0.7)
			t["RightLowerArm"] = Vector3(0.35, 1.0, 0.25)
			crouch = 0.06
		"dodge":
			var k: float = sin(clampf(info["dodge_t"], 0.0, 1.0) * PI)
			t["Spine"] = Vector3(0, 1, 0.2 + 0.9 * k)
			t["LeftUpperLeg"] = Vector3(0.1, -1, 0.3 + 0.7 * k)
			t["LeftLowerLeg"] = Vector3(0, -1, -0.8 * k)
			t["RightUpperLeg"] = Vector3(-0.1, -1, -0.2 + 0.4 * k)
			t["RightLowerLeg"] = Vector3(0, -1, -0.9 * k)
			t["LeftUpperArm"] = Vector3(0.4, -0.7, 0.5)
			t["RightUpperArm"] = Vector3(-0.4, -0.7, 0.5)
			crouch = 0.3 * k
		"attack":
			_attack_pose(t, info)
			crouch = 0.08

	if _impact > 0.0:
		t["Spine"] = t["Spine"] + Vector3(0, 0, 0.25 * _impact)

	_crouch = lerp(_crouch, crouch, 1.0 - exp(-14.0 * delta))
	owner_body.model.position.y = -_crouch

	skel.reset_bone_poses()
	var mb := owner_body.model.global_transform.basis.orthonormalized()
	var to_skel := skel.global_transform.basis.orthonormalized().inverse() * mb
	for c in CHAINS:
		var bname: String = c[0]
		if not t.has(bname):
			continue
		var want: Vector3 = (to_skel * t[bname]).normalized()
		var cur: Vector3 = _dirs.get(bname, want)
		cur = cur.slerp(want, 1.0 - exp(-float(c[2]) * delta)) if cur.angle_to(want) > 0.001 else want
		_dirs[bname] = cur
		_aim(_b.get(bname, -1), _b.get(c[1], -1), cur)


func _attack_pose(t: Dictionary, info: Dictionary) -> void:
	var combo: int = info["combo"]
	var at: float = info["atk_t"]
	var wind: float = info["wind"]
	var active: float = info["active"]
	var rec: float = info["rec"]
	# 0 -> 1 during windup, 1 -> 2 during the strike, 2 -> 3 during recovery
	var p := 0.0
	if at < wind:
		p = at / wind
	elif at < wind + active:
		p = 1.0 + (at - wind) / active
	else:
		p = 2.0 + clampf((at - wind - active) / rec, 0.0, 1.0)
	var back := clampf(p, 0.0, 1.0) * (1.0 - clampf(p - 1.0, 0.0, 1.0))
	var out := clampf(p - 1.0, 0.0, 1.0) * (1.0 - clampf(p - 2.0, 0.0, 1.0))
	if combo == -2:
		# heavy: two-handed hammer blow, overhead to down-forward
		var up := Vector3(0, 0.9, 0.2).lerp(Vector3(0, -0.2, 1.0), out)
		t["Spine"] = Vector3(0, 1, -0.15 * back + 0.55 * out)
		t["LeftUpperArm"] = Vector3(0.2, -1, 0.1).lerp(up + Vector3(0.12, 0, 0), max(back, out))
		t["RightUpperArm"] = Vector3(-0.2, -1, 0.1).lerp(up + Vector3(-0.12, 0, 0), max(back, out))
		t["LeftLowerArm"] = Vector3(-0.3, 0.6, 0.4).lerp(Vector3(-0.25, -0.3, 1.0), out)
		t["RightLowerArm"] = Vector3(0.3, 0.6, 0.4).lerp(Vector3(0.25, -0.3, 1.0), out)
		t["LeftUpperLeg"] = Vector3(0.05, -1, 0.35 * out)
		t["RightUpperLeg"] = Vector3(-0.05, -1, -0.3 * out)
		return
	# light combo: right jab, left hook, right straight (step 3 is the big one)
	var right := combo != 1
	var side := -1.0 if right else 1.0
	var reach := 1.0 if combo == 2 else 0.85
	var pre_u := Vector3(0.3 * side, -0.6, -0.5)
	var hit_u := Vector3(0.1 * side, 0.05, 1.0) if combo != 1 else Vector3(0.75 * side, 0.1, 0.65)
	var pre_l := Vector3(-0.2 * side, 0.8, 0.5)
	var hit_l := Vector3(-0.05 * side, 0.05, 1.0) if combo != 1 else Vector3(-0.8 * side, 0.1, 0.55)
	var guard_u := Vector3(0.45 * -side, -0.55, 0.7)
	var guard_l := Vector3(-0.35 * -side, 1.0, 0.25)
	var u := Vector3(0.22 * side, -1, 0.1).lerp(pre_u, back).lerp(hit_u, out * reach)
	var l := Vector3(0.1 * side, -1, 0.3).lerp(pre_l, back).lerp(hit_l, out * reach)
	var arm := "Right" if right else "Left"
	var other := "Left" if right else "Right"
	t[arm + "UpperArm"] = u
	t[arm + "LowerArm"] = l
	t[other + "UpperArm"] = guard_u
	t[other + "LowerArm"] = guard_l
	t["Spine"] = Vector3(0.12 * side * (out - back), 1, 0.12 + 0.25 * out)
	t["LeftUpperLeg"] = Vector3(0.05, -1, 0.25 if right else -0.1)
	t["RightUpperLeg"] = Vector3(-0.05, -1, -0.1 if right else 0.25)
	t["LeftLowerLeg"] = Vector3(0, -1, -0.15)
	t["RightLowerLeg"] = Vector3(0, -1, -0.15)


func _aim(bone: int, child: int, dir: Vector3) -> void:
	if bone < 0 or child < 0:
		return
	var g := skel.get_bone_global_pose(bone)
	var c := skel.get_bone_global_pose(child).origin
	var cur := c - g.origin
	if cur.length() < 0.0001:
		return
	cur = cur.normalized()
	if cur.angle_to(dir) < 0.0005:
		return
	var q := Quaternion(cur, dir)
	skel.set_bone_global_pose(bone, Transform3D(Basis(q) * g.basis, g.origin))


static func _mixamo_name(humanoid: String) -> String:
	var m := {
		"Spine": "Spine", "Neck": "Neck",
		"LeftUpperArm": "LeftArm", "LeftLowerArm": "LeftForeArm", "LeftHand": "LeftHand",
		"RightUpperArm": "RightArm", "RightLowerArm": "RightForeArm", "RightHand": "RightHand",
		"LeftUpperLeg": "LeftUpLeg", "LeftLowerLeg": "LeftLeg", "LeftFoot": "LeftFoot",
		"RightUpperLeg": "RightUpLeg", "RightLowerLeg": "RightLeg", "RightFoot": "RightFoot",
	}
	return m.get(humanoid, humanoid)
