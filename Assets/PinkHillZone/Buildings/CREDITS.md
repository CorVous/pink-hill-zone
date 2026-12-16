# Island buildings: sources and licences

- The nine buildings, and the furniture, tools and cloth in them, were modelled from scratch for Pink Hill Zone. No third-party models are used.
- Wood, bark, rope, planks and log ends use the lantern's `WovenCord` material and its `Cord0` to `Cord7` textures, made from the island's own barks. See `Lantern/CREDITS.md`.
- Woven, thatched and wool surfaces use `WovenPlant`. `Plant1` to `Plant7` were made from the scans below: turned grey so each vertex colour can stain them, with large light and dark patches evened out. All the scans are CC0:

| Texture | Used for | Scan |
|---|---|---|
| `Plant1` | Wicker walls | [Wicker010A](https://ambientcg.com/a/Wicker010A) (ambientCG) |
| `Plant2` | Split-stem weave | [Wicker004](https://ambientcg.com/a/Wicker004) (ambientCG) |
| `Plant3` | Reed weave | [Wicker013](https://ambientcg.com/a/Wicker013) (ambientCG) |
| `Plant4` | Hessian | [hessian_380](https://polyhaven.com/a/hessian_380) (Poly Haven) |
| `Plant5` | Wool | [knitted_fleece](https://polyhaven.com/a/knitted_fleece) (Poly Haven) |
| `Plant6` | Root and willow bark | [bark_willow](https://polyhaven.com/a/bark_willow) (Poly Haven) |
| `Plant7` | Floor mats | [tatami_mat](https://polyhaven.com/a/tatami_mat) (Poly Haven) |

- The thatch is made only from the island's own plants, cut out of their textures in `Forest/Game/Textures` and laid stems up, tips down. The scans behind those are CC0 and listed in `Forest/Game/CREDITS.md`. These keep their own colours, so their vertex colour is grey (128 is neutral):

| Texture | Plant | Made from | Roofs |
|---|---|---|---|
| `Plant0` | Pink muhly | `MuhlyTassels` | Carpet Loom, rose Spindle Tower, Weighted Loom topknot, brooms |
| `Plant8` | Fir boughs | `Fir_Bough` | Weighted Loom |
| `Plant9` | Bristlecone blades | `Grove_Leaves` | Hoop Loom |
| `Plant10` | Skein parasol leaves | `Grove_Leaves` | blue Spindle Tower |
| `Plant11` | Yarn tree skeins | `Grove_Yarn` | Pier Loom gatehouse and lookout |

- The roofs' Blender file is `City/Source~/ThatchRoofs.blend` (it replaces the roofs in `IslandBuildings.blend`). The scripts are in `Scene Backups/fir, roof and column tools`.
- `PlantSurfaces.asset` and `PlantNormals.asset` are the twelve `Plant` textures packed together. Rebuild them if a `Plant` texture changes.
- The leaves use `Grove_Leaves` from the forest (see `Forest/Game/CREDITS.md`).
- The big cloths of the Rug House, Carpet Loom and Pier Loom are part of the island's ground mesh and use its rug material.
- `Models/ClearedCells.asset` is the far view of the forest cells without the trees cleared for the buildings.
- The Blender file is `City/Source~/IslandBuildings.blend`. The scripts are in `Scene Backups/island building tools`.
