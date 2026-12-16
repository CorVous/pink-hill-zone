# Forest textures: sources and licences

The plant textures are made from photo scans, cut up, rearranged and recoloured for Pink Hill Zone.
Every source is CC0 1.0 (public domain), so no attribution is required. It is listed here for provenance.

| Texture | Source photos |
|---|---|
| `Bark/Bark_FirFibre` | metasequoia_bark (Poly Haven) |
| `Bark/Bark_IvoryWood` | japanese_camphor_bark (Poly Haven) |
| `Bark/Wood_FirInside` | rough_wood (Poly Haven) |
| `Bark/Bark_GumPeel` | Bark009 (ambientCG) |
| `Bark/Bark_Coral` | Bark002 (ambientCG) |
| `Fir_Bough` | LeafSet019 (ambientCG), metasequoia_bark (Poly Haven) |
| `Gum_Leaves` | LeafSet013, Foliage008, Foliage001 (ambientCG) |
| `Fan1_Fans` | Bark002 (ambientCG) |
| `Fan2_Fans` | japanese_camphor_bark (Poly Haven) |
| `MuhlyTassels` | Foliage001, Foliage002, Foliage003, Foliage004 (ambientCG) |
| `DoilyOxalis` | LeafSet023, Bark002 (ambientCG) |
| `SundewKnots` | LeafSet020, FlowerSet001, Bark002 (ambientCG) |
| `Moss` | Moss002 (ambientCG) |
| `Grove_Leaves` | Foliage001, Foliage005, Foliage008, Bark002, Rope001 (ambientCG) |
| `Grove_Yarn` | Rope001, Rope002 (ambientCG), knitted_fleece, hessian_380 (Poly Haven) |
| `Bark/Bark_Palm` | palm_bark (Poly Haven) |
| `Bark/Yarn_Knit` | knitted_fleece (Poly Haven) |
| `Bark/Yarn_Jute` | hessian_380 (Poly Haven) |

- The `_Impostor` textures are pictures of the finished trees from 16 sides.
  The `_Above` textures are pictures of the same trees from 30 degrees up (8), 60 degrees up (7) and straight above (1).
  A tree whose look changes needs both made again; see `Scene Backups/forest texture tools/views from above`.
- The models and the four forest shaders were made for Pink Hill Zone.
  The shaders include VRC Light Volumes by RED_SIM (MIT).
- The Blender file is `Forest/Source~/TreePrototypes.blend`.
- The Fir (no cones) and the Parasol were reshaped later: `Forest/Source~/FirAndParasolRework.blend`, scene `Final trees as exported`, replaces those two in `TreePrototypes.blend`.
  Their scripts are in `Scene Backups/fir, roof and column tools`.
- The texture scripts are in `Scene Backups/forest texture tools`, with the positions of the ground plants
  (`*_inst.bin`, 12 floats per plant: the top three rows of its world matrix).
  The scripts expect the source photos in `tex/src`.
- `Generated/IslandGroundCover.asset` and `Generated/IslandFarForest.asset` hold the merged ground plants and far trees.
  A tree or hummock that is moved, added or removed needs its cell under `Pink Forest/LOD Cells` rebuilt.
- `Generated/GroundCoverAbove.asset` (`Pink Forest/Ground Cover From Above`) holds one flat card for each Oxalis, shown only far away and from above.
  If the Oxalis plants move, rebuild it too.
- The hill trees are under `Hill Groves`; their far trees are in `Generated/HillGrovesFar.asset`, and their scripts in `Scene Backups/hill grove tools`.
  Their soft shadows are in the ground mesh, so a moved tree leaves its shadow behind until the ground is rebuilt.
