# Light probes plan

Goal: people and loose things get dim, warm light indoors instead of outdoor light.

## What there is now

- One VRC Light Volume over the whole island: 1200 x 80 x 1200 m in 144 x 10 x 144 cells, so a cell is 8 m wide. A house fits inside one cell.
- No light probe group. Avatars whose shaders don't know Light Volumes get the flat scene ambient colour everywhere.
- The bake only saw the bare ground. No house, shed, tree or building is marked to take part, so there is no indoors, and no shade under the Loom Banyan, in the light data.
- House lamps are painted into the houses' vertex colours. They light the walls and nothing else.

## What to add

Both kinds, from the same bake. Avatar shaders that know Light Volumes ignore probes wherever a volume reaches, and the island volume reaches everywhere, so probes alone would leave those avatars wrong.

1. Smaller Light Volumes over the house clusters, about 14 boxes with 1 m cells. There can be 32 volumes in a world, so one per house (84) isn't possible.
2. A light probe group, about 7,000 probes:
   - houses: a grid through each room at ankle, chest and head height, one each side of every doorway, and a ring outside (about 30 a house)
   - sheds: about 8 each
   - lanes: every 6 m, at two heights
   - extra under the Loom Banyan, at the Lace Lantern, in the Net Pavilion and the Bundle Hall
   - open rug: every 25 m, at two heights
3. For the bake only: houses, sheds and the big buildings marked as light blockers, and a small baked light at every house lamp.

## Order in the editor

1. Try 48 Welcome and its neighbours only. Compare pictures before and after.
2. Bake the rest in the background, as light probes only, so the ground's lightmap stays as it is.
3. Check that walls haven't gone too dark: houses already have shade painted in, and they read the volumes too.
4. Time the forest and the fog with the extra volumes, since both read them.
