# Walk-in house tools

Throwaway scripts that made 48 Welcome, the first Thrum house you can walk into (16 December 2026). The result is `City/Models/Welcome.asset` and `City/Prefabs/Welcome.prefab`. The Blender file is `City/Source~/WelcomeWalkIn.blend`.

They need `kit.py`, `parts.py`, `things.py` and the textures from `../m3d` in the same folder.

1. `p1.cs.txt` measures the ground on the plot and writes `ground48.txt`.
2. `welcome.py` builds the house in Blender at three levels of detail, plus a collider. It also works out the light at each point: how open it is, whether the Lantern reaches it, and the lamps. `wbase.py` has the shared parts.
3. `pack48.py` folds that light into the vertex colours and writes flat files: `lit=2.6 amb=.62 sun=.7 floor=.15`.
4. `w48.cs.txt` loads them into the open scene, in place.
5. `walk.cs.txt` walks bodies of three heights through the house both ways and looks for places with no way out. `cost.cs.txt` times the house on and off.
6. `wsave.py` saves the Blender file, and `pf.cs.txt` the prefab.
