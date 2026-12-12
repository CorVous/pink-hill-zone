# Island building tools

Scripts that made the nine island buildings, their paths and the ground under them (11 December 2026). The finished models are in `Assets/PinkHillZone/City/Source~/IslandBuildings.blend`, so these are only needed to rebuild from the rules.

**`rut.py`, `shade.py` and `island.py` here are newer than the ones in `trail and island tools`.** Use these for any ground change, or the buildings' pads, paths and cloths will be lost.

Needs numpy, scipy and pillow. Copy the scripts and the contents of `data` into one folder and run from there. Put the `Cord` PNGs from `Lantern/Textures` and the `Plant` PNGs from `Buildings/Textures` in `weave/`. Some scripts hold full paths to this project.

1. `fetch.py` downloads the CC0 scans from the local asset library. `plants.py` turns them into `Plant0` to `Plant7`.
2. `common.py` has the shared parts (bundles, ropes, thatch, rails, huts). `hall`, `rughouse`, `tower`, `banyan`, `carpet`, `hoop`, `weighted`, `pier` and `spindle` each write one building to `bin/`, at three levels of detail plus a collider.
   - `props.py` has the furniture, tools and cloth. `lived.py` says what stands in each building.
   - `audit.py <name>` lists pieces that touch nothing. It does not know about the rug cloths, so things standing on those can be false alarms.
3. `trails.py` plans the paths: reads `network_before.json`, writes `network.json`.
4. `rut.py` makes the nine ground tiles from `ground/*.bin`. It calls `pads.py` (level ground, and the Rug House's dig-out), `shade.py` (soft shadows) and `lantern_mound.py`, and adds the rug cloths from `bin/*_sheet.npz`.
5. `plants_clear.py` takes plants and hummocks off the paths and floors. `conflicts.py` lists trees in the way.
6. `walks.py` writes the routes for the walking test. `push.txt` lists the high spots for the falling test.
7. `toblend.py` makes the Blender file (Blender 4.4).
8. `vm.py` sets cameras for `TempBuildingTools.Shots`, and `contact.py` makes the contact sheet from the pictures.

`TempBuildingTools.cs.txt` is the throwaway Unity editor script that loaded all this, took the pictures and ran both tests. To use it, put it in an `Editor` folder as `.cs` and change the folder paths in it.

Keep `network_outline.json` as it is. `island.py` draws the island's outline from it, so reading the new paths instead would change the shape of the coast.

After loading a building, `TempSplit.cs.txt` splits it into sections with their own detail levels (`TempSplit.Run("Bundle Hall")`, or `""` for all that are still whole). `TempPerf.cs.txt` times the island from 11 places.
