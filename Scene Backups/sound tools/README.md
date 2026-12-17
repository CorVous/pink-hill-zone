# Sound tools

Cuts the recordings listed in `Assets/PinkHillZone/Sounds/CREDITS.md` into the sounds the world plays. Needs Python with numpy and scipy, and ffmpeg with rubberband.

- `make_sounds.py <recordings> <Assets/PinkHillZone/Sounds>` makes all 148 clips. `<recordings>/fs` holds the files from Freesound, named `<id>_<use>.mp3`. They aren't in the repository: download them from the links in the credits.
- `mouth.py` makes hushes, coughs, breaths and talk less human: a little higher, with an uneven warble and a faint second voice. To change how strange they are, set `STRENGTH` in `make_sounds.py` to `little`, `between` or `strange` (the one in use) and run it again.
- `look.py <recordings>` prints where the sounds are in each recording, for choosing the cuts.
- `words.py <recordings>` runs speech recognition over them to flag spoken words. It misses things and makes others up, so someone has to listen.
- `make_page_clips.py <recordings> <folder>` makes before and after clips for comparing strengths.

`wind_grass` starts six seconds into its recording because the person who made it says its name first.
