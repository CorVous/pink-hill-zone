# Pink Hill Zone: Building Placement

Plan, 11 December 2026. Nothing here is built yet. The Lace Lantern and Net Pavilion are already in the scene (see `building_concepts.md`).
Map and pictures: `Prototype Screenshots/Building Placement`. The grey and flat-coloured shapes in them are stand-ins at mockup size.

Sizes are read off the paintings, taking a person as 1.75 m. Positions are Unity x, z. "Faces" is where the door looks, with +z as north.
Walks are measured along the trails from spawn, plus the new path.

## Sites

Suggested building order: Bundle Hall, Lifted Rug House, Root-Lattice Tower, Giant Loom Banyan, and the Loom House last.

| # | Building | x, z | Ground height | Faces | Size | Walk from spawn | New path | Trees to clear | Ground tile |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Bundle Hall | 28, 84 | -0.7 | west-south-west, to the trail | 10.5 wide, 26 long, 10.5 high | about 300 m | 10 to 20 m | 0 | Centre |
| 2 | Lifted Rug House | -263, 5 | -3 at the door, 11 behind | north-west, to the trail and the lantern | mound 32 wide, opening 15 wide, 7 high | about 170 m | about 45 m | 0 | B3 |
| 3 | Root-Lattice Tower | 64, 208 | 5 to 6 | south-west | 27 high, roots 26 across | about 520 m | about 80 m | 0 | Centre and A2 |
| 4 | Loom House | -453, -244 | 5.4 | west, off the rim | 29 wide, 12 deep, 19 high | about 590 m | about 60 m | 1 Lace Parasol | C3 |
| 5 | Giant Loom Banyan (new concept) | -124, 324 | 20.8 | all round | crown over 100 across, 60+ high | about 290 m | about 40 m | about 49 for a 34 m clearing | A2 |

## Why there

1. **Bundle Hall.** The flattest spot beside a trail (1.4 m of fall under the whole hall). 13 Yarn Columns, the tree it is based on, stand within 80 m. The lantern lights its front.
2. **Lifted Rug House.** A natural hollow with a slope rising 11 m in 20 m behind it, so the hill is already there to lift. It answers the concept's "hard to spot from afar" by sitting in full view of the trail, the closest to spawn.
3. **Root-Lattice Tower.** A bare crest with firs behind it, like the painting. Its crown shows from spawn and draws people to the east side. Three Loom Banyans stand within 80 m.
4. **Loom House.** A dip in the rim between two higher shoulders. The ground already sweeps down to the edge the way the painting's cloth does, the firs stand behind it, and the lantern lights it from the side, which shows up threads best. It cannot be seen from spawn: it is a discovery.
   - Other choice (4b): -168, -439, facing south-west. Flatter (1.7 m), no trees to clear, and the lantern shows in the same view, but it needs about 280 m of new path and the ground bulges towards the rim instead of sweeping down.
5. **Giant Loom Banyan.** The hilltop in the middle of the northern forest, ringed by trails. It rises well above the firs, so it shows from spawn and from the lantern, but stays lower than the lantern.

## Giant Loom Banyan: what makes it its own tree

Pictures: `07_giant_loom_banyan.png`. Made from new shapes in the real scene, using the island's bark shader and the banyan's own leaves.

- Nine thick cords, ivory, plum and indigo, stand apart at the foot. You walk between them into a hollow trunk with a round opening to the sky.
- Two limbs rise high and seven spread low, so it keeps the small banyan's outline.
- The hanging roots are strung in five twisted sheets, like harps, with a gold thread every twelfth.
- Cloth in the rug's pattern grows up the sheets from the ground, half woven.
- Seed pods shaped like weaving shuttles.
- The model was a throwaway and was not kept. Build the real one in Blender from the pictures.
- Watch for: it and the Root-Lattice Tower both use twisted roots. Keep the tower dark, dense and climbable, and the banyan open and airy.

## Materials

From the library at http://10.0.0.75:8855/llms.txt. Everything named here is Poly Haven or ambientCG, CC0, so it fits the open source licence. Recolour to the island's plants, as the lantern does, and list each one in a CREDITS.md.
Reuse the lantern's `Cord0` to `Cord7` first: they are already made from the island's barks.

| Building | Part | Island plant it should look made from | Library material |
|---|---|---|---|
| Bundle Hall | Arches and columns | bundled Yarn Column stems and Gum saplings | Japanese Camphor Bark, Metasequoia Bark |
| | Bindings | dyed Knot Tree fibre | Rope 001, Rope 002 |
| | Walls, lattice, mats | split Fir and Fan Tree stems | Wicker 004, Wicker 010 A, Wicker 013, Tatami Mat |
| Lifted Rug House | Rolled edge | the island's own hem | Hessian 230, Hessian 380 (already used for the trails and yarn) |
| | Ribs, window rings | Bristlecone and Fir wood | Japanese Camphor Bark, Wood Trunk Wall |
| | Floor, stools | Fir logs | Tree End 001, Tree End 004 |
| Root-Lattice Tower | Roots | Loom Banyan and Bristlecone roots | Bark Willow, Japanese Camphor Bark, Palm Bark |
| | Ramp, lookout | split Fir planks, Net Canopy rails | Rough Wood (already used), Wicker 007 A |
| Loom House | Posts and beams | whole Fir trunks, bound | Metasequoia Bark, Rope 001 |
| | Thatch | pink Muhly grass | Reed Roof 03, Thatched Roof 001 A, under real grass tufts |
| | Walls | woven Fan Tree strips | Wicker 001, Wicker 004 |
| | Threads, cloth | Loom Banyan roots, the rug | Rope 002, and the island's rug shader |
| Giant Loom Banyan | Cords | its own bark | Japanese Camphor Bark, Metasequoia Bark |

## What each site needs from the ground

- **Paths** are pressed into the ground mesh by the tools in `Scene Backups/trail and island tools`. Do all five paths in one pass.
- **Rug House:** needs a real opening cut in both the visible ground and the matching walking surface (tile B3), because the room goes into the hill.
- **Loom House:** the cloth has to join the rug without a seam, the ground droops 2.4 m over the last 8 m to the rim, and thin threads can shimmer in VR. That is why it comes last of all.
- **Giant Loom Banyan:** clearing firs means rebuilding their far-view cells and their shadows on the ground.
- **Fog:** the stand-ins were missing from the fog's depth and were fogged over. Check the first real building in fog early.
- **Light:** the bake and the ground shadows need redoing once the buildings are in.
