# Lace Lantern and Net Pavilion: sources and licences

- The models, shaders, `LanternCloth.png` and `LanternBulb.png` were made for Pink Hill Zone.
- The buildings are made from the island's own trees. Their surfaces come from the bark textures in `Forest/Game/Textures/Bark`, made grey so each vertex colour can stain them. All the scans behind them are CC0:

| Texture | Used for | Made from | Scan |
|---|---|---|---|
| `Cord0` | Branches, lace | `Bark_Coral` | Bark002 (ambientCG) |
| `Cord1` | Ringed bark: Knot Tree masts, stools, lamps | `Bark_Palm` | palm_bark (Poly Haven) |
| `Cord2` | Lantern ribs and roots, deck arms: twisted Bristlecone wood | `Bark_IvoryWood`, twist drawn | japanese_camphor_bark (Poly Haven) |
| `Cord3` | Root bark | `Bark_IvoryWood` | japanese_camphor_bark (Poly Haven) |
| `Cord4` | Canopy net, pods | `Bark_FirFibre` | metasequoia_bark (Poly Haven) |
| `Cord5` | Planks: floor, treads, deck. Also the wooden inner column and its arms | `Wood_FirInside` | rough_wood (Poly Haven) |
| `Cord6` | Log ends | `Wood_FirInside`, rings drawn | rough_wood (Poly Haven) |
| `Cord7` | Ropes | Rope | [Rope001](https://ambientcg.com/a/Rope001) |
| `LanternWeave` | Bark cloth behind the lace, close up | `Bark_FirFibre`, `Bark_IvoryWood`, `Yarn_Jute` | as above, and hessian_380 (Poly Haven) |

- `CordSurfaces.asset` and `CordNormals.asset` are the eight `Cord` textures packed together. Rebuild them if a `Cord` texture changes.
- The leaves use `Grove_Leaves` from the forest (see `Forest/Game/CREDITS.md`).
- `WovenCord.shader` and `PinkHillLight.cginc` include VRC Light Volumes by RED_SIM (MIT). `PinkHillLight.cginc` is the simple lighting the woven buildings and the forest share. It was made for Pink Hill Zone.
- `LanternSun.cginc` tells the island's materials where the lantern's light comes from.
- `Sky/SeaGlassSky.shader` and `Sky/CloudNoise.png` were also made for Pink Hill Zone.
- `ClearedTreesFar.asset` is the far view of one hill grove cell without the trees cleared for the lantern.
- The inner column (solid wood below, split round the bulb) is in `City/Source~/LanternColumn.blend`. It replaces `stair_main` in the older file below. Its script is in `Scene Backups/fir, roof and column tools`.
- The Blender file is `City/Source~/LaceLanternAndPavilion.blend`. The scripts are in `Scene Backups/lantern and pavilion tools`.
