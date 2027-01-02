# Version history

Every version of Castle Zvonov, newest first.

- **0.1, 0.2, ...:** something new to see or try (including browser castle updates).
- **0.2.1:** fixes only.
- **1.0:** Steam Workshop release.

## 0.26.2: Starting points reset (500 solo, 0 co-op)

*2 January 2027, 12:03 PM*

- **Starting points:** Removed the 10,000-point test override from `zm_zvonov.gsc`. Solo games start with the stock **500 points**, and co-op games start every player (including late joiners) at **0 points**.
- **BO3 build:** Script-only Link (`2m 8s`, 0 errors), installed into BO3 and packaged as `CastleZvonov.zip` for co-op playtesting.

## 0.26.1: Everything you found playing 0.26

*2 January 2027, 8:45 AM*

- **The ground is smooth now:** The stacked slabs are gone. Dirt and cobbles rise and dip gently through every yard and the village, up to 15 high. Indoors stays flat, and the two slabs in the Crypt are gone.
- **No more square blood:** Every stain is our own painting now: pools, smears, droplets, drag marks, handprints, and footprints, with a splash up the wall behind the weapon rack.
- **Ivy that climbs:** 64 patches of real ivy crawl up the castle walls and the village houses, clear of torches, shields, windows, and doors. The little trees are gone.
- **The High Altar:** The bell and its two angels are painted like the other paintings. The red cloth has six figures under gold arches around a shining bell.
- **The chapel rug:** Woven flowers, crosses, and bells, with worn patches, stains, holes, and ragged edges.
- **The second-floor rugs:** The runners all the way round the gallery, the solar's green carpet, and the library, children's, and bedside rugs are woven and worn like the chapel's, and lie in gentle folds. The rooftop feast has the chapel's rug.
- **Fallen guards:** Sculpted again in two poses, with bones, mail, a torn surcoat, and boots.
- **Gardens:** Leafy cabbages in hoed rows, and a proper scarecrow with a crow on his arm.
- **Washing lines:** Eight worn, patched, and torn garments that hang in folds. The tubs have staves, iron hoops, and wet cloth in the dye.
- **Also sculpted again:** the hens, the beehives, and the clay pots.
- **Behind the High Table:** You can walk there now.
- **Complete second floor (56 sculpted props across Atlases 7, 8 & 9):** Every room, tower, and wing on Floor 2 is now furnished with sculpted, hand-painted models — King Snogomir's hanging robes, boots, hats, and gilded mirror in the Wardrobe; carved bookcases, five rows of rounded leather books, rolling ladder, and Gothic lectern in the Library; the carved Council Table with the miniature relief valley and Castle Zvonov; tapestry loom, spinning wheel, yarn basket, harp, cradle, draped curtains, cushioned window seats, carved screens, and iron-bound candle chandeliers in the Solar; four-poster bed, cots, bearskin pelt, wooden bathtub, linen tent, towel rail, and washbasin in the Bedchamber & Bath; armillary orrery and gilded celestial star chart in the Star Room; carved wooden pull-horse and toy castle with pewter knights in the Children's Room; Lord Snogomir's round chess table and coin stacks in the Games Tower; war crossbows, feathered bolt keg, and straw/fur bed in the Watch Tower; two plate armour suits with skulls inside open visors in the Armoury; and mounted stag skull & antler trophies in the East Wing.
- **Real medieval doors, windows, and shutters on every house (Atlas 10):** Replaced every flat block door and shutter across all 22 wall buildings, 6 closed village houses (including massive Z-braced Tithe Barn doors and Gothic Wayside Chapel lancets), and 4 walk-in houses (carved open window frames, leaded bars, and folded-back shutters) with weathered oak planks, forged iron strap hinges, ring pulls, and warm candlelit leaded panes. All 7 buyable wooden doors (4 walk-in houses + 3 covered-walk doors) now use hinged Z-braced `script_model` leaves that swing open in both BO3 and the browser castle.
- **No more black strip at the horizon:** Expanded the outer skybox and dusk fog and wrapped the castle's outer fields in forested rolling Bohemian hills rising past upper-floor window sightlines, so looking out from Floor 2 or Floor 3 shows misty hills instead of the skybox's black bottom.
- **High Altar & yard realism polish (Atlas 11):** Sculpted the High Altar's Gothic brass cross, four turned brass candlesticks, and gilded crimson reliquary casket, plus gnarled chopping stumps with wedged axes, timber sawhorses with notched logs and crosscut saws, farm geese, curled sleeping barn cats, Brother Havel's label-eating goat, bound oak tonic tankards, the hammered-copper alembic still with its curved swan-neck condenser, wrought-iron hanging lanterns, and tripod iron fire braziers. Moved the West Abbey ruin clear of the Charnel Tower stair rail.
- **Nothing floats:** The iron gate is off the chapel ceiling, the mud is off the steps to the drawbridge, and a search of the whole map found about 30 smaller things that weren't touching anything. Two new checks look for stains, ivy, and heaps with nothing behind or under them every time the map is made.
- **Browser castle:** The thin stripes across the chapel floor are gone, and swinging house/walk doors animate with the real sculpted leaves.
- **BO3 map:** 18,365 brushes, 0 problems (2,301 fewer brushes as boxy furniture, doors, windows, and yard props moved to sculpted models). 158 sculpted props across 11 4K atlases (613,000 tris). Built cleanly (`List 2s, Compile 72s, Light 488s, Link 350s`, 0 errors) and verified with `tools/paths.py`: zombies walk on 1,515 of 1,520 ground pieces and reach **98 of 98 places** (including the rolling ground, swinging doors, and behind the High Table).

## 0.26: 69 sculpted props, painted signs, museum oil paintings, and siege decay

*1 January 2027, 11:25 PM*

