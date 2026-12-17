# Pink Hill Zone

A VRChat world: a floating island of pink hills, woven trees and loom houses. Realistic surfaces, fantastical place.

![Pink Hill Zone](Screenshots/Pink%20Hill%20Zone%202026-12-11%2016-48-11-623.png)

## Opening the project

1. Install [Git LFS](https://git-lfs.com/) before cloning. Scenes, meshes, textures and Blender files are stored in LFS.
2. Open the folder with the VRChat Creator Companion (VCC). It installs the packages listed in `Packages/vpm-manifest.json`:
   VRChat Worlds SDK, VRC Light Volumes and Mochie's shaders.
3. Use Unity 2022.3.22f1.
4. Lightmaps were baked with [Bakery](https://assetstore.unity.com/packages/tools/level-design/bakery-gpu-lightmapper-122218), a paid asset that is not included.
   Import your own copy to see the baked lighting in the editor or to bake again. Without it, a few Bakery components show as missing scripts.

## Layout

- `Assets/PinkHillZone/`: everything made for this world, by area (Forest, Buildings, Lantern, Fog, Rug, Grass, ...).
- `Assets/Scenes/VRCDefaultWorldScene.unity`: the world.
- `Assets/BakeryLightmaps/`: the baked lightmaps.
- `Scene Backups/*tools/`: the Python and editor scripts that generated textures and meshes.
- `Source~` folders hold the Blender files. Unity ignores folders ending in `~`.

## Licence

Pink Hill Zone is released under the [GNU Affero General Public License v3.0](LICENSE).
Third-party parts keep their own licences, listed below and in each `CREDITS.md`.

## Credits

Each area has its own `CREDITS.md` listing every source. All third-party textures are CC0 scans from Poly Haven and ambientCG. Sounds are from freesound.org, CC0 but for one: "Kangaspuut / Old wooden loom from 1857, weaving a rag rug" by YleArkisto, CC BY 4.0 ([full list](Assets/PinkHillZone/Sounds/CREDITS.md)).
Shaders include VRC Light Volumes by RED_SIM (MIT) and a function from Mochie's shaders (MIT).
