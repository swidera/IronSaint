extends Node3D
## Test scene: frames the camera and the dawn sun on Teren.
## Run with  -- --shot=res://Screenshots/name.png  to save one frame and quit.

@export var cam_target := Vector3(0.0, 1.0, 0.0)
@export var cam_pos := Vector3(1.3, 1.25, 4.2)
@export var sun_from := Vector3(-2.5, 1.6, 4.0)   # low warm sun, front-left of him

func _ready() -> void:
	if "--close" in OS.get_cmdline_user_args():   # head-and-shoulders view
		cam_pos = Vector3(0.45, 1.62, 1.05)
		cam_target = Vector3(0.0, 1.55, 0.0)
	$Camera3D.look_at_from_position(cam_pos, cam_target)
	$Sun.look_at_from_position(sun_from, Vector3.ZERO)
	var shot := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			shot = a.substr(7)
	if shot == "":
		return
	for i in 30:   # let shadows and the sky settle
		await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(shot) if shot.begins_with("res://") else shot)
	print("SHOT ", shot)
	get_tree().quit()