- **69 sculpted medieval props across five 4K atlases (`props`–`props5`):**
  - **Toll booth & market stalls:** Matous the skeletal toll-keeper, weathered oak counter & strongbox, sagging wooden stalls with scalloped cloth awnings, brass & tin bells, meat pies (and finger pie), weathered toll booth shell, striped toll pole, price board, noticeboard, oak pillory with carved holes, reusable 8-spoke iron-banded cart wheels, handcart, and crashed cart.
  - **Training yard, heraldry & nature:** straw practice dummies (whole & beheaded), felt hat, steel sword, hanging punch sack, straw piles, quintain, 6 curved wooden shields (mounted flush on flat walls, round columns, and sloped fireplace hoods), 4 woven Kingdom of Zvonov swallowtail banners, 4 fluttering pennant flags, Savoy cabbages, drying herb bundles, tableware (jugs, brass/silver goblets & plates, loaves, inkwell), and pigeons.
  - **Weathered castle furniture:** Gothic poppyhead chapel pews, trestle tables, benches, ladder-back chairs, iron-bound chests, carved Gothic throne, oak spear racks, wheelbarrow, and wrought-iron candlesticks.
  - **Siege & decay storytelling:** corner timber/masonry debris piles, walk-over floor splinters & pebbles, failed furniture barricades, overhanging timber scaffolds, broken palisade fences, creeping castle wall ivy, smoldering burn piles, boarded zombie wall breaches, torn soot-stained crimson drapes, and fallen armored castle guards.
- **3 new aged museum oil paintings:** Replaced the old 3D-layered wall tapestries behind the Great Chapel Hall High Table throne and on the Gallery West Stair wall with flat matte oil-on-canvas paintings in carved oak & gold frames (`castle-painting`, `hunt-painting`, `bell-painting`), matching the Mad King portraits.
- **Castle-at-night atmosphere & environmental storytelling:** Added raised spiked forged-iron portcullis teeth under the main gatehouse and castle archways, 10 warm wrought-iron courtyard and village road lamp posts, banked wall-foot dirt drifts and breach shrapnel, indoor/outdoor blood pools, wall grime/blood stains, indoor chapel puddles, sacked Bell Tavern clutter, volumetric dusk light shafts and gentle wind-rippling banners/flags in the browser viewer, and extra rolling ground mist & blowing embers.
- **Every sign in the castle is repainted:** All 88 signs now use real brushwork on worn whitewashed boards, torn bed sheets, parchment, and brass (including `HELP` soaking through the rooftop sheet backwards from behind).
- **The white puff by the statue is gone:** Fixed the rain splash effect to lie flat in all 6 puddles instead of standing on edge.
- **BO3 map:** 20,921 brushes, 0 problems (4,924 fewer brushes than 0.25 as block letters and brush props moved to sculpted models). All 18 loops verified `>= 112` wide.

## 0.25: The Mad King in the round, oil portraits, and a cold foggy dusk

*1 January 2027, 8:27 PM*

- **A real statue of King Snogomir:** The blocky figure in the South Gate Yard is gone. He's sculpted now, from his own portrait: shaved sides, big beard, huge grin, crown, fur cape, chains, and his hand on his greatsword like a cane. The stone was painted once, and two hundred winters have worn it off.
- **What people think of him:** HE WOKE THEM is still nailed under his name, and somebody put up a board that says HIS IDEA. The eggs and the cabbage are still there too.
- **His crown fits:** In all four portraits it sits on his head now, instead of floating over it.
- **Old oil-on-canvas paintings:** Repainted all three bust portraits (regular, haloed saint, and ripped claw-slash) with thick visible brushstrokes, fine age cracks, coarse woven linen texture, and warm aged varnish.
- **No more glossy sheen in the game:** Switched the portrait material from Treyarch's glass-finished picture setting to matte dirty canvas (`t7_cloth_canvas_dirty_01`), with low gloss and a woven cloth bump map.
- **Full-body portrait:** Painted a proud crown-to-boots portrait of King Snogomir resting his hand on his greatsword like a cane, hung in the four largest gallery spots (East Stair wall, Armoury, Library, and South Gallery).
- **Spooky, cold, wet, foggy dusk:** Swapped bright daylight for a stormy twilight sky (`mobile_safehouse_twilight`), cold blue-grey atmospheric fog volumes calibrated to our dusk EV (`zvonov_fog` outside + `zvonov_fog_crypt` downstairs in the Crypt, based on `mp_apartments`), damp glistening cobbles/dirt/flagstones, ~35 wet rain puddles, and 51 looping weather and atmosphere effects (rolling ground mist, light rain impacts, wet wind, dripping arches and Crypt vault, drifting embers, still/forge steam, chapel dust motes, and falling leaves).
- **Area-by-area lighting moods:** Each doorway now shifts color and contrast — warm golden candlelight in the Great Chapel Hall and Gallery, fiery orange Forge and rooftop beacon, alchemical green around Brother Havel's still, moodier South Gate market lanterns, cold moonlit blue Graveyard and Charnel Tower, golden Bell Tower landmark glow, and deep Crypt shadows lit by cold spectral blue-violet around Pack-a-Punch.
- **Dark storytelling decals:** Added scorch marks under furnaces and fires, damp moss and muddy footprints, and dragged blood trails from the Crypt tombs toward Pack-a-Punch and the Bone Tunnel.
- **Subtle elevation changes and broken straight runs:** Added `tools/atmosphere.py` with gentle walk-over cobbled crowns across the yards, Crypt flagstone heaves, wet timber duckboards on the Wall Walk and balcony, and two off-axis mossy cloister ruin clusters in the wide North Abbey lawn (loop widths kept `>= 112`).
- **BO3 map:** 25,845 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths reach every area, house, stair, and spawn point. Not playtested yet.

## 0.24: The West Herbary Yard, and Brother Havel's testers

*1 January 2027, 5:34 PM*

