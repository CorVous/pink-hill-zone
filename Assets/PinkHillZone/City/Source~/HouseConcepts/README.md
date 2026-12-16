# House concepts for Thrum

References for the planned city: 96 households, each with a story, a mockup and a rough 3D model.
Nothing here is in the scene. Unity ignores this folder because its parent ends in `~`.

![All 96 houses](City/16_all_96_houses.jpg)

## What is here

| Folder | Contents |
|---|---|
| `Models` | One `.blend` per house, at 1 unit = 1 metre |
| `Mockups` | One labelled board per house, with its story, cutaway, plan and size |
| `Renders` | The same views without labels: view, cutaway, plan and front |
| `City` | The city plan, views, quarter boards, all the stories and the reference links |
| `First drawings` | The first 2D house drawings, by quarter. The designs above replace them |

## Using the models

- Saved with Blender 4.5. Open in 4.5 or newer.
- Each file has three scenes: `Mockup`, `Cutaway` and `Plan`. Each has the camera and light of its picture, so rendering gives that mockup.
- The whole house, with its furniture, is `Mockup House` in the `Mockup` scene. The other two scenes hold trimmed copies for their pictures.
- `Setting` is only the backdrop. `Labels` holds the named features. The concept and story are in the `Concept` text block.
- They are references, not game models: parts are joined by material, pieces intersect, and there are no colliders, lightmap UVs or LODs. Doors, stairs, headroom and structure are untested.
- Keep the folder where it is. The models link to the textures in `Buildings/Textures` and `Lantern/Textures`.

## Sources and licences

- The models, drawings and stories were made for Pink Hill Zone. No third-party models or code are used.
- The textures are the island's own. Their CC0 scans are listed in [Buildings](../../../Buildings/CREDITS.md) and [Lantern](../../../Lantern/CREDITS.md) credits.
- The boards are set in Young Serif and Figtree (SIL Open Font License). The fonts are not included.
- `City/city_references.md` is links only, for study.

## The houses

### A. The Drip

No two alike, all of one kind: roots grip the pools, leaves catch the fog, and walls are root and wicker.

Materials: Root, wicker and skein-parasol leaf.

| No. | Household | Form | People | Files |
|---|---|---|---|---|
| 1 | Evenpour | Three cisterns in descending steps | 4 | [mockup](Mockups/01_evenpour.jpg), [model](Models/01_evenpour.blend), [renders](Renders/01_evenpour/) |
| 2 | The Wet Library | A drying loft on root legs | 3 | [mockup](Mockups/02_the_wet_library.jpg), [model](Models/02_the_wet_library.blend), [renders](Renders/02_the_wet_library/) |
| 3 | Sorrelhand | One long roof over one long table | 7 | [mockup](Mockups/03_sorrelhand.jpg), [model](Models/03_sorrelhand.blend), [renders](Renders/03_sorrelhand/) |
| 4 | Moss-Ears | A bath inside a pair of hands | 7 | [mockup](Mockups/04_moss_ears.jpg), [model](Models/04_moss_ears.blend), [renders](Renders/04_moss_ears/) |
| 5 | Underdrip | A broken gutter round an indoor rain | 4 | [mockup](Mockups/05_underdrip.jpg), [model](Models/05_underdrip.blend), [renders](Renders/05_underdrip/) |
| 6 | The Frog Choir | Five throats on lily pads | 5 | [mockup](Mockups/06_the_frog_choir.jpg), [model](Models/06_the_frog_choir.blend), [renders](Renders/06_the_frog_choir/) |
| 7 | Slowcure | A ward of stacked balconies | 8 | [mockup](Mockups/07_slowcure.jpg), [model](Models/07_slowcure.blend), [renders](Renders/07_slowcure/) |
| 8 | Stillwell | One grandmother room, nine buds | 10 | [mockup](Mockups/08_stillwell.jpg), [model](Models/08_stillwell.blend), [renders](Renders/08_stillwell/) |
| 9 | Bittercup | A teapot for two, facing apart | 2 | [mockup](Mockups/09_bittercup.jpg), [model](Models/09_bittercup.blend), [renders](Renders/09_bittercup/) |
| 10 | Reedmother | An enormous basket with its lid up | 4 | [mockup](Mockups/10_reedmother.jpg), [model](Models/10_reedmother.blend), [renders](Renders/10_reedmother/) |
| 11 | Nightwade | Two halves under a day and a night leaf | 6 | [mockup](Mockups/11_nightwade.jpg), [model](Models/11_nightwade.blend), [renders](Renders/11_nightwade/) |
| 12 | Last Puddle | A house left high on its own roots | 2 | [mockup](Mockups/12_last_puddle.jpg), [model](Models/12_last_puddle.blend), [renders](Renders/12_last_puddle/) |

