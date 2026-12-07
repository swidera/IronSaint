import bpy, addon_utils, importlib, os
MOD = 'bl_ext.blender_org.mpfb'
addon_utils.enable(MOD, default_set=True, persistent=False)
LS = importlib.import_module(MOD + '.services.locationservice').LocationService
print('USERDATA', LS.get_user_data())
d = os.path.join(os.path.dirname(importlib.import_module(MOD).__file__), 'data', 'targets')
out = []
for r, _, fs in os.walk(d):
    for f in fs:
        if f.endswith('.target.gz'):
            out.append(os.path.relpath(os.path.join(r, f), d).replace(os.sep, '/')[:-10])
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '_Downloads', 'targets.txt')
open(p, 'w').write('\n'.join(sorted(out)))
print('NTARGETS', len(out))
