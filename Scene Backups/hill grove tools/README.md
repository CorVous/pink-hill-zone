# Hill grove tools

Throwaway scripts that made the eight hill trees and planted them. They use fixed paths to a temporary folder; change those first.

1. `blender/` builds trunks, bakes them and exports LOD0 to LOD2 from the prototypes in `TreePrototypes.blend`.
2. `python/grove.py` and `grovebark.py` make the leaf, yarn and bark textures from the CC0 photos listed in `CREDITS.md`.
3. `unity/import.cs`, `capture.cs`, then `python/atlas_grove.py`, then `unity/strips.cs` make the prefabs and the 8-view strip impostors.
4. `python/plant.py` plans the groves into `data/groves.txt` (species, x, z, turn, size, slope, grove number; -1 is a lone tree).
   It needs `rut.py` and `island.py` from `trail and island tools`.
5. `unity/plant.cs` plants them and builds `Hill Groves/LOD Cells`.
6. `rut.py` with `shade.py` (in `trail and island tools`) presses the trails in and puts the groves' soft shadows into the ground mesh; `unity/hills.cs` loads it.

If trees are moved, run steps 5 and 6 again, or their shadows stay behind.

Eleven trees were cleared for the Lace Lantern and its pavilion on 11 December 2026 (`Hill Groves/Cleared for Lace Lantern`). They are no longer in `data/groves.txt`; the list with them is in `2026-12-11 before lantern path`. One Knot Tree at -248, 152 was also lifted 1.63 m, because the path's bank raises the ground there.
