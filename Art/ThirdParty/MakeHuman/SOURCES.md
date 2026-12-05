# MakeHuman / MPFB sources and licences

## Downloads
**None so far.** StyleSheet_v3 uses only the data that ships inside the MPFB 2.0.18 extension already installed in Blender 5.3 (`%APPDATA%\Blender Foundation\Blender\5.3\extensions\blender_org\mpfb\data`). That data covers the base mesh, the modelling and expression targets, and the game_engine rig plus its weights. Skin, eyes, hair, brows and clothes are built in this project (M_Varrum_Ink materials and gear extracted from the body), so no MakeHuman asset pack was needed.

If the official asset packs are downloaded later (the system assets pack from the MakeHuman Community download site), list each one here with its file name, URL, size, licence and download date. Keep each zip's original name in this folder.

## Licences (as checked on 2026-12-05)
| Item | Licence | Evidence |
|---|---|---|
| MPFB add-on code | GPL-3.0-or-later | `blender_manifest.toml` (`license = ["SPDX:GPL-3.0-or-later"]`). This is a tool licence only; it does not apply to the characters made with it. |
| Base mesh `data/3dobjs/base.obj` | CC0 | The file header says it "was explicitly released as CC0 in september 2020" |
| Rig weights `data/rigs/standard/weights.game_engine.json` | CC0 | `"license": "CC0"` in the file |
| Targets (`data/targets/**`) | CC0 | They are part of the same MakeHuman asset set (MakeHuman assets have been CC0 since 2020) |

**Characters generated with MPFB**: the meshes, the shape changes from targets, and the rig/weights all come from CC0 assets. Our characters (Teren, the legionary, Halden, Wenna) are therefore ours to ship commercially with no attribution required, and the GPL of the add-on code does not carry over to them. The evidence for this comes from the installed files; I have not yet checked it against the MakeHuman website's licence page. Please confirm it once there before release.