- **The story in the yard:** Brother Havel started with cough syrup. Then Lord Snogomir asked for guards who don't get tired. Every perk in the castle was brewed here, and every one had a tester.
- **The still:** A big copper still in the middle of the yard, under an eight-sided roof like the Bell Tower's. It's on batch 41, and most lived. The fire is still burning, because nobody will go near it.
- **The testers:** Five of them sat down for a free drink. One felt nothing. One finished eating before the food came. One has two of everything, and one has three hands. The last one is still running, and you can see his footprints around the table.
- **The goat:** He's the only tester who liked it. He stands on the barrels and eats the labels.
- **The barrels:** MILD, LOUD, and RUN.
- **The spill:** A barrel fell over by the garden in spring. Please do not water the cabbage.
- **Leeches:** New ones on the left, used ones on the right.
- **The signpost:** PATIENTS go to the house. CURED points to the graveyard.
- **Under the balcony:** The three dark corners are a waiting room (soon), two beds (one patient is blooming), and the desk where he wrote the labels.
- **Two things to run around:** You can run around the still, around the testers' table, or around both. The loop is 144 wide at its narrowest. The yard used to be wide open.
- **Signs:** The letter I now sits in the middle of its space on every sign in the castle.
- **Holes around the Crypt gates:** Fixed. At both ends of the Bone Tunnel you could see the sky through the stone. It wasn't the gates: that stone was never drawn, and you only saw it once a gate let you down there.
- **About 200 smaller holes:** Fixed too. Most were thin strips at the tops of arches and windows. The biggest were under the tops of four wall towers.
- **Bell tower walkway:** Its supports now reach the walkway. There's a new beam under each of the eight corners, and every brace runs right up into the wood.
- **Towers at the top of the castle:** The columns in the two round towers stand at the sides of the way in now, so you can walk between them. The two towers at the top of the stairs have a stone archway instead of a beam that nothing held up.
- **Other loose beams:** The braces under both covered walks, a few on the round towers, the stables' hoist, and the rubbish piles all touch what they lean on.
- **Snogomir, the Mad King:** The lord is renamed from Lord Slavomil everywhere players see him, including the sign on his statue.
- **His portraits:** Replaced the old layered portraits in all 15 spots with a painted portrait (three versions: regular, haloed, and ripped with curling canvas) in a dark wooden frame with a thin gold edge. They're flat from the side now, with the canvas tucked into the frame.
- **BO3 map:** 25,803 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths reach every area, house, stair, and spawn point. Not playtested yet.

## 0.23: New roofs, greener yards, and the East Stables

*1 January 2027, 3:03 PM*

**Roofs**

- **Like the Charnel Tower:** The castle's two round corner towers and four towers on the outer wall now have the boarded wooden gallery under a wide round roof. Six of the houses along the walls have the same boards under their roofs.
- **Like the Bell Tower:** The castle's other two corner towers, the gatehouse towers, four more towers on the outer wall, and the small spires now have its eight-sided, flared roof with pale edges. So do two of the small houses, and the two chapels have a little bell turret.
- **The same wooden shingles everywhere:** The blue-grey slate is gone. The arches over the Wall Walk have shingled roofs too.

**Yards**

- **Grass and flowers:** 28 patches of grass, weeds and wildflowers along the paths and walls, and flower beds by the houses and around the well. You can walk through all of it.
- **The herbalist's garden:** Four beds, marked CURES, POISON, and NOT SURE. Three beehives, and an outhouse.
- **The abbey:** Cabbages (God is counting), a woodpile, and an outhouse with a sign that says PRAY.
- **The graveyard:** Flowers on the graves, and the monks' washing on a line.
- **The Village:** Dyed cloth drying behind the weaver's, outhouses for LORDS and THE REST behind the tavern, a henhouse, scarecrows, and the potter's shelf of pots, HARDLY BROKEN. One outhouse is OCCUPIED.
- **Speed Cola:** It's off the street. It stands against the wall beside the Herbalist's House, under a small roof of its own.

**The East Stables Yard**

- **The story in the yard:** The horses heard what was coming. They kicked their doors down and left the night before the bell rang.
- **Turnip:** He's been dead for 12 years. He came back for his silver shoes, which went into the bell. The farrier he once kicked is dead too, and is putting his shoes on for him.
- **Hay wagon:** There's nobody in it. Ignore the boots.
- **Lord Slavomil's golden carriage:** It's packed and ready, with his portraits inside. There are no horses, so his servants pulled it until they ran off without their shoes.
- **Stables:** Thunder's door hangs by one hinge, and Butter went straight through hers.
- **The way out:** Somewhere behind the carriage is the hole they made in the castle wall.
- **The mule stayed:** A sign points to the Brewhouse, where Mule Kick is.
- **The other houses:** A bale on a hoist, two unused saddles, and a cat who works nights at the hayloft. Horse armour for sale at the armory, never worn. The farrier has no silver left, and no days without a kick.
- **Around the edge:** The stable boys' beds, a water trough, a heap that's free to take, and the geese who got out of their crate in the South Gate Yard.
- **Two things to run around:** You can run around Turnip's pen, around the wagon, or around both. The loop is 240 wide at its narrowest.
- **Light:** Three new torches, a fire, and a lantern in the dark corners.
- **BO3 map:** 24,725 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths still reach every area, house, stair, and spawn point. Not playtested yet.

## 0.22.2: Lower ledges, and an arch by Juggernog

*1 January 2027, 2:26 PM*

- **Ledges:** Every ledge you can shoot over is now two blocks high instead of three, so you can shoot down at zombies below. That's the gallery over the hall, the stairs, the balcony, the covered walks, the Wall Walk, the rooftop, the tower tops, the bell tower, and the window over the main gate. You still can't climb over them.
- **Juggernog's room:** The wall goes all the way across now, with a stone arch like the others in the castle. The roof beams rest on it, and the floorboards no longer show above the deer heads. The matching room in the west wing got the same.
- **Beams:** Every other beam end in the castle was checked too. The four corner towers each got a heavy beam across the way in, upstairs and down, so the beams there don't stop in the air. The joists that stuck out over the two stairs are cut back.

## 0.22.1: 10,000 points to start with, for testing

*1 January 2027, 1:38 PM*

- **Points:** Everybody starts with 10,000 points instead of 500, so it's quick to open doors and look around. This is only for testing, and it goes back to 500 before 1.0.
- **BO3 map:** The castle is the same as in 0.22.

## 0.22: The South Gate Yard, and the queue to get out

*1 January 2027, 1:31 PM*

- **The story in the yard:** When the bell rang and the dead came up, everybody ran for the gate at once. Matous the toll-keeper has been dead for years. He opened his booth anyway, and he wanted his money.
- **Statue:** Lord Slavomil stands in stone in the middle of the yard, twice as big as he was, holding up a golden bell. Somebody tied pillows over his ears and hung a sign around his neck. Behind him, people have put out silver for the dead and asked them to take it back.
- **Crashed cart:** One cart took the corner too fast and hit the statue. There are cabbages everywhere.
- **Toll booth:** Matous sits inside with his hand out, beside the keys to every gate. His price board shows what the doors in this yard really cost.
- **Taken for toll:** Nobody had that much money, so he took their chests, chairs, rugs, wardrobes, and one wooden leg.
- **The queue:** Two loaded carts still wait by the gate, with beds, chests, barrels, and a cradle.
- **Market stalls:** One sells little bells, with no refunds. Dorota's sells meat pies, and you shouldn't ask.
- **Guards:** Straw dummies and a swinging target to train on, spears and shields, a fire basket, and a game of dice nobody finished.
- **Pillory:** For the man who said the bell was loud.
- **By the castle:** Two long banners beside the big arch, and a notice board. They need a new bell ringer.
- **Paths:** The cobblestones now curve around the statue.
- **A tighter loop:** You now run around the statue and the cart. It's about 190 wide at its narrowest. The yard used to be wide open.
- **BO3 map:** 20,684 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths still reach every area, house, stair, and spawn point. Not playtested yet.

