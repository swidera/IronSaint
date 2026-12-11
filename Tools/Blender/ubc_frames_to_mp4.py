# Joins an image sequence into an H.264 MP4 with Blender's sequencer.
# Usage: blender -b --factory-startup --python ubc_frames_to_mp4.py -- <frames dir> <out.mp4> [fps]
import bpy, os, sys
a = sys.argv[sys.argv.index("--") + 1:]
src, out = a[0], a[1]
fps = int(a[2]) if len(a) > 2 else 30
files = sorted(f for f in os.listdir(src) if f.lower().endswith((".jpg", ".jpeg", ".png")))
sc = bpy.context.scene
sc.sequence_editor_create()
st = sc.sequence_editor.strips.new_image("frames", os.path.join(src, files[0]), 1, 1)
for f in files[1:]:
    st.elements.append(f)
sc.frame_start, sc.frame_end = 1, len(files)
sc.render.fps = fps
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 100
sc.render.image_settings.media_type = "VIDEO"
sc.render.image_settings.file_format = "FFMPEG"
sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
sc.render.ffmpeg.constant_rate_factor = os.environ.get("CRF", "HIGH")
sc.render.filepath = out
bpy.ops.render.render(animation=True)
