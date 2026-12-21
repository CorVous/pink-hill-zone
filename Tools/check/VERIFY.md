# Check a change to Pink Hill Zone

1. Run `python Tools/check/check.py`. It compiles the scripts and checks the commit rules without opening Unity. It doesn't catch UdonSharp-only errors.
2. In the open editor, through Unity MCP, select the PinkHillZone instance first. Check that Cor isn't in Play mode, refresh, let UdonSharp compile, and read the console for new errors.
3. Look at what changed. Take a screenshot in the editor from where a player would stand, and open the picture. For a script, enter Play mode, use the part that changed, and try one case that should be refused.
4. Restore anything Play mode or the compile rewrote that isn't part of the change, by path.
5. If models or placement changed, look for flickering surfaces up close and from a distance.

## Leave for Cor

Networked behaviour, headset feel and game mechanics. Write a short checklist: what to try, with how many players, and what working looks like. Don't start VRChat clients, export or upload unless Cor asked.

## Report

Say what you ran, what it showed, and what nobody has tested yet. Send pictures Cor can open on a phone.
