# Light trace

Works out the light in and around houses for a VRC Light Volume, outside Unity.

1. `export_shapes.cs.txt` runs in the editor and only reads. It writes the near meshes around 48 Welcome to `geo.bin`: three corners, colour, lamp mark and kind for each triangle. House lamps are the parts with vertex alpha above 0.9.
2. `Program.cs` traces rays from every cell: sky, the Lace Lantern, the lamps, and three bounces.
   `tr.exe geo.bin out.bin 90 0 -232 28 16 60 1 2048 5 -419 202 334`
   That is the box corner, the cells each way, the cell size in metres, rays per cell, lamp strength, and the way to the Lantern.
3. `pack.py out.bin vol.f32` fills cells inside walls from their neighbours and lays the data out the way Light Volumes stores it.
4. `preview.cs.txt` draws before and after pictures with a hidden camera, then puts every setting back. It changes nothing in the scene. Its `@…@` marks are filled in by the caller, and `figure.shader` must be in Assets for the stand-in avatars.

Tried on 2026-12-16: 26,880 cells in 34 s. Outdoors it lands within about a tenth of the island's own baked volume. Lamp strength 1.5 left rooms gloomy, 8 was brighter than needed, 5 looked right.

## Putting it in the scene

5. `probe_places.cs.txt` picks where light probes go: every 2 m around the houses, every metre where the light changes quickly, and every 40 m over the rest of the island, where they take the island volume's light. Unity uses light probes everywhere or nowhere, so the whole island needs some.
6. `make_probes.py places.f32 out.asset Name` writes them as a Unity `LightProbes` asset, tetrahedra included, so nothing has to be baked. Unity reads it back to within 0.00005 of the expected light.
7. `make_assets.cs.txt` makes the files in `City/Light`: a larger copy of the light volume atlas with the houses in it, and a copy of the scene's lighting data that points at the new probes. The originals are not changed.
8. `add_to_scene.cs.txt` adds the House Light object and points the scene at those copies. Afterwards call `ftLightmaps.RefreshFull()`, because swapping lighting data drops Bakery's lightmap from the ground, then `UpdateVolumes()` on the Light Volume Manager.

To go back: switch House Light off for Light Volumes, and set the scene's lighting data to `Scenes/VRCDefaultWorldScene/LightingData.asset` for light probes, then call `ftLightmaps.RefreshFull()`.

Pressing Pack Light Volumes on the manager also works, and writes over the scene's original atlas file.
