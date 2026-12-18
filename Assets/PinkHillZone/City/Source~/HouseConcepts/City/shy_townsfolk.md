# Shy townsfolk

People live in Thrum. They hear you coming, and by the time you arrive they have just left. Shy, with a hint of uncanny.

## Rules

- You never catch one. Nobody is seen or heard nearer than 20 m (`nearest` on Shy Townsfolk, the one number to change): the houses next door are always empty.
- No faces and no close-ups: a dark, wrapped-up shape, holding whatever they were busy with.
- Nobody appears while you are looking. They are already there when you turn your head.
- They are hiding, not hunting. Every sound moves away from you.
- 48 Welcome never goes dark. Its family never asks how strangers came, and the made bed is for you.
- Each visitor has their own sightings. Nothing is synced.

## What happens

| You | They |
|---|---|
| Walk into a street | Lamps go out house by house ahead of you. The first house to hear you shushes the rest; after that, one small sound at a door: cloth, a pot lid, a stool. Then quick soft feet, going the other way |
| Run | The dark reaches further than when you walk, up to 44 m, and nobody lingers |
| Anywhere | Talk carries through the walls of lit houses just past the dark, every 15 to 30 s, and stops the moment that house hears you |
| Turn your head | Someone is standing at a lane's end or beside a wall. Or one is waiting round the next corner. Look straight at them for a second and a half and they slip behind it |
| Step indoors | A stool is still rocking, or a spindle still turning |
| Stay still for 20 s | The first lamps come back |
| Stay still for a minute | Every lamp is back, pots clink a few doors off, and they put up with being looked at for longer |

## Who is round the market square

| House | Who you might see | What they leave behind |
|---|---|---|
| 37 Marketmother | A net rigger with her long pole | A rope end swinging on the mast |
| 39 Plumstone | A fruit seller with a basket on her hip | The child's plum, already wrapped |
| 42 Crumbcloth | A baker with a loaf in both arms | Warm embers, a loaf half into its door cloth |
| 46 Carrywell | A porter bent under a bundle | A handcart still rocking on its axle |
| near 39 | The child who robs the plum stall every day | |
| 43 Humbug | Heard, not seen: the daughter hushing her father | The banner still swaying |
| 47 Odd Button | Heard, not seen: a pot lid | A mended top, still turning |
| 41 Penny Whistle, 38 Slatehouse | Heard, not seen | Five cups, the fifth one steaming |

## How it works

`Assets/PinkHillZone/City/Townsfolk/ShyTownsfolk.cs` runs the 16 houses within 62 m of the square. One script, one Update, no colliders, nothing synced.

- Lamps dim through `_LampColor` in a property block on the house's own renderers, so there are no new materials. Values are sent only while a lamp is changing.
- Figures: 3, sharing 5 shapes of under 500 triangles and one flat shader. They are drawn after the Rolling Fog with a thin haze of their own: under that fog a dark shape at 30 m came out the same grey as the wall behind it.
- Places to stand: 24, worked out from the town scan (`Scene Backups/townsfolk tools/spots.json`). Each can be seen from the lanes 28 to 55 m away and has cover within 3.2 m.
- Sounds: 4 sources, shared by the whole town. Each kind has a pool of clips and never plays the same one twice running. A run keeps one pair of feet.
- Stand still in a dark street and someone hiding coughs. Once they think you have gone they stir their tea, and stop dead if you come back.
- Looms, and people who hum at work, fall silent when you come near. `Assets/PinkHillZone/Sounds/IslandSounds.cs` does those, with the wind and creaks.
- Moving at VRChat's ordinary 4 m/s counts as middling noise, not running: they still show themselves. With the old scale it was the loudest there is, so anyone moving never saw a soul.
- Further than 130 m from the square it only checks once a second.

Tried without Unity: the real script against the town scan, two simulated hours of walking, stopping and running. 1.5 to 2.1 sightings a minute lasting 4 to 5 s, none that appeared in plain view, none nearer than 25 m, 9 of 332 gone while still in view (they dissolve over the last quarter second). Lamps were all back after 75 s of quiet, and at most 3 sight checks ran in one frame.

## Still to do in Unity

1. Make the script's Udon program, and place the manager, figures, 4 sources (each with a VRC Spatial Audio Source) and lamp lists.
2. Check every standing place against the real colliders. The scan is a grid of half metres.
3. See what dimming does to a room: lamplight is also painted onto the walls, and that part won't go out. If it looks wrong, the fix is a lamp mask in the house shader.
4. Pivots for the things left behind. House models are single meshes, so each one needs to be its own small piece.
5. Pictures, a video, and the measured cost. Expected under 0.1 ms of script and 3 small draws.
6. People in the buildings, which Cor asked for and the prototype doesn't have: standing places inside lit windows and doorways, ducking out of sight just before the lamp goes out. Needs the real windows to place them, and the slip timed to that house's lamp.
