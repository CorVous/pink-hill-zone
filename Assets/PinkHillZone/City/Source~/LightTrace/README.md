# Light trace

Works out the light in and around houses for a VRC Light Volume, outside Unity.

1. `export_shapes.cs.txt` runs in the editor and only reads. It writes the near meshes around 48 Welcome to `geo.bin`: three corners, colour, lamp mark and kind for each triangle. House lamps are the parts with vertex alpha above 0.9.
2. `Program.cs` traces rays from every cell: sky, the Lace Lantern, the lamps, and three bounces.
   `tr.exe geo.bin out.bin 90 0 -232 28 16 60 1 2048 5 -419 202 334`
   That is the box corner, the cells each way, the cell size in metres, rays per cell, lamp strength, and the way to the Lantern.
3. `pack.py out.bin vol.f32` fills cells inside walls from their neighbours and lays the data out the way Light Volumes stores it.
4. `preview.cs.txt` draws before and after pictures with a hidden camera, then puts every setting back. It changes nothing in the scene. Its `@…@` marks are filled in by the caller, and `figure.shader` must be in Assets for the stand-in avatars.

Tried on 2026-12-16: 26,880 cells in 34 s. Outdoors it lands within about a tenth of the island's own baked volume. Lamp strength 1.5 left rooms gloomy, 8 was brighter than needed, 5 looked right.

Still to do: put the volume in the scene, and make light probes from the same trace for avatars that don't read Light Volumes.
