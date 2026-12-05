# MakeHuman / MPFB sources and licences

## Downloads (2026-12-05, approved by Alex directly; downloaded by the coordinator)
The five CC0 packs below are in this folder (git-ignored) and were **installed on 2026-12-05** by unzipping them into MPFB's user asset folder `%APPDATA%\Blender Foundation\Blender\5.3\mpfb\data` (paths were checked for `..`/absolute entries first). Actual zip sizes: makehuman_system_assets_cc0.zip 267.7 MB, skins01_cc0.zip 99.4 MB, hair01_cc0.zip 217.2 MB, eyebrows01_cc0.zip 10.9 MB, eyelashes01_cc0.zip 3.3 MB. Unpacked they take about 668 MB.

Used by v4 (`build_characters_v4.py`): skins `young_caucasian_male`, `middleage_caucasian_male`, `onlytheghosts_old_eurasian_female`; eyes `high-poly` + `brown/bluegreen/brownlight` eye textures; eyebrows `mindfront_eyebrows_02/03/05/08`; eyelashes `mindfront_eyelashes_01/03`; hair `short02` (Teren's UE hair cards), `short01`, `short03`, `elvs_reverse_french_braid_bun`; clothes `shoes03` (boots, re-materialled as leather). Teren's exported textures (`Art/Export/Characters/Teren/Textures`) are derived from these CC0 files.

**Uninstall** (all of it, safe to do any time; v4 builds then stop working until reinstalled):
1. Delete `Art\ThirdParty\MakeHuman\*.zip`.
2. Delete these folders under `%APPDATA%\Blender Foundation\Blender\5.3\mpfb\data\`: `clothes`, `eyebrows`, `eyelashes`, `eyes`, `hair`, `packs`, `proxymeshes`, `skins`, `teeth`, `tongue`. These are the top-level folders the five zips unpack to; `tar -tf <zip>` lists each zip's contents if in doubt.

## Planned for v4 (now downloaded, see above)
Each pack has two mirror URLs. Target folder: `Art\ThirdParty\MakeHuman\<original zip name>`, unzipped into MPFB's user asset folder `%APPDATA%\Blender Foundation\Blender\5.3\mpfb\data`.

| File | URL (mirror 1 / mirror 2) | Size | Licence | Why |
|---|---|---|---|---|
| makehuman_system_assets_cc0.zip | https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip / files2.makehumancommunity.org/... | 267 MB | CC0 | eyes, teeth, base skins, proxies |
| skins01_cc0.zip | https://files.makehumancommunity.org/asset_packs/skins01/skins01_cc0.zip / files2... | 99 MB | CC0 | skin textures (incl. middle-aged / old Eurasian female for Wenna) |
| hair01_cc0.zip | https://files.makehumancommunity.org/asset_packs/hair01/hair01_cc0.zip / files2... | 217 MB | CC0 | hair meshes (short messy, braids/buns) |
| eyebrows01_cc0.zip | https://files.makehumancommunity.org/asset_packs/eyebrows01/eyebrows01_cc0.zip / files2... | 10 MB | CC0 | eyebrows |
| eyelashes01_cc0.zip | https://files.makehumancommunity.org/asset_packs/eyelashes01/eyelashes01_cc0.zip / files2... | 3 MB | CC0 | eyelashes |

The five packs total about 596 MB of zips, roughly 1.2 GB once unzipped. To uninstall, delete `Art\ThirdParty\MakeHuman\*.zip` and the unpacked folders under `%APPDATA%\Blender Foundation\Blender\5.3\mpfb\data\` (skins, hair, eyebrows, eyelashes, eyes, proxymeshes).

## Licences (as checked on 2026-12-05)
| Item | Licence | Evidence |
|---|---|---|
| MPFB add-on code | GPL-3.0-or-later | `blender_manifest.toml` (`license = ["SPDX:GPL-3.0-or-later"]`). This is a tool licence only; it does not apply to the characters made with it. |
| Base mesh `data/3dobjs/base.obj` | CC0 | The file header says it "was explicitly released as CC0 in september 2020" |
| Rig weights `data/rigs/standard/weights.game_engine.json` | CC0 | `"license": "CC0"` in the file |
| Targets (`data/targets/**`) | CC0 | They are part of the same MakeHuman asset set (MakeHuman assets have been CC0 since 2020) |

**Characters generated with MPFB**: the meshes, the shape changes from targets, and the rig/weights all come from CC0 assets. Our characters (Teren, the legionary, Halden, Wenna) are therefore ours to ship commercially with no attribution required, and the GPL of the add-on code does not carry over to them. The evidence for this comes from the installed files; I have not yet checked it against the MakeHuman website's licence page. Please confirm it once there before release.
