Sheds and lanes of Thrum. Uses the house kit (`wk.py`, `run.py`) and `wbase.py` from `walk-in houses`; replace WORK with a work folder.

1. `occ.cs` (Unity) measures ground height and what is walkable, every 0.5 m around the houses.
2. `route.py` places the sheds near their planned spots, then finds a way from every door and shed to a lane (`routes.json`).
3. `wear.py` wears lanes and paths into the ground meshes: it splits triangles under them and sets the third UVs. Heights never change, so the walking surface still fits. Always start from the ground as it was before any lanes. `wearin.cs` puts the result into Unity.
4. `qshed.py` lists the 69 sheds and what each holds, `shedkit.py` draws the things. Build and light them with the house kit's `run.py`, load with `load.cs`.
5. `clash.cs` lists sheds that touch something, `chk.cs` finds leaves in sheds and blocked paths.