### B. Ropewalks

No two alike, all of one kind: bound cord bundles bend into whatever each household needs, under gold bristlecone.

Materials: Cord bundle, reed and gold bristlecone.

| No. | Household | Form | People | Files |
|---|---|---|---|---|
| 13 | Threeply | Three halls twisted under one arch | 14 | [mockup](Mockups/13_threeply.jpg), [model](Models/13_threeply.blend), [renders](Renders/13_threeply/) |
| 14 | Backwards Anni | A crooked walk with a hall at your back | 3 | [mockup](Mockups/14_backwards_anni.jpg), [model](Models/14_backwards_anni.blend), [renders](Renders/14_backwards_anni/) |
| 15 | The Splice | Two unmatched roofs laced together | 9 | [mockup](Mockups/15_the_splice.jpg), [model](Models/15_the_splice.blend), [renders](Renders/15_the_splice/) |
| 16 | Knucklebone | A hand of four swollen knuckles | 4 | [mockup](Mockups/16_knucklebone.jpg), [model](Models/16_knucklebone.blend), [renders](Renders/16_knucklebone/) |
| 17 | Tarhand | A resin kiln with a secret ballroom | 2 | [mockup](Mockups/17_tarhand.jpg), [model](Models/17_tarhand.blend), [renders](Renders/17_tarhand/) |
| 18 | Halfhitch | A gold knot hiding a white spindle | 3 | [mockup](Mockups/18_halfhitch.jpg), [model](Models/18_halfhitch.blend), [renders](Renders/18_halfhitch/) |
| 19 | Weighhouse | A balance with a room in each pan | 4 | [mockup](Mockups/19_weighhouse.jpg), [model](Models/19_weighhouse.blend), [renders](Renders/19_weighhouse/) |
| 20 | Coilsleep | One enormous coil of rope | 8 | [mockup](Mockups/20_coilsleep.jpg), [model](Models/20_coilsleep.blend), [renders](Renders/20_coilsleep/) |
| 21 | Longest Yard | The longest, thinnest house in Thrum | 4 | [mockup](Mockups/21_longest_yard.jpg), [model](Models/21_longest_yard.blend), [renders](Renders/21_longest_yard/) |
| 22 | Cat's Cradle | A room caught in a string figure | 6 | [mockup](Mockups/22_cats_cradle.jpg), [model](Models/22_cats_cradle.blend), [renders](Renders/22_cats_cradle/) |
| 23 | Hempwidow | Two ends of the bridge that fell | 2 | [mockup](Mockups/23_hempwidow.jpg), [model](Models/23_hempwidow.blend), [renders](Renders/23_hempwidow/) |
| 24 | Loose End | A hall that dissolves before its end | 5 | [mockup](Mockups/24_loose_end.jpg), [model](Models/24_loose_end.blend), [renders](Renders/24_loose_end/) |

### C. The Pile

No two alike, all of one kind: each lifts, digs, folds or heaps the rug in its own way, hemmed in root and cord.

Materials: Lifted rug, root and pink pile.

