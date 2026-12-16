# Rug ground: sources and licences

- `RugGround.shader`, `Rug_Pile.png` and `Rug_Swirls.png` were made for Pink Hill Zone.
  These textures are procedural: no photos or third-party assets. The baked sun's direction is part of them,
  so bake them again if the sun moves.
- `Rug_GroundColour.png` is `Textures/PinkHills_Tint.png` with the colour maths of `HillsSoft.shader` baked in,
  carried on past the painted 400 m. Bake it again if the hills' painted tint changes.
- The hills, `Models/PinkHillsLarge.fbx`, were made for Pink Hill Zone. Their Blender file is in `Models/Source~`.
- The shader includes VRC Light Volumes by RED_SIM (MIT).
- The baker is `Scene Backups/rug texture baker/RugBake.shader`, with its input textures beside it.
- `Rug_Backing.png`, the weave on worn trails, is made from hessian_230 (Poly Haven, CC0).
- `Rug_BackingThreads.png` was made for Pink Hill Zone from `Rug_Backing.png`: the dye of each of its threads over 4 x 4 of
  its tiles, hand-dyed and space-dyed in the flora's colours. Used on worn trails, the drape and the rim's hem (`RugDye.cginc`).
- The worn backing's uneven yarn uses `Forest/Game/Textures/Bark/Yarn_Jute_Albedo.png` (hessian_380, Poly Haven, CC0).
- `Models/PinkIslandGround.asset` is `PinkHillsLarge.fbx` cut to the island's outline, with the trails pressed in.
  The tools that made it are in `Scene Backups/trail and island tools`.
- `RugHarvest.asset`, the stumps and cut plants on the lip and the folds, with the harvesters' rope ladders, frames,
  stages and bundles, was made for Pink Hill Zone: its own forest trunks and muhly tuft cut short, drawn with their own
  materials (textures: `Forest/Game/CREDITS.md`), and the project's woven materials for cut wood, coppice, ropes and
  timber. Their Blender file is `City/Source~/RimHarvest.blend`.
- `RimCoverTrim.asset` is the project's own ground cover (`Forest/Game/Generated`) with the clover that stuck out past
  the lip taken off. The originals are unchanged; make the trim again if the ground cover is regenerated.
