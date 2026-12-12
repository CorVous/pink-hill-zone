Run from a folder holding the files in `data`, with these scripts in `tools` and `PYTHONPATH=tools` (numpy, scipy, pillow).

1. `map.py` draws the terrain map. `route.py` plans the main loop (`trail.bin`), `network.py` the branches (`network.json`).
2. `island.py` is the outline. `rut.py` splits, dents and cuts the ground in `ground/` (one file per hill tile).
3. `brush.py` clears and adds plants (`newinst/`; it starts from the original plant lists in `Scene Backups/forest texture tools`).
4. `backing.py` and `under.py` make the hessian, the underside and its rock textures. They need the source photos in `tex/src`.

`data/*_inst.bin` are the finished plant lists: 12 floats per plant, the top three rows of its world matrix.

Since the hill groves: `join.py` makes the two main trail arms meet at the spawn, and `rut.py` also calls `shade.py`, which needs `newinst/groves.txt` (kept in `hill grove tools/data`).

Since the Lace Lantern: `lantern_route.py` plans the path to its door (`data/graded.npy`: x, z, height every 0.5 m, door first; also "Lantern path" in `network.json`). `lantern_mound.py` cuts and fills the hillside along it, and `rut.py` calls it. Only the tiles B3 and Centre changed. `shade.py` also shades the ground under the Net Pavilion.
Copies of `rut.py` and `shade.py` from before are in `2026-12-11 before lantern path`.

Since the lantern became the sun: `shade.py` and `rut.py` shade the ground from a lamp at -314, 205, 134 instead of from a fixed direction. The bake (`Island light (baked)` in the scene) and the materials' `_SunDir` use the same point, so change all three together. The earlier copies are in `2026-12-11 before tree buildings and lantern light`.

Since the island buildings: newer copies of `rut.py`, `shade.py`, `island.py`, `network.json` and the plant lists are in `Scene Backups/island building tools`. Use those.
