# Views from above

How the far trees and the lilac ground plants (Oxalis) got their looks from above. The `.cs.txt` files are method bodies that were run once in the Unity editor, not scripts for the project. Replace `WORKFOLDER/` with a folder of your own.

1. `1 capture trees.cs.txt` draws each tree from 8 sides at 30 degrees, 7 at 60 degrees and once from straight above, into `WORKFOLDER/imp`.
2. `above.py` (needs numpy and Pillow, run from the work folder with these files in `imp`) packs them into `<Tree>_Above.png` and `<Tree>_Above_Normal.png` and fits the strip outlines (`above.json`).
3. `2 put on far trees.cs.txt` gives the materials their textures and the far tree meshes their fourth UV channel. **It also makes the merged meshes' bounds 3 m larger on each side, so leave that part out if you run it again on the same meshes.**
4. `3 plant patches.cs.txt` makes `Generated/GroundCoverAbove.asset` and `Pink Forest/Ground Cover From Above`. It stops if they already exist, so delete both first to rebuild.
