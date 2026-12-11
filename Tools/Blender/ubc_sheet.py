# Joins same-height PNGs side by side. Usage: blender -b --python ubc_sheet.py -- out.png a.png b.png ...
import bpy, sys
import numpy as np
args = sys.argv[sys.argv.index("--") + 1:]
out, files = args[0], args[1:]
ims = [bpy.data.images.load(f) for f in files]
h = ims[0].size[1]
ws = [im.size[0] for im in ims]
buf = np.zeros((h, sum(ws), 4), np.float32)
x = 0
for im, w in zip(ims, ws):
    buf[:, x:x + w] = np.array(im.pixels[:], np.float32).reshape(h, w, 4); x += w
o = bpy.data.images.new("sheet", sum(ws), h)
o.pixels[:] = buf.ravel(); o.filepath_raw = out; o.file_format = "PNG"; o.save()
