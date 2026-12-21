Work with these Blender and Unity incrementally and iteratively with lots of checking screenshots, and only use scripts for throwaway operations.

This project will lean into a realistic artstyle while being a fantastical world.

For this project, you cannot modify any code without permissive licenses. I intend to publish this map under an open source license.


- Never commit `Assets/Bakery`, `Assets/Editor` or `Assets/RED_SIM`. They are paid, and this repo is public.
- Before laying out or furnishing a house, read its household in `Assets/PinkHillZone/City/Source~/HouseConcepts/City/households.md`, because each house should show who lives there.
- Houses look wonky through where straight parts are placed, never through bent meshes. Floors, decks and steps stay level, and walls stay plumb.
- Saving the scene adds about 90 MB to Git LFS, so commit it in batches.
- Check a script change with `python Tools/check/check.py`, then follow `Tools/check/VERIFY.md`. In a new clone, run it once with `--install-hook`.