## 0.21: The top of the castle, and the feast nobody finished

*1 January 2027, 1:18 PM*

- **The story on the roof:** Lord Slavomil held a feast for the bell's first ringing. It's still laid out, and around it stands everything people tried afterwards to make the bell stop.
- **The feast:** His chair stands under a red cloth roof at the north end, with a speech, his picture on an easel, and two long tables of food. A red carpet runs there from the bell tower. One bench went over when everybody ran.
- **Flags and banners:** Strings of little flags run from the bell tower to the corners of the castle, and banners hang under its gallery.
- **The bell:** The clapper is really gone now, and there's an empty hook. In 0.20 it hung in the smithy, but I'd left one in the bell too. There are mattresses and pillows under the bell, ropes holding it, a saw stuck in its beam, and its own rope has been cut.
- **Great crossbow:** In the east wing, as big as a cart and pointed at the bell. Six bolts are stuck in the tower and its roof. None of them hit.
- **Crane:** The wheel that two men walked in to lift the bell. It broke when they tried to take the bell down.
- **Beacon:** In the west wing, still burning, beside a bed sheet that says HELP.
- **Tower tops:** The bell ringer's bed, a pigeon loft, the roofers' workshop, the night watch's camp, a pot of hot pitch over the gate, and the musicians' drums and trumpets.
- **Around the edge:** Straw targets by Deadshot (somebody hung the lord's picture on one), stones and arrows for the walls, and the washing by the east stairs.
- **A count on the wall:** On the west side of the bell tower, somebody kept count of the rings.
- **Room to fight:** The rooftop loop is about 315 wide at its narrowest (it was about 335), and the ways to the stairs, towers, and perk are as wide as before.
- **BO3 map:** 18,917 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths still reach every area, house, stair, and spawn point. Not playtested yet.

## 0.20: The Forge, where the bell was cast

*1 January 2027, 12:38 PM*

- **The story in the yard:** Zdislava the bell founder cast the great bell here. She knows what it does, and nobody listened.
- **Bell furnace:** A stone furnace as tall as a house stands in the middle of the yard. Nobody has fed it for weeks, and it's still burning.
- **Casting pit:** A real hole in the ground with the clay core at the bottom. The outer mould still hangs over it from a timber frame.
- **Smithy:** Open at the front and the side, so you can run through it. It has a hearth, bellows, an anvil, a grindstone, and tools on the walls.
- **The bell's clapper:** It hangs in the smithy. She took it out, and the bell still rings.
- **Her notes:** A board on the north wall with her drawing of the bell, notes to everybody, and a warning on a bed sheet. Her desk and a row of small bells stand in front.
- **Mill:** Now it has a waterwheel, standing still in its trough, with the water shut off. There are millstones, sacks, a hoist, and a sign on the door.
- **Clay shed:** A bell shape on a turntable, bars of metal, and a crate of grave goods from the Crypt.
- **By the gate:** Barrels of pitch.
- **A tighter loop:** You now run around the furnace and the pit. It's about 140 wide at its narrowest, the same as the hall's loop. The yard used to be wide open.
- **Moved:** Double Tap stands between the waterwheel and the smithy, and the cobblestone paths curve around the pit.
- **Loop check:** It measures at an angle too now, so a slanted lane can't look wider than it is.
- **BO3 map:** 17,241 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths still reach every area, house, stair, and spawn point. Not playtested yet.

## 0.19: The Crypt is furnished

*1 January 2027, 12:07 PM*

- **The story under the castle:** When the silver ran out, the bell founder was ordered to melt down what the dead were buried with. Now you can see where it happened.
- **Vault:** Stone ribs arch from pillar to pillar under the ceiling, with two new pillars to carry them.
- **Bell furnace:** Pack-a-Punch stands under a great stone hood, beside a small furnace that's still burning, its bellows, a heap of charcoal, and a crate of grave goods waiting to go in.
- **The lords' tombs:** Five along the west wall. One has been robbed, and the dead toll-keeper has broken out of his. His toll box is still open for business.
- **Lord Slavomil's own tomb:** The biggest one down here, under a red and gold roof. He isn't dead yet, and the carver isn't finished.
- **Sorting table:** Scales, goblets, a small crown, and the list of what was taken. Somebody kept count on the wall.
- **Dance of the Dead:** A wall painting of skeletons dancing with the lord, the lady, the monk, and the cook.
- **Bones:** A wall and a heap of them by the Bone Tunnel, a wheel of candles trimmed with skulls, and shelves of the dead behind the stairs. Some of the shelves are empty.
- **Gravedigger's corner:** Coffins, a workbench, his tools, and somebody waiting under a shroud.
- **In the floor:** 16 grave slabs, and one grave that has come open from below.
- **Room to fight:** The loop is as wide as before, and the barrels and crates in the middle are still there.
- **Moved:** The torch in the middle of the north wall is now two, one on each side of the lord's tomb.
- **BO3 map:** 16,501 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths still reach every area, house, stair, and spawn point. Not playtested yet.

## 0.18: The gallery is furnished

*1 January 2027, 11:35 AM*

- **Lord Slavomil's own floor:** The open floor above the Great Chapel Hall is now where the lord of the castle lived. Carved screens and bookcases divide it into rooms, and a red runner goes all the way around the middle.
- **Bedchamber:** A four-poster bed, a fireplace, a window seat, and his supper, still on the floor outside.
- **Library:** Tall bookcases with a ladder, a reading table, and books on the floor.
- **Solar (the lady's sitting room):** A loom with a tapestry of the bell that stops halfway up, a spinning wheel, a harp, and a cradle.
- **Council table:** The whole valley in miniature, with a flag on every village that ought to hear the bell.
- **8 small rooms in the towers and wings:** A bath, a star room, the children's room, a games room, a wardrobe, the watchmen's room, an armoury, and a trophy room around Juggernog.
- **Portraits:** The lord was a vain man, so his face hangs everywhere, even by the bath. The dead have crossed out a few.
- **Windows:** Leaded panes and curtains in the main rooms.
- **Hanging up:** Four tapestries over the stairs, and candle wheels in most of the rooms.
- **Room to fight:** The loop around the open middle is as wide as before, and the bedchamber and library both lead out to the balcony.
- **Moved:** Two zombie spawn points, out of the way of the furniture. The plain banquet table is gone.
- **BO3 map:** 14,885 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths still reach every area, house, stair, and spawn point. Not playtested yet.

## 0.17: The Great Chapel Hall is furnished

*1 January 2027, 9:01 AM*

- **Chapel:** A long red carpet runs from the south door to the altar, between two columns of carved benches. One has been knocked over. Behind the altar stands a painted altarpiece with the bell of Zvonov in the middle.
- **Overhead:** Two great wheels of candles hang on chains in the middle of the hall, and red and green banners hang from the gallery.
- **Feast hall:** A big fireplace with a burning fire, a high table with a meal nobody finished, the lord's chair, a tapestry of the castle, and a cupboard full of brass and silver.
- **Six small rooms around the hall:** A guard room with a dice game, a cloak room, a scribe's study, a pantry, a room for the priest's robes, and the bell founder's corner.
- **Clues to the story:** The bell founder's corner has the clay mould of the bell, his small trial bells, a few bars of silver, and a crate of things taken from graves. By the Crypt stairs, somebody has pushed the lid off the old lord's tomb.
- **Room to fight:** The benches have a wide lane all the way around them, so you can still lead zombies in a circle.
- **Moved:** The hall's north-west torches, to make room for the tapestry, and a new torch in the pantry and the priest's room.
- **BO3 map:** 13,117 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths still reach every area, house, stair, and spawn point. Not playtested yet.

## 0.16: A bell tower to climb, a round Crypt tower, covered walks, and a bigger village

*1 January 2027, 2:57 AM*

- **Bell tower:** The bell hangs in the same place, but now in a real eight-sided tower you can go into. Two stone stairs wind up inside it without ever meeting, so zombies can come from both ways. At the top: an open room with arches around the bell, and a wooden gallery all the way around the outside, under a steep shingled roof.
- **Charnel Tower:** A smooth, round, limewashed tower in the North Abbey Yard is the outside way into the Crypt. Stairs wind down inside it to the Bone Tunnel, which has shelves of skulls and torches, and comes out in the Crypt. Another stair curves up around the outside of the tower.
- **Two covered walks:** Roofed wooden walkways on posts, from the castle's balcony to the wall walk, on the west and east sides of the North Abbey Yard (Doors 27 and 28, 1,000 points each). Two horse stalls stand under the east one.
- **More tight stairs, for choke points:** The one around the Charnel Tower (Door 26) and one in the Forge's corner, up to the wall walk (Door 29). 1,000 points each.
- **New ground:** The yards and the Village are dirt with smooth, curved cobblestone paths, so the ground no longer looks like the walls.
- **Stairs to the wall walk:** The walls beside them are low now. They slope along with the steps, 2 ft above them.
- **Bigger Village:** An uneven outline instead of a rectangle, with 6 more buildings and lanes between them. Zombies tear open the boarded windows of two of them, the Potter's House and the Chandler's House, and climb out. A woodcutter's hut, a tithe barn, a shepherd's cottage, and a small chapel are for decoration.
- **Ditch and drawbridge:** The ditch is a real one now. It curves along the foot of the wall, with sloping earth banks, and rises to end at the village fence. The gap in front of the gate stays open until you buy the bridge, and the bridge comes down on a stone pier.
- **Moved:** The M8A7 hangs on the outside of the bell tower.
- **BO3 map:** 12,135 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths reach every area, house, stair, and spawn point. Not playtested yet.

## 0.15: The main gate, a drawbridge, a village, and houses to walk into

*1 January 2027, 12:44 AM*

- **Main gate and drawbridge:** A gatehouse in the south wall, with a drawbridge standing shut against it. Buy it (1,250 points, from either side) and it swings down over a ditch on its chains.
- **Village:** A new area outside the wall, with a well, a hay shed, a cart, and firewood, behind its own fence of pointed logs that joins the stone wall at both ends.
- **4 houses you can walk into (750 points each):** Two-leaf doors that swing open, lattice windows, and furniture.
  - **Bell Tavern** (Village): Stamin-Up, moved here from the wall walk. Bar, kegs, tables, fireplace.
  - **Weaver's Cottage** (Village): a new mystery box spot. Curtained bed, loom, chest, rugs.
  - **Brewhouse** (East Stables Yard): Mule Kick, moved indoors. Vats, kegs, fireplace.
  - **Herbalist's House** (West Herbary Yard): the West Yard mystery box, moved indoors. Drying herbs, shelves, a cot.
- **Tight stairs, for choke points:** One climbs from inside the gate passage to the wall walk (Door 18, moved there). A timber stair goes from the Village up over the wall (Door 21, 1,000 points). Together they make a loop: gate, village, over the wall, and back down.
- **Ceiling beams:** In the castle, they now run in one piece from wall to wall or onto a big beam, and always across the floorboards. The top floor's ceiling has beams too.
- **New roofs:** Steep wooden shingles that bend outward at the edge, with pale caps along the ridges, on the gatehouse, the well, and all 4 houses.
- **Outside the walls:** Grass fields and a forest, where there used to be nothing.
- **BO3 map:** 8,808 brushes, 0 problems. Compile, Light, and Link finished with no errors, and the zombies' paths reach every area, house, and spawn point. Not playtested yet.

## 0.14: Torches on the walls, and steady light

*31 December 2026, 11:20 PM*

- **Torches:** 136 of them on the walls of the castle, the Crypt, the balcony, and beside the gates. Each is a wooden torch wrapped in burnt cloth, held by a forged iron bracket, with a flame, sparks, and light that flickers and casts shadows.
- **Light that stays steady:** Two spots side by side could look like night and day. The picture was allowed to brighten or darken far too much by itself, and the lamps were so weak next to the sun that they did almost nothing. Both are fixed.
- **Every room has its own light:** Rooms used to get blue daylight from the open sky, even the Crypt. Now each one is lit by what's in it: warm inside, daylight outside.
- **Softer daylight:** The sun and sky are dimmer, so the torches show up in the daytime too.
- **BO3 map:** 7,198 brushes, 0 problems. Compile, Light, and Link finished with no errors. Not playtested yet.

## 0.13: Stone arches under the balcony, and a better Crypt entrance

*31 December 2026, 9:02 PM*

- **Balcony arches:** The balcony now stands on stone that runs from the railing down to the ground and covers the ends of the wood. There are 47 round arches around the castle, with a big one in front of each of the 4 castle doors. The wooden braces that used to hold the balcony up are gone.
- **Two kinds of corner filled in:** The balcony used to dip inward in front of the south door and at both north corners. Each has a flat front with arches now.
- **Crypt entrance inside the castle:** Moved 48 units east, so its walls line up with the walkway above it. It holds up that corner now, so the column beside it is gone.
- **Crypt gates:** Both gates sink into the ground when the power comes on. They used to slide up through the floor above.
- **Crypt clutter:** Barrels, crates, sacks, and candles stand where the two big stone cubes were.
- **Power switch:** Moved 52 units east along the same wall to make room for the arches. It's just inside them, with its light. The West Yard mystery box moved 48 units the same way.
- **BO3 map:** 7,198 brushes, 0 problems. Compile, Light, and Link finished with no errors. Not playtested yet.

## 0.12: New stone, timber houses, and no stray blocks

*31 December 2026, 8:22 PM*

- **Stray blocks gone:** The two mossy cubes, the wooden block in the South Yard, and two more like them (the hay wagon and the smithy) are removed. They were plain boxes standing in for props. The mossy blocks along the foot of the walls are plain castle stone now.
- **Power switch on a wall:** It's mounted flat on the Forge's north wall, just east of the Mill Arch, with a light on it. The slab it was half stuck to is gone.
- **New castle stone:** Darker weathered blocks on the ground floor, paler ones above, and rubble stone on the outer walls, instead of clean tan blocks. The Crypt has dark granite blocks. Floors, grass, and dirt are new too, and the gates are dark iron instead of nearly white.
- **Houses:** 22 of the 28 are timber now and 6 are stone. Each has a stone foot, oak framing, a door, shutters, and a roof with eaves. Some were blank before because their texture was almost a flat colour.
- **Roof tiles and wood grain** follow the shape they're on.
- **BO3 map:** 6,820 brushes, 0 problems. Compile, Light, and Link finished with no errors. Not playtested yet.

## 0.11.1: Ready to build in Black Ops III

*31 December 2026, 6:53 PM*

- **Battlements and cap stones fixed:** 188 of the worn stones had corners folded over themselves, and 5 of those had a broken side that could upset Compile. They're clean now, with slightly rounder tops.
- **Stricter check:** The map builder now refuses to write a map with broken or sliver-thin corners.
- **Build steps fixed:** The sky and player starts are in the main map file, which `to-game` doesn't copy. The steps in `docs/STATUS.md` now include it. Without it, the Crypt would sit outside the old 0.3 sky.
- **BO3 map:** 6,376 brushes, 0 problems. It's the first version since 0.3 built for the game: Compile, Light, and Link finished with no errors. Not playtested yet.

## 0.11: Timber framing under the planks

*31 December 2026, 4:28 PM*

- **The balcony is held up now:** It's framed like a medieval jettied gallery. Joists stick out of the wall under the planks, a long beam runs beneath them around the whole castle, and curved braces carry it back to wall posts standing on stone corbels. The braces stay clear of the gates.
- **Indoors too:** Joists run under the floor 2 gallery, wings, towers, and apse, with heavy beams around the open atrium and across the wide openings.
- **Game map:** The underside and edge of floor 2 are planks now. They were stone before.
- **BO3 map source:** 6,376 brushes, 0 problems. The timbers are walk-through, so they can't snag anyone. Not compiled yet.

## 0.10: Round arches and iron gates

*31 December 2026, 4:11 PM*

- **Round arches everywhere:** Every doorway, balcony archway, tower opening, and window in the castle and its walls is now a true half circle. Doorways have a ring of wedge-shaped stones with a keystone at the top.
- **Iron gates:** All 17 wooden doors are now iron gates with round bars, rusty bands, and a curved top that fits the arch. The 2 power gates to the Crypt have closer bars, more bands, and spiked feet, so you can tell them apart.
- **You can see through closed gates now,** into the next area.
- **BO3 map source:** 5,931 brushes, 0 problems. Prices, triggers, and how the gates open are the same as before. Not compiled yet.

## 0.9: Worn, rounded, weathered stone

*31 December 2026, 3:38 PM*

- **Softer shapes:** Round towers have 16 sides instead of 12. Corners on the wings, apse, and eight-sided towers are rounded off, the stone prows have blunt tips, and pillars are round with flared tops and bases. In the game map, the outer wall towers are now round instead of square.
- **Worn stonework:** Castle walls have a sloping foot. Battlements vary in height with worn tops, and some are broken. Loose cap stones sit along the yard walls, balcony posts have caps, and there's rubble at the foot of the walls.
- **Weathered surface (browser):** Stones are uneven with rounded edges, pits, and dark joints. Moss grows low down and in damp spots, with lichen patches, rain stains, and mossy roof slates.
- **Weathered surface (game map):** Damaged and mossy versions of the stock stone are mixed in, mossiest on the north and west sides.
- **BO3 map source:** 4,814 brushes, 0 problems. The added stonework is walk-through, so it can't snag players or zombies. Not compiled yet.

## 0.8: A castle with curves, and a balcony all the way around it

*31 December 2026, 2:38 PM*

- **Wrap-around balcony:** Floor 2 now has an outside balcony that follows the whole castle, in and out around every tower. It's 160 wide the whole way (new loop `L11`, 8,709 units) and you reach it through 6 archways. You can shoot over the railing but can't jump off, so nobody skips a door.
- **New castle shape:** The plain rectangle is gone. There's a south gatehouse with two round towers, two round and two eight-sided corner towers, a curved chapel apse at the north end, many-sided east and west wings, and two pointed stone prows. Every room is walk-in on floors 1, 2, and 3.
- **Tower tops:** All 6 towers rise above the roof with open arches to look out of. Arched windows, stone brackets under the balcony, and small spires on the corners.
- **Moved to fit:** Doors 2, 3, and 4 are now at the ends of the wings and the apse. Juggernog is in the floor 2 East Wing. The east and west Mystery Boxes and four wall guns moved a little.
- **Browser castle:** Works on phones now (drag to walk and look), has a spin-around view from above (`V`), and `B` jumps to the balcony. Zombies can chase you on every floor, where before they only knew the top one.
- **BO3 map source:** 3,176 brushes, 0 problems. Not compiled in the Mod Tools yet.

## 0.7: Holy Roman Great Chapel Hall, open atrium balcony & underground Crypt basement

*31 December 2026, 12:50 PM*

- **Underground Crypt Basement (`crypt_zone`, B1 `Z = -128`):** Moved the entire Crypt **directly beneath the central castle** (`1,536 × 1,152` vaulted stone cellar at `Z = -128`) housing **`Pack-a-Punch`**, two massive vault piers, twin royal sarcophagi, and a full `3,328u` underground training loop (`L10`, narrowest `224`). Reached by **two power-locked cellar staircases** (`Door 12` from `North Abbey Yard`, `Door 13` from right beside the High Altar inside `Great Chapel Hall F1`).
- **Wide-Open Holy Roman Great Chapel Hall (`start_zone`, F1 `Z = 64`):** Removed the center pillar obstruction from Floors 1 & 2 to open a sweeping double-height Romanesque cathedral nave (`L1` narrowest `416`) with 4 side colonnade piers (`X = ±352`), a stepped **High Chapel Altar** with crimson cloth & golden cross at the north apse, player spawn inside at `(0, -352, 64)`, and **twin grand staircases hugging BOTH the West (`X = -736..-544`) and East (`X = 544..736`) walls** rising to Floor 2.
- **Open Wrap-Around Triforium Balcony (`keep_f2_zone`, F2 `Z = 256`):** Carved a massive **`640 × 512` open central Atrium well** (`X = -320..320, Y = -224..288`) out of Floor 2 ringed by stone balustrades + transparent clip rails so players can look and shoot straight down into the Great Chapel Hall below, with twin side-wall staircases rising to **Belfry Crown (`F3`, `Z = 448`)**, 6 castle turrets (`Z = 824 / 672`), and the **`Z = 960` Bell Tower Spire**.
- **Full Fortress & Engine Upgrade:** Expanded `North Abbey Yard` across the full north/NW bailey (`Door 15` connecting `West Herbary ↔ North Abbey`), kept all **14 inner-wall + 14 outer-wall buildings (28 total)**, Power Switch outside in `SW Forge & Mill`, 360° Wall Walk (`Z = 208`), and zero free-standing walls. Updated `tools/walk.html` for full negative-Z collision & zombie pathfinding (`Z = -128` Crypt pit carved out of terrain), `usermap/scripts/zm/zm_zvonov.gsc` (**19 doors**), `map/prefabs/blocks.map` (**1,145 brushes, 0 problems**), and `map/zm_zvonov.map` (deepened skybox to `Z = -256..1568`).

## 0.6: Grand 3-story central castle, spawn inside & inner/outer wall villages

*31 December 2026, 12:20 PM*

- **Grand 3-Story Central Castle Keep (`1,536 × 1,152`):** Cleared the old middle clutter and built a true **three-story medieval stone castle** dead-center at `(0, 64)` with 4 towering cylindrical corner turrets (`Z=824`), 2 flanking South Barbican entrance towers (`Z=672`), panoramic 2nd-floor gothic gallery windows, crenellated 3rd-floor battlements, and a soaring **Bell Tower Spire peaking at `Z=960`**.
  - **Floor 1 — `Castle Hall (F1)` (`start_zone`, `Z=64`):** **Player spawn is now INSIDE the castle!** Includes `Quick Revive`, vaulted stone nave pillars, 4 buyable castle exit gates (`Doors 1–4`, S/E/W/N) leading outside, and 2 grand interior staircases (`Doors 5–6`) rising to Floor 2.
  - **Floor 2 — `Royal Gallery (F2)` (`keep_f2_zone`, `Z=256`):** Timber-floored second story with `Juggernog`, Mystery Box, Royal Banquet Table, open lookout windows, and 2 offset grand staircases (`Doors 7–8`) rising to Floor 3.
  - **Floor 3 — `Belfry Crown (F3)` (`keep_f3_zone`, `Z=448`):** Open-air rooftop battlement loop around the covered slate Belfry Pavilion & Bell Tower spire, with `Deadshot`, Mystery Box, and 360° sightlines over the entire fortress.
- **Spawn inside → buy outside to Power:** Players start inside `Castle Hall (F1)` and buy doors out into the surrounding **Castle Bailey** yards (`South Gate Yard`, `East Stables Yard`, `West Herbary Yard`, `North Cloister Yard`) to reach the **Waterwheel Power Switch** outside in **`SW Forge & Mill`** (2 doors out from spawn), which unlocks the power-gated **`NW Crypt Vault` (`Pack-a-Punch`)**.
- **14 Inner-Wall + 14 Outer-Wall Village Buildings (28 total):** Kept all 14 exterior buildings clinging around `OVAL_OUT` and scattered **14 matching medieval buildings inside `OVAL_IN`** (*Master's Stables Barn*, *Hayloft & Tack Shed*, *East Armory & Fletcher*, *Farrier's Shoeing Shed*, *Brewmaster's Tavern*, *Coach & Carriage House*, *Abbey Cloister Chapel*, *Monks' Scriptorium*, *Crypt Reliquary Shrine*, *Bell-Keeper's Mausoleum*, *Royal Blacksmith Foundry*, *Waterwheel Millhouse*, *Smelter & Coal Shed*, and *Garrison Guardhouse*) with solid BO3 collision and pitched roofs.
- **Zero free-standing walls & upgraded 3D engine:** Every radial bailey divider connects flush from the central castle corners to `OVAL_IN` with overhead stone archways. Upgraded `tools/layout.py` to 3D multi-layer flood-fill checks, updated `tools/scene.py` and `tools/walk.html` (Z-aware floor jumps & zone HUD), updated `usermap/scripts/zm/zm_zvonov.gsc` (18 doors), and generated `map/prefabs/blocks.map` (**1,087 brushes, 0 problems**).

## 0.5: Expanded concentric fortress, connected archways & exterior village

*31 December 2026, 11:55 AM*

- **Expanded concentric outer walls (`+256` on every radius):** Grew the castle to a **`4,576 × 4,000`** outer double-oval footprint (`OVAL_IN` → `OVAL_OUT`, 8 outer bastion towers) for generous breathing room in every zone and along the back-side `Inner Bailey` ring (`R`, `10,172u`, narrowest `144`) and `360° Wall Walk` (`L8`, `12,649u`, narrowest `160`).
- **Higher connectivity (19 doors, 12 stairs):** Added **Door 17** (power-locked West Crypt Gatehouse connecting Crypt ↔ Wall Walk so all **4 cardinal directions N/E/S/W** now connect to the 360° Wall Walk), **Door 18** (direct South Gatehouse passage linking Toll Yard ↔ Forge, turning Toll Yard into a 4-way central hub), and **Door 19** (indoor nave archway linking Chapel ↔ Great Hall directly).
- **Zero free-standing walls:** Connected all interior keep partitions into continuous masonry perimeters with **overhead stone archways** (`kind="arch"`) spanning every open portal, overhead stone archways over all 19 doorways, and dark oak overhead timber beams tying the Stables drive-through barn walls together at both ends.
- **14 creative medieval exterior buildings:** Scattered 14 unique wall-hugging half-timber, stone, moss-stone, dark-stone, and wood outbuildings around `OVAL_OUT` between the 8 bastion towers (*Cooper's Barrel Shed*, *Lord's Granary*, *North Barbican Watch*, *Pilgrim's Shrine*, *Gravedigger's Cottage*, *Mortuary Ossuary*, *Bell-Founder's Shed*, *Alchemist's Hut*, *Tanner's Smokehouse*, *Miller's Sluice House*, *King's Toll Barbican*, *Charcoal Burner's Shed*, *Wheelwright's Workshop*, and *Guard's Dovecote Annex*) with lean, gable, and hip slate/shingle roofs, chimneys, and glowing windows.
- Updated `docs/castle-map.svg`, `docs/LAYOUT.md`, `docs/castle-3d.html` (`node --check` passed), `map/prefabs/blocks.map` (**949 brushes, 0 problems**), `map/zm_zvonov.map` (expanded sealed skybox & volumes), and `usermap/scripts/zm/zm_zvonov.gsc` (Doors 17–19 wired).

## 0.4: Concentric double wall, inner ring & expanded rooftops

*31 December 2026, 11:27 AM*

- Added a **second exterior oval stone curtain wall** outside the tall inner castle walls (`4,064 × 3,488` outer footprint, 8 perimeter bastion towers moved outward), creating a **full 360° narrow elevated battlement walkway** (`Wall Walk`, `Z 208`, `~160` wide) sandwiched between the two walls with 3 cardinal stone gatehouses (North, East, South).
- Pulled the north keep buildings (`Chapel Nave` and `Great Hall`) slightly inward and opened **Door 14** & **Door 15** to create a full walkable **Inner Bailey Ring** (`R`, `9,898` units long) running behind the buildings inside the tall castle walls.
- Added **10 roofed indoor areas** with pitched medieval slate and timber-shingle rooftops (Great Hall North & East, Chapel Nave with ridge cross, Chapel West Cloister, Crypt Mausoleum roof + vault ribs, Stables Barn & Coach House, Forge Foundry Hall + tall chimney, Herbary Pavilion, and Toll Yard South Gatehouse).
- Upgraded `docs/castle-3d.html` with exact polygonal collision around the curved 360° Wall Walk, double-ring minimap, 12 indoor lighting volumes, 16 doors, 10 stairs, and 44 zombie spawns. Updated `map/prefabs/blocks.map` (794 brushes, 0 problems), `map/zm_zvonov.map`, and `usermap/scripts/zm/zm_zvonov.gsc` (ready for PC build).

## 0.3: Oval stone castle

*30 December 2026, 11:01 PM*

- Reshaped the outer castle curtain wall into a **24-segment oval ring** (`3,648 × 3,072` overall, centered on the courtyard and Bell Tower) with 8 round perimeter bastion towers and curved outer battlements (`Wall Walk`).
- Switched all brick walls to pure weathered medieval **stone** (`t7_rock_wall_grouted`, `t7_cai_stone_block_wall_01`, `t7_cai_stone_block_wall_01_dam`, `t7_stone_moss_lichen`, and `t7_stone_granite_cracked_dark`), keeping cobblestone courtyards, worn flagstones, and slate roofs.
- Updated `docs/castle-3d.html`, `docs/castle-map.svg`, and `docs/LAYOUT.md` to render the oval castle perimeter, clipped floor polygons, and stone palette.

## 0.2: Centered courtyard, narrow battlements, aged brick

*30 December 2026, 10:45 PM*

- Moved the courtyard (`Toll Yard` + `Upper Ward` + `Bell Tower`) dead-center in the castle at `X = 0`, surrounded on all four sides by the keep wings (`Chapel` and `Great Hall`), `Herb Garden`, `Crypt`, `Dry Ditch`, `Forge`, `Stables`, and `Wall Walk`.
- Narrowed the outer battlements (`Wall Walk`) from `576` wide down to `256` wide (`368` at the turret bastion) and opened the inner west parapet so you can overlook the entire central courtyard and Bell Tower.
- Upgraded BO3 masonry to older, more weathered stock medieval textures: irregular worn old brick (`t7_brick_irregular_worn_02`), earthy heavy-grout brown brick (`t7_brick_worn_heavy_grout_brown`), rough grouted stone (`t7_rock_wall_grouted`), mossy rock/brick (`t7_brick_rock_wall_moss_01`), cobblestone courtyards (`t7_stone_cobblestone_01`), worn flagstones (`t7_stone_flagstone_floor`), and slate roof tiles (`t7_stone_slate_roof_tile_01`).

## 0.1: First playable castle

*30 December 2026, 10:26 PM*

The first playable version of Castle Zvonov, both in your web browser and as a greybox map in Black Ops III.

- **Walkable 3D browser castle (`docs/castle-3d.html`):** All 10 castle areas (`Toll Yard`, `Stables`, `Herb Garden`, `Forge`, `Dry Ditch`, `Upper Ward`, `Great Hall`, `Wall Walk`, `Chapel`, and `Crypt`), 13 doors, 8 staircases, corner bastion towers, the Bell Tower spire, zombies, an X/Y/Z coordinate readout, and number-key area jumps (`1`–`9`, `0`).
- **Playable Black Ops III greybox (`Castle Zvonov 0.1`):** The full 10-area layout in plain stock materials with 11 buyable doors, 2 power-locked iron portcullis gates into the Crypt, 8 smooth staircases, 40 zombie spawns, 7 perk machines, 5 mystery box spots, Pack-a-Punch, 6 wall guns, and a temporary power switch in the Forge.
