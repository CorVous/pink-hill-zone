# Timing Pink Hill Zone in a real VRChat client

- `PHZProf.cs.txt` stands the player at nine views and switches one thing off at a time, logging `[Prof]` lines. Then it visits the townsfolk and logs `[Folk]` lines.
- `PHZProfSetup.cs.txt` makes a copy of the world with it in, and exports that as a local world file. The real scene is never changed.
- `read_run.py` matches the log with a PresentMon recording: medians, 95th and 99th percentiles, and what each thing costs against the controls on either side of it.
- `breakdown.cs.txt` is the quicker version for the editor.

To use them, put the first two in `Assets/_PerfTest` (the second in its `Editor` folder) without the `.txt`, and take them out again afterwards.

The distance groups in `Pink Forest/LOD Cells` control plants that live under `Pink Forest/Ground Cover`. Switching the groups off draws every plant at once, so never time them that way, and never put one renderer in two groups.

Results on 2026-12-16, desktop, 1600x900, nobody else there: empty world 1.8 ms, Pink Hill Zone 2.8 to 3.9 ms. Without the hummocks' third LOD: 0.9 ms faster at spawn and the Loom Banyan, 0.7 in the fir forest, 0.35 over the fans.
