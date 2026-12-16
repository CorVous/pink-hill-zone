# Far version tools

Throwaway scripts that made every far version in the world from its near one, so nothing moves when it swaps. `WORK` stands for a scratch folder. The `.cs` files are bodies run inside the Unity editor.

- Trees: `m2` scores each swap. `cap2` and `bake16` photograph the trees from 16 sides. `sh16.py` writes the picture shader. `dump`, `ml.py`, `build.py` and `mk.cs` rebuild the middle versions with all of the near foliage. `cells.cs` sets how far each group of trees swaps, and gives the 275 fans north of the forest a far version. `tint` matches the colours.
- Lace Lantern: `lf.cs` dumps the meshes, `roots.py` thins the near roots ring by ring, `lantern_install.cs` puts them back and makes the root collider. `lant`, `lantm.py` and `walk.cs` check it.
- Buildings and rug edge: `oth` scores every swap by how many pixels change. `dmp.cs` and `mats.cs` dump, `far.py` thins tubes and calls `simplifier` for the rest, `inst.cs` installs. `vd2.cs` sets the rug edge distances and `hf.cs` the hummocks.
- `abc.cs` times old against new.

Unity reorders mesh points when it saves them. Read rings and sides from the texture coordinates, never from point order.
