# Timing Pink Hill Zone in a real VRChat client

- `PHZProf.cs.txt` stands the player at nine views and switches one thing off at a time, logging `[Prof]` lines. Then it visits the townsfolk and logs `[Folk]` lines.
- `PHZProfSetup.cs.txt` makes a copy of the world with it in, and exports that as a local world file. The real scene is never changed.
- `read_run.py` matches the log with a PresentMon recording: medians, 95th and 99th percentiles, and what each thing costs against the controls on either side of it.
- `breakdown.cs.txt` is the quicker version for the editor.

To use them, put the first two in `Assets/_PerfTest` (the second in its `Editor` folder) without the `.txt`, and take them out again afterwards.

The distance groups in `Pink Forest/LOD Cells` control plants that live under `Pink Forest/Ground Cover`. Switching the groups off draws every plant at once, so never time them that way, and never put one renderer in two groups.

Results on 2026-12-16, desktop, 1600x900, nobody else there: empty world 1.8 ms, Pink Hill Zone 2.8 to 3.9 ms. Without the hummocks' third LOD: 0.9 ms faster at spawn and the Loom Banyan, 0.7 in the fir forest, 0.35 over the fans.

# The same in a headset

`vr/` is the version for VR. It lifts the viewpoint to standing height and turns it the right way, so the headset can lie on a desk. `PHZProfSetup.Make(false, false)` switches 22 parts at nine views, `Make(false, true)` splits the rug shader and the fogs further at four, and `Make(true, false)` is the empty world. `rug_variants.py` writes the rug shader's test versions, which go in `Assets/_PerfTest` with `Plain.shader`. `run.sh` starts VRChat and reads SteamVR's own time for every frame.

Results on 2026-12-17: Bigscreen Beyond, 2688 x 2688 per eye, 90 Hz (11.1 ms a frame), RTX 4070 Ti, VRChat on Medium with anti-aliasing off, nobody else there. GPU ms, median:

| | spawn | indoors | square | Knot | over town | firs | fans | banyan | lantern, east |
|---|---|---|---|---|---|---|---|---|---|
| Empty world | 2.8 | 2.8 | 2.8 | 2.8 | 2.8 | 2.8 | 2.8 | 2.8 | 2.8 |
| Pink Hill Zone | 6.4 | 4.9 | 6.0 | 4.8 | 6.5 | 7.0 | 6.5 | 6.9 | 6.7 |
| CPU | 2.9 | 2.4 | 2.4 | 2.5 | 3.1 | 3.7 | 3.2 | 4.0 | 3.8 |

SteamVR counted no dropped frames; 3 of about 26,300 were shown twice. The controls agree to about 0.1 ms.

Tried without gain: looking the backing up only where threads can show, and the trail's noise only near a trail (under 0.1 ms); the rug without writing its own depth (nothing).
