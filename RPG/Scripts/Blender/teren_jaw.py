"""Jaw sculpt pass for Teren (v30). Applied after the MakeHuman targets.

Moves the back of the jaw (the angle below the ear) forward a little and
softens the corner, with a smooth falloff so the neck and cheek blend in.
Settings live in teren_face.json under "jaw_sculpt"; set "amount" to 0 to turn it off.
Coordinates: Blender world, metres, face toward -Y, MakeHuman default height scale.
"""
import math

DEFAULTS = {
    "amount": 1.0,          # overall strength
    "forward": 0.007,       # metres the jaw angle moves toward the face (-Y)
    "inward": 0.002,        # metres it moves toward the centre line (softens the corner)
    "up": 0.0015,           # small lift so the angle sits under the ear
    "center": [0.060, -0.045, 1.565],  # |x|, y, z of the jaw angle
    "radius": [0.022, 0.030, 0.026],   # falloff size along x, y, z
}

def jaw_sculpt(obj, cfg=None):
    c = dict(DEFAULTS); c.update(cfg or {})
    a = c["amount"]
    if not a:
        return 0
    cx, cy, cz = c["center"]; rx, ry, rz = c["radius"]
    n = 0
    for v in obj.data.vertices:
        x, y, z = v.co
        ax = abs(x)
        if ax < 0.025:
            continue
        d2 = ((ax - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
        if d2 > 9:
            continue
        w = a * math.exp(-d2)
        sgn = 1.0 if x > 0 else -1.0
        v.co.y -= c["forward"] * w
        v.co.x -= sgn * c["inward"] * w
        v.co.z += c["up"] * w
        n += 1
    obj.data.update()
    return n