| No. | Household | Form | People | Files |
|---|---|---|---|---|
| 25 | First Tug | A corner of rug lifted like a blanket | 11 | [mockup](Mockups/25_first_tug.jpg), [model](Models/25_first_tug.blend), [renders](Renders/25_first_tug/) |
| 26 | Warmhill | Four hills on one another's shoulders | 12 | [mockup](Mockups/26_warmhill.jpg), [model](Models/26_warmhill.blend), [renders](Renders/26_warmhill/) |
| 27 | Moleskin | Molehills and one listening ear | 3 | [mockup](Mockups/27_moleskin.jpg), [model](Models/27_moleskin.blend), [renders](Renders/27_moleskin/) |
| 28 | Hatchet and Pillow | A felled giant and the hill against it | 2 | [mockup](Mockups/28_hatchet_and_pillow.jpg), [model](Models/28_hatchet_and_pillow.blend), [renders](Renders/28_hatchet_and_pillow/) |
| 29 | Featherbed | A quilt of nine beds under one porch | 10 | [mockup](Mockups/29_featherbed.jpg), [model](Models/29_featherbed.blend), [renders](Renders/29_featherbed/) |
| 30 | Soft Landing | A drum with a meadow on top | 7 | [mockup](Mockups/30_soft_landing.jpg), [model](Models/30_soft_landing.blend), [renders](Renders/30_soft_landing/) |
| 31 | Muhly Head | A single sheaf big as a barn | 6 | [mockup](Mockups/31_muhly_head.jpg), [model](Models/31_muhly_head.blend), [renders](Renders/31_muhly_head/) |
| 32 | Pincushion | A pincushion you can live in | 1 | [mockup](Mockups/32_pincushion.jpg), [model](Models/32_pincushion.blend), [renders](Renders/32_pincushion/) |
| 33 | Quiet Nap | A sleeping crescent with one eye open | 3 | [mockup](Mockups/33_quiet_nap.jpg), [model](Models/33_quiet_nap.blend), [renders](Renders/33_quiet_nap/) |
| 34 | Understair | Flaps of ground pegged open like tents | 5 | [mockup](Mockups/34_understair.jpg), [model](Models/34_understair.blend), [renders](Renders/34_understair/) |
| 35 | Sundew | A comb of six-sided cells, with dew | 2 | [mockup](Mockups/35_sundew.jpg), [model](Models/35_sundew.blend), [renders](Renders/35_sundew/) |
| 36 | Turners-Under | A tomb-hill in everyone's stripes | 5 | [mockup](Mockups/36_turners_under.jpg), [model](Models/36_turners_under.blend), [renders](Renders/36_turners_under/) |

### D. The Knot

No two alike, all of one kind: things slung, knotted and tensioned from posts and nets, open to the market.

Materials: Living mast, split stem and cord net.

| No. | Household | Form | People | Files |
|---|---|---|---|---|
| 37 | Marketmother | A ship's mast with the market furled on it | 9 | [mockup](Mockups/37_marketmother.jpg), [model](Models/37_marketmother.blend), [renders](Renders/37_marketmother/) |
| 38 | Slatehouse | An abacus with rooms for beads | 4 | [mockup](Mockups/38_slatehouse.jpg), [model](Models/38_slatehouse.blend), [renders](Renders/38_slatehouse/) |
| 39 | Plumstone | A crimson fruit with the stone taken out | 8 | [mockup](Mockups/39_plumstone.jpg), [model](Models/39_plumstone.blend), [renders](Renders/39_plumstone/) |
| 40 | Untier | The knot itself | 3 | [mockup](Mockups/40_untier.jpg), [model](Models/40_untier.blend), [renders](Renders/40_untier/) |
| 41 | Penny Whistle | A set of pipes you can live in | 5 | [mockup](Mockups/41_penny_whistle.jpg), [model](Models/41_penny_whistle.blend), [renders](Renders/41_penny_whistle/) |
| 42 | Crumbcloth | An oven with a family of loaves | 6 | [mockup](Mockups/42_crumbcloth.jpg), [model](Models/42_crumbcloth.blend), [renders](Renders/42_crumbcloth/) |
| 43 | Humbug | A grand front on a very small house | 2 | [mockup](Mockups/43_humbug.jpg), [model](Models/43_humbug.blend), [renders](Renders/43_humbug/) |
| 44 | Three Hats | Three hats, one on another | 1 | [mockup](Mockups/44_three_hats.jpg), [model](Models/44_three_hats.blend), [renders](Renders/44_three_hats/) |
| 45 | Swallow Net | A nest at the top of two poles | 7 | [mockup](Mockups/45_swallow_net.jpg), [model](Models/45_swallow_net.blend), [renders](Renders/45_swallow_net/) |
| 46 | Carrywell | The first cart, grown into a house | 5 | [mockup](Mockups/46_carrywell.jpg), [model](Models/46_carrywell.blend), [renders](Renders/46_carrywell/) |
| 47 | Odd Button | Mended from everything, including upside down | 3 | [mockup](Mockups/47_odd_button.jpg), [model](Models/47_odd_button.blend), [renders](Renders/47_odd_button/) |
| 48 | Welcome | Two arms held open | 6 | [mockup](Mockups/48_welcome.jpg), [model](Models/48_welcome.blend), [renders](Renders/48_welcome/) |

