# Island buildings: sources and licences

- The nine buildings, and the furniture, tools and cloth in them, were modelled from scratch for Pink Hill Zone. No third-party models are used.
- Wood, bark, rope, planks and log ends use the lantern's `WovenCord` material and its `Cord0` to `Cord7` textures, made from the island's own barks. See `Lantern/CREDITS.md`.
- Woven, thatched and wool surfaces use `WovenPlant`. Its textures were made from the scans below: turned grey so each vertex colour can stain them, with large light and dark patches evened out. All the scans are CC0:

| Texture | Used for | Scan |
|---|---|---|
| `Plant0` | Grass thatch | [ThatchedRoof001A](https://ambientcg.com/a/ThatchedRoof001A) (ambientCG) |
| `Plant1` | Wicker walls | [Wicker010A](https://ambientcg.com/a/Wicker010A) (ambientCG) |
| `Plant2` | Split-stem weave | [Wicker004](https://ambientcg.com/a/Wicker004) (ambientCG) |
| `Plant3` | Reed weave | [Wicker013](https://ambientcg.com/a/Wicker013) (ambientCG) |
| `Plant4` | Hessian | [hessian_380](https://polyhaven.com/a/hessian_380) (Poly Haven) |
| `Plant5` | Wool | [knitted_fleece](https://polyhaven.com/a/knitted_fleece) (Poly Haven) |
| `Plant6` | Root and willow bark | [bark_willow](https://polyhaven.com/a/bark_willow) (Poly Haven) |
| `Plant7` | Floor mats | [tatami_mat](https://polyhaven.com/a/tatami_mat) (Poly Haven) |

- `PlantSurfaces.asset` and `PlantNormals.asset` are the eight `Plant` textures packed together. Rebuild them if a `Plant` texture changes.
- The leaves use `Grove_Leaves` from the forest (see `Forest/Game/CREDITS.md`).
- The big cloths of the Rug House, Carpet Loom and Pier Loom are part of the island's ground mesh and use its rug material.
- `Models/ClearedCells.asset` is the far view of the forest cells without the trees cleared for the buildings.
- The Blender file is `City/Source~/IslandBuildings.blend`. The scripts are in `Scene Backups/island building tools`.
