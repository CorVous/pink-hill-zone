# Lantern and pavilion tools

Scripts that made the Lace Lantern, its stair, deck and bulb, and the Net Pavilion. The finished models are in `Assets/PinkHillZone/City/Source~/LaceLanternAndPavilion.blend`, so these are only needed to rebuild from the rules.

Run from a folder holding `weave/` and a `trail/` folder with `lantern_mound.py`, `graded.npy`, `height.bin` and the finished ground tiles in `ground/` (from `trail and island tools`). Needs numpy, scipy and pillow.

1. `woods.py` turns the island's bark textures into `Cord0` to `Cord7` and `LanternWeave`. `Cord7` is the rope from the earlier version.
2. `lantern.py` and `pavilion.py` build the meshes at three levels of detail. `lantern.py` also paints `LanternCloth.png`, with the lace's shadows in it.
3. `stair.py` builds the spiral stair, lookout deck, bulb, `LanternBulb.png` and the smooth colliders. `BS` and `BB` near the top set how wide the bulb is at the neck and belly. `LanternCloth.shader` has a `bulbRadius` table that must match, taken from `R` in `stair.json`. `stair with the old round bulb.py` is the first version.
4. `tobin.py` writes plain binary files for Unity: vertex count, index count, then 14 floats per vertex (position, normal, uv, surface number and lantern light, stain colour and lamp glow), then the triangles. A throwaway Unity script loaded them into `Models/LanternAndPavilion.asset`.
5. `toblend.py` makes the Blender file. `swapstair.py` only swaps the stair, deck and bulb in the existing one (Blender 5.2).
6. `clouds.py` draws `Sky/CloudNoise.png`.

`earlier yarn version` has the scripts from when both buildings were made of yarn. `tex.py`, `scans.py` and `scan_jobs.py` belong to it, and also made the rope.