### E. Dye Steps

No two alike, all of one kind: bent bristlecone hoops, stained boards and racks, each coloured by its own vat.

Materials: Bent bristlecone, stained board and reed.

| No. | Household | Form | People | Files |
|---|---|---|---|---|
| 49 | Bluewidow | A small house under a wave of blue | 4 | [mockup](Mockups/49_bluewidow.jpg), [model](Models/49_bluewidow.blend), [renders](Renders/49_bluewidow/) |
| 50 | Madderfolk | A pyramid of ten red hoops | 10 | [mockup](Mockups/50_madderfolk.jpg), [model](Models/50_madderfolk.blend), [renders](Renders/50_madderfolk/) |
| 51 | Gallnut | A black box with a party on its head | 2 | [mockup](Mockups/51_gallnut.jpg), [model](Models/51_gallnut.blend), [renders](Renders/51_gallnut/) |
| 52 | The Rinse | A waterfall of rooms down a stair | 11 | [mockup](Mockups/52_the_rinse.jpg), [model](Models/52_the_rinse.blend), [renders](Renders/52_the_rinse/) |
| 53 | Saffron Argument | One hoop, argued in half | 2 | [mockup](Mockups/53_saffron_argument.jpg), [model](Models/53_saffron_argument.blend), [renders](Renders/53_saffron_argument/) |
| 54 | Pinkmaker | Four vats the size of houses | 8 | [mockup](Mockups/54_pinkmaker.jpg), [model](Models/54_pinkmaker.blend), [renders](Renders/54_pinkmaker/) |
| 55 | Colourblind Jory | An eyepiece made of seven greys | 2 | [mockup](Mockups/55_colourblind_jory.jpg), [model](Models/55_colourblind_jory.blend), [renders](Renders/55_colourblind_jory/) |
| 56 | Hangfire | A tall rack with the house in its shadow | 3 | [mockup](Mockups/56_hangfire.jpg), [model](Models/56_hangfire.blend), [renders](Renders/56_hangfire/) |
| 57 | Fastness | A plain house whose best side is underneath | 4 | [mockup](Mockups/57_fastness.jpg), [model](Models/57_fastness.blend), [renders](Renders/57_fastness/) |
| 58 | Splashback | A wall of paint with a house behind it | 7 | [mockup](Mockups/58_splashback.jpg), [model](Models/58_splashback.blend), [renders](Renders/58_splashback/) |
| 59 | Bleachfield | White cloth, pulled out until it is nearly nothing | 2 | [mockup](Mockups/59_bleachfield.jpg), [model](Models/59_bleachfield.blend), [renders](Renders/59_bleachfield/) |
| 60 | Runoff | A bare hoop dome gone to wrong-coloured garden | 3 | [mockup](Mockups/60_runoff.jpg), [model](Models/60_runoff.blend), [renders](Renders/60_runoff/) |

### F. Spindle Rows

No two alike, all of one kind: everything stands on a spindle's logic of shaft, winding and whorl, capped in muhly.

Materials: Wound cord, whorl wood and pink muhly.

