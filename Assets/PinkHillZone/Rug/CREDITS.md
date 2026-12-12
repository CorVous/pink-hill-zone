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
- `Models/PinkIslandGround.asset` is `PinkHillsLarge.fbx` cut to the island's outline, with the trails pressed in.
  The tools that made it are in `Scene Backups/trail and island tools`.
