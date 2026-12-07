extends Node3D
## Test scene helper: run with  -- --shot=res://Screenshots/name.png  to save one frame and quit.

func _ready() -> void:
	var shot := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			shot = a.substr(7)
	if shot == "":
		return
	for i in 30:   # let shadows, GI probes and the sky settle
		await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(shot) if shot.begins_with("res://") else shot)
	print("SHOT ", shot)
	get_tree().quit()