| No. | Household | Form | People | Files |
|---|---|---|---|---|
| 61 | Topwhorl | A drop spindle as tall as the weather | 9 | [mockup](Mockups/61_topwhorl.jpg), [model](Models/61_topwhorl.blend), [renders](Renders/61_topwhorl/) |
| 62 | Catchlight | A white spindle leaning toward the Ropewalks | 3 | [mockup](Mockups/62_catchlight.jpg), [model](Models/62_catchlight.blend), [renders](Renders/62_catchlight/) |
| 63 | Burr | A burr caught on a stalk | 5 | [mockup](Mockups/63_burr.jpg), [model](Models/63_burr.blend), [renders](Renders/63_burr/) |
| 64 | The Hum | Two great wheels with a reader between | 3 | [mockup](Mockups/64_the_hum.jpg), [model](Models/64_the_hum.blend), [renders](Renders/64_the_hum/) |
| 65 | Thin Man's Tower | Seven floors, each added out of love | 2 | [mockup](Mockups/65_thin_mans_tower.jpg), [model](Models/65_thin_mans_tower.blend), [renders](Renders/65_thin_mans_tower/) |
| 66 | Singlestrand | Twelve thin towers round one pot | 12 | [mockup](Mockups/66_singlestrand.jpg), [model](Models/66_singlestrand.blend), [renders](Renders/66_singlestrand/) |
| 67 | Greyhair | A creel of bobbins on two pegs | 3 | [mockup](Mockups/67_greyhair.jpg), [model](Models/67_greyhair.blend), [renders](Renders/67_greyhair/) |
| 68 | Bridgefolk | A house hung under a bridge | 5 | [mockup](Mockups/68_bridgefolk.jpg), [model](Models/68_bridgefolk.blend), [renders](Renders/68_bridgefolk/) |
| 69 | Fluffcatch | A pile of mattresses with a funnel for drift | 6 | [mockup](Mockups/69_fluffcatch.jpg), [model](Models/69_fluffcatch.blend), [renders](Renders/69_fluffcatch/) |
| 70 | Oddtwist | A tower that is mostly machine | 2 | [mockup](Mockups/70_oddtwist.jpg), [model](Models/70_oddtwist.blend), [renders](Renders/70_oddtwist/) |
| 71 | Nightwound | The street's own lantern | 4 | [mockup](Mockups/71_nightwound.jpg), [model](Models/71_nightwound.blend), [renders](Renders/71_nightwound/) |
| 72 | Plumbline | A perfectly straight tower round a thread | 8 | [mockup](Mockups/72_plumbline.jpg), [model](Models/72_plumbline.blend), [renders](Renders/72_plumbline/) |

### G. The Selvedge

No two alike, all of one kind: posts, warps and stitches at the hem. Five of them stand on the rim or hang over it.

Materials: Loom post, warp cord and dyed muhly.

