# Checking models up close

Scripts used on 2026-12-21 to find and fix holes, floating parts, z-fighting, wall shading and tree problems. They are a record of the method: replace `WORKDIR` with a scratch folder before running them. The `.cs` files are snippets sent to the open editor through Unity MCP by `phz.py`.

- `exp.cs` exports the near models' triangles. `rebuild.sh` prepares them for the tests.
- `hr.py` looks from 19,092 spots and counts how often a view passes through a back face. 3,107 spots before, 329 after.
- `clip2g.py` cuts away the part of a triangle that is covered by a surface less than 1 mm away. This replaces the 12-19 method of moving surfaces apart, which left visible gaps.
- `realdiff2.cs` with `rdall.sh` renders each view twice with a 0.03 mm nudge and counts pixels that change. `HoleID.shader` and `ZFPos.shader` go in a temporary folder under `Assets`; take them out again.
- `shade.py`, `weld.py`, `outl.py` even out baked wall shading. `uvi.py` and `applyuv.cs` line up the rope and weave patterns.
- `hang.py`, `dolls.py` hang or stand loose parts.
- `sink.cs` lowers trees that stand off a slope; `sink_log.txt` has the old positions.
- `liner.py`, `lineap.cs` put a wool core inside the knot trees' flare.
- `cfix.cs` keeps a tree's full model until 5 m past the farthest tree in its group; `cfix_log.txt` has the old values. `ab.cs` times old against new.
- `lodm.py`, `lodw.py`, `lodap.cs` copy the wall shading and patterns to the distant models. `lodcmp.py` draws them side by side.

## Making props readable

`readable props/` rebuilt about 2,550 props whose shape did not say what they were (boots, jumpers, gloves, bells, sacks, nets, yarn, cushions, folded cloth, bread, soup, cups, bears, tools, slates, stove fires and one-offs like the goose, the ear and the beehives).

- `shapes.py` holds the new shapes. Each takes the same arguments as the kit function it replaces.
- `repo.py` runs in Blender with the town's kit scripts. It builds every house three times (one per level of detail) and notes, for each prop, the old pieces and the new ones. `regen.sh` runs it in parts.
- `dumpb.cs` exports the current meshes. `apply.py` finds the old pieces in them, also where they were moved or re-dyed by hand, takes them out, and adds the new ones with the old baked light. `imp2.cs` puts the meshes back. House meshes stay edited in place.
- Plain paint is layer 4 with the UV held at (0.3535, 0.1191).
