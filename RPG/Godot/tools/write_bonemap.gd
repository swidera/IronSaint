extends SceneTree
## Writes the humanoid retarget bone map (Mixamo names -> SkeletonProfileHumanoid) into Teren.glb.import.
const IMPORT := "res://Characters/Teren/Teren.glb.import"
func _init():
	var m := {"Hips": "Hips", "Spine": "Spine", "Chest": "Spine1", "UpperChest": "Spine2", "Neck": "Neck", "Head": "Head"}
	for s in ["Left", "Right"]:
		m[s + "Shoulder"] = s + "Shoulder"; m[s + "UpperArm"] = s + "Arm"; m[s + "LowerArm"] = s + "ForeArm"; m[s + "Hand"] = s + "Hand"
		m[s + "UpperLeg"] = s + "UpLeg"; m[s + "LowerLeg"] = s + "Leg"; m[s + "Foot"] = s + "Foot"; m[s + "Toes"] = s + "ToeBase"
		m[s + "ThumbMetacarpal"] = s + "HandThumb1"; m[s + "ThumbProximal"] = s + "HandThumb2"; m[s + "ThumbDistal"] = s + "HandThumb3"
		for f in [["Index", "Index"], ["Middle", "Middle"], ["Ring", "Ring"], ["Little", "Pinky"]]:
			m[s + f[0] + "Proximal"] = s + "Hand" + f[1] + "1"
			m[s + f[0] + "Intermediate"] = s + "Hand" + f[1] + "2"
			m[s + f[0] + "Distal"] = s + "Hand" + f[1] + "3"
	var bm := BoneMap.new()
	bm.profile = SkeletonProfileHumanoid.new()
	for k in m:
		bm.set_skeleton_bone_name(StringName(k), StringName("mixamorig_" + m[k]))
	var cf := ConfigFile.new()
	cf.load(IMPORT)
	cf.set_value("params", "_subresources", {"nodes": {"PATH:Teren_Rig/Skeleton3D": {
		"retarget/bone_map": bm,
		"retarget/bone_renamer/unique_node/make_unique": true,
		"retarget/bone_renamer/unique_node/skeleton_name": "GeneralSkeleton"}}})
	cf.save(IMPORT)
	print("BONEMAP written ", m.size(), " bones")
	quit()
