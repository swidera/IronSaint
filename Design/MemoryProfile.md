# 16 GB memory profile

Alex's PC has 16 GB RAM now; more is arriving. Every limit below is a setting, so raising it later needs no rework.

| Area | Now (16 GB) | Where it lives | Raise to |
|---|---|---|---|
| Lighting | Lumen, Nanite, virtual shadow maps, distance fields off; static lighting | `Config/DefaultEngine.ini` [RendererSettings] | Lumen on the High preset |
| Texture pool | 1000 MB (800 on Low) | `r.Streaming.PoolSize` | 2000+ |
| View distance | 0.6 scale; painted backdrops beyond | `r.ViewDistanceScale` | 1.0 |
| Shadows | 0.6 distance, 1024 max res, 2 cascades | `r.Shadow.*` | 1.0, 2048, 4 |
| Levels | Arena, forge yard, practice yard each one small level | Maps | World Partition areas |
| Enemies on screen | About 6 | Encounter data (DT) | Measured |
| Crowd | Painted crowd with sound | Arena level | Mass crowd |
| Working on the PC | One level open; Blender and the editor not run together; playtests use the packaged build | Agent practice | Both together |

Automated checks record peak memory for every build; a build over budget (12 GB process peak for the packaged game) fails its check.
