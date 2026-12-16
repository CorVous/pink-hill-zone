# Fir, roof and column tools

Throwaway scripts from 15 December 2026. Run from a folder holding `py/`, with `data/`, `plant/` and `crit/` beside it. Needs numpy, scipy and pillow. Some hold full paths.

- `fir_trunk`, `fir_bough`, `parasol`, `bl`: the two reshaped trees (Blender).
- `atlas`, `cap.shader.txt`: their far pictures.
- `plantthatch`: writes the five island-plant thatch textures to `plant/`.
- `thatch`, `roofio`, `roofmerge`: the seven roofs. `roofmerge` starts from the old building meshes dumped to `data/roof/` (the originals are in `Scene Backups/2026-12-15 before fog restore and tree rework`).
- `colwood`: the lantern's wooden inner column. Starts from the old `stair_main` dumped to `data/lan/` (original in `Scene Backups/2026-12-15 before lantern wood column`).

The dumps are 18 floats per vertex (position, normal, tangent, uv, uv2, colour 0-255) after a vertex and index count, then the indices. A throwaway Unity script loads them back.