| No. | Household | Form | People | Files |
|---|---|---|---|---|
| 73 | Holdfast | A loom house pinned by two needles | 9 | [mockup](Mockups/73_holdfast.jpg), [model](Models/73_holdfast.blend), [renders](Renders/73_holdfast/) |
| 74 | Overhang | A house slung over the drop | 5 | [mockup](Mockups/74_overhang.jpg), [model](Models/74_overhang.blend), [renders](Renders/74_overhang/) |
| 75 | Dropgarden | Stumps climbing back up the fold | 3 | [mockup](Mockups/75_dropgarden.jpg), [model](Models/75_dropgarden.blend), [renders](Renders/75_dropgarden/) |
| 76 | Patchwork | Four quarters sewn into one house | 8 | [mockup](Mockups/76_patchwork.jpg), [model](Models/76_patchwork.blend), [renders](Renders/76_patchwork/) |
| 77 | The Darn | A hole, beautifully mended | 2 | [mockup](Mockups/77_the_darn.jpg), [model](Models/77_the_darn.blend), [renders](Renders/77_the_darn/) |
| 78 | Windward | A prow built to be lifted | 6 | [mockup](Mockups/78_windward.jpg), [model](Models/78_windward.blend), [renders](Renders/78_windward/) |
| 79 | Stitchbird | Seven loops of chain stitch | 7 | [mockup](Mockups/79_stitchbird.jpg), [model](Models/79_stitchbird.blend), [renders](Renders/79_stitchbird/) |
| 80 | Inchworm | A looper caterpillar on the hem | 2 | [mockup](Mockups/80_inchworm.jpg), [model](Models/80_inchworm.blend), [renders](Renders/80_inchworm/) |
| 81 | Goatless | A perfect barn round nothing | 4 | [mockup](Mockups/81_goatless.jpg), [model](Models/81_goatless.blend), [renders](Renders/81_goatless/) |
| 82 | Lastlight | One thin house at the end of a plank | 2 | [mockup](Mockups/82_lastlight.jpg), [model](Models/82_lastlight.blend), [renders](Renders/82_lastlight/) |
| 83 | Hemsong | A bench roofed in a line of song | 10 | [mockup](Mockups/83_hemsong.jpg), [model](Models/83_hemsong.blend), [renders](Renders/83_hemsong/) |
| 84 | Shadowclock | A house that is a sundial | 3 | [mockup](Mockups/84_shadowclock.jpg), [model](Models/84_shadowclock.blend), [renders](Renders/84_shadowclock/) |

### H. Cloud Landing

No two alike, all of one kind: nests, stilts, rods and hoists. Six of them stand on the rim or hang over it.

Materials: Stilt bark, woven nest and fir bough.

| No. | Household | Form | People | Files |
|---|---|---|---|---|
| 85 | Highhaul | A derrick with an unbuilt house on its hook | 12 | [mockup](Mockups/85_highhaul.jpg), [model](Models/85_highhaul.blend), [renders](Renders/85_highhaul/) |
| 86 | Wetrope | Three rooms all leaning back on one rope | 9 | [mockup](Mockups/86_wetrope.jpg), [model](Models/86_wetrope.blend), [renders](Renders/86_wetrope/) |
| 87 | Skybait | Three floats up three rods | 3 | [mockup](Mockups/87_skybait.jpg), [model](Models/87_skybait.blend), [renders](Renders/87_skybait/) |
| 88 | Puffball | A column of baskets squashed by its own press | 4 | [mockup](Mockups/88_puffball.jpg), [model](Models/88_puffball.blend), [renders](Renders/88_puffball/) |
| 89 | Mallow | A cauldron with a bell for a hat | 6 | [mockup](Mockups/89_mallow.jpg), [model](Models/89_mallow.blend), [renders](Renders/89_mallow/) |
| 90 | Knotted Uncle | A hut in an enormous butterfly net | 4 | [mockup](Mockups/90_knotted_uncle.jpg), [model](Models/90_knotted_uncle.blend), [renders](Renders/90_knotted_uncle/) |
| 91 | Feathermend | A pulley wheel with rooms in the buckets | 3 | [mockup](Mockups/91_feathermend.jpg), [model](Models/91_feathermend.blend), [renders](Renders/91_feathermend/) |
| 92 | Greycatch | A fish-hook with a home for bait | 7 | [mockup](Mockups/92_greycatch.jpg), [model](Models/92_greycatch.blend), [renders](Renders/92_greycatch/) |
| 93 | Upsidedown | A house built from the ceiling down | 2 | [mockup](Mockups/93_upsidedown.jpg), [model](Models/93_upsidedown.blend), [renders](Renders/93_upsidedown/) |
| 94 | Mothlamp | A moth come down on a perch | 5 | [mockup](Mockups/94_mothlamp.jpg), [model](Models/94_mothlamp.blend), [renders](Renders/94_mothlamp/) |
| 95 | Foghorn | A horn with two people in it | 2 | [mockup](Mockups/95_foghorn.jpg), [model](Models/95_foghorn.blend), [renders](Renders/95_foghorn/) |
| 96 | The Returned | The net that caught Ishe, kept as the house | 3 | [mockup](Mockups/96_the_returned.jpg), [model](Models/96_the_returned.blend), [renders](Renders/96_the_returned/) |
