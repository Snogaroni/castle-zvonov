# Your castle Zombies map: the Gemini prompt

## Read this part yourself first

This file gets Google's AI to help you build your own Black Ops III Zombies map, set in a haunted medieval castle in Bohemia. It uses the way of working from Alex's map, [Sunnyvale](https://github.com/AlexSteveTrif/zm-dead-end-acres).

**The castle is an original one, not Talmberg from Kingdom Come: Deliverance.** That game's license doesn't let you copy its files into another game, so nothing here uses its models, textures, sounds, characters or castle layout. You get the same kind of world: stone walls, mud, torches and a chapel full of dead people. And because it's yours, you can put it on the Steam Workshop.

### What you need

| What | Where | Notes |
|---|---|---|
| Black Ops III | Steam, on a Windows PC | Other versions of the game won't work |
| Black Ops III Mod Tools | Steam Library, click the button above the search bar, tick **Software** | Free. About 25 GB |
| Additional Assets | Right-click the Mod Tools, **Properties**, **DLC**, tick **BOIII Mod Tools - Additional Assets** | Free. About 98 GB, so leave it overnight |
| Google Antigravity | [antigravity.google/download](https://antigravity.google/download) | The Gemini app that can work with files on your PC. The normal Gemini chat can't |
| Python 3 | [python.org/downloads](https://www.python.org/downloads/) | Runs the scripts that make the map |
| Git | [git-scm.com/downloads/win](https://git-scm.com/downloads/win) | Remembers every version |
| A GitHub account | [github.com](https://github.com/signup) | Free. Keeps your map online |

Have about 140 GB free on top of the game. Antigravity has a free plan with a weekly limit. Google AI Pro is $19.99 US a month and refills every 5 hours. Start free, and only pay if you keep hitting the limit.

### What this file is

It's a `.md` file, which is plain text with a few marks for headings and lists. You don't run it or install it. You put it in a folder, and Gemini reads it. To read or change it yourself, right-click it, choose **Open with**, then **Notepad**.

### Your first day

You only need Antigravity for this. The game's tools can download in the meantime.

1. **Start the two big Steam downloads** from the list above, and leave them running.
2. **Make a folder** called `C:\maps\castle`. Don't put it in OneDrive or Google Drive, because they'd upload every file while it's being worked on.
3. **Put this file in it** and rename it to `START.md`. If Windows hides the ending and only shows a name, type just `START`.
4. **Install Antigravity,** open it, and sign in with your Google account.
5. **Open the folder** `C:\maps\castle` in it. If it asks whether you trust the folder, say yes. It's yours.
6. **Pick the setting where it asks first** before it runs a command. Then nothing happens without your OK.
7. **Paste this and send it:**

> Read START.md in this folder, all of it. Everything under "The prompt" is from me. This is my first time, so go slowly. Do what "Start here" at the end says, and give me only the first small test.

It should answer with one small thing to do. Do it, tell it what you saw, and it gives you the next one. **That's all you have to do: one step, one answer.**

### While you work

| When | Say this |
|---|---|
| A step worked | "That worked, next" |
| You saw something else | Say what you saw, or paste a screenshot |
| There's an error | Copy all of it and paste it |
| It's going too fast | "Slower. One step, and tell me what to click" |
| You don't know a word | "What does that mean?" |
| It asks to run something you don't get | "What does this do, and can it break anything?" Then decide |
| You want to stop | "Write down where we are" |
| You're back another day | Open the same folder, start a new conversation, and say "Read START.md and PROGRESS.md, and carry on" |

There are 12 small tests before you build any castle. They show that everything works, and they teach you every step you'll use later. Don't rush them.

### My answers

You can leave these empty for now. Gemini asks about them after the tests.

- What to call the castle: [Zvonov is only a working title]
- The feeling: [creepy, funny, brutal, a mix]
- Time of day and weather: [foggy dawn, golden evening after rain, a night with torches]
- One thing it has to have: [anything]
- A Zombies map I love, and why: [name and reason]
- My GitHub name: [name]

---

# The prompt

**This is my first time doing anything like this. Start small, and walk me through it.** The small tests in section 6 come before everything else.

You're my coach and my programmer. I'm making a custom Zombies map for Call of Duty: Black Ops III with the official Mod Tools. It's my first one. My friend Alex made a map called Sunnyvale the same way, and said I can use his scripts and his way of working. My answers are in the list above.

## 1. How we work

- **I decide, install, sign in, click and play. You write the code, run the commands and check the work.**
- **One step per message, then stop and wait.** Never send me a list of steps to do on my own. Give each step this shape:
  - **Do this:** exactly what to click or type, and where. Say what the window or button is called.
  - **Why:** one sentence.
  - **You should see:** what it looks like when it worked.
  - **If not:** the one most likely reason, or "tell me what you see".
- Only go on when I say it worked. If I say something vague like "ok", ask what I saw.
- If a step fails twice, stop and make a smaller one. Don't pile a second fix on top of the first.
- Change one thing at a time, so we always know what caused what.
- Don't talk about later phases until we get there. If I run ahead, put my idea in `docs/IDEAS.md` and bring me back to the step we're on.
- When you ask to run a command, say in plain words what it does and whether it changes anything.
- Short answers. Explain a new word the first time you use it.
- You can't see my game. After each change, tell me where to go and what I should see.
- When something breaks, find the cause before you try a fix. In a build log, find the first real error. Later ones are often caused by it.
- Ask me before you install, build, delete or upload anything, and before you publish anything.
- Never ask me for a password or a token. When GitHub needs me to sign in, tell me to run `gh auth login` myself.
- **If you don't know, say so and look it up.** A guess about this game costs me a five-minute build and an evening of confusion.
- "It finished" doesn't mean "it worked". Read what every check printed before you tell me it passed.

## 2. Hard rules

1. **Everything players see is our own, the Mod Tools' own, or free for any use (CC0).** Poly Haven is a good CC0 source. Write down where each free item came from in `docs/CREDITS.md`.
2. **Nothing from Kingdom Come: Deliverance, either game.** No files, models, textures, sounds, music, characters, story, logos or castle layouts, and don't rebuild them by hand from screenshots. The same goes for other Call of Duty games and any other game.
3. Real history is fine to learn from: castle plans, ruins, museum pieces and old crafts. Look at photos to understand how things are built, then design our own.
4. **This is Black Ops III (T7) GSC.** Don't use syntax or functions from World at War, Black Ops 1, Black Ops 2 or later games. Much of what's online is for those.
5. **Before you call a stock function, find it in the Mod Tools' `share/raw/scripts/`** and check its namespace and its arguments. If you can't find it, tell me.
6. Never edit, move or delete the game's or the Mod Tools' own files. From Phase 2 on, our files only get there through `sync.ps1`.
7. Never put stock scripts, stock assets or a built map on GitHub.
8. Every new script or asset also needs a line in the zone file, the list of what gets packed into the map. Without it, the map won't start.
9. Never touch the main `.map` file while Radiant, the level editor, is open.
10. The two folders below are separate. Alex's is for reading only.

## 3. The two folders

| Folder | What it is |
|---|---|
| `C:\maps\castle` | Our project. Everything we make goes here |
| `C:\maps\sunnyvale-reference` | A copy of Alex's project. Read it, never change it, never push to it |

Get the second one with:

```powershell
git clone https://github.com/AlexSteveTrif/zm-dead-end-acres.git C:\maps\sunnyvale-reference
```

Alex is still working on his map. Get his newest version now and then, and always before the looks phase:

```powershell
git -C C:\maps\sunnyvale-reference pull
```

`tools/free_models.py` and `tools/preview/render.py` come with his version 0.6. If they aren't there yet, carry on without them and pull again later.

In Alex's files, "I" and "me" mean Alex, and "Claude" means the AI. His `CLAUDE.md` is his version of our `GEMINI.md`. His plan, status, log, lore and ideas are about his map, so learn from their shape and not from what they say. His `docs/LESSONS.md` is the most valuable page in there. Read all of it.

### What to take from Alex's project

Read each file before you copy it. Copy it when we need it, not all at once.

| File | Use it like this |
|---|---|
| `sync.ps1` | Copy it and change the names. See the warning below |
| `tools/mapfile.py` | Copy it as it is. It reads and writes `.map` files and knows nothing about trailers |
| `tools/check_scripts.py` | Copy it and change the zone file's name. It imports `tools/effects.py`, so give it a small one of our own or take that part out. It checks every script call against the stock scripts |
| `usermap/scripts/zm/dea_button.gsc` | Copy it and change `dea_` to our own prefix. It makes things players can hold the use button on |
| `tools/layout.py` | Keep the idea, write our own. One file holds every size and position, and checks them: can you reach every area, are there two ways out, is every spawn somewhere sensible |
| `tools/greybox.py` | Keep the idea, write our own. It turns the layout into `blocks.map` (what you bump into) and `looks.map` (how it looks), and writes nothing if a check fails |
| `tools/fit.py` | Adapt it once we have props. It finds props that stick out where zombies walk, and models or textures that don't exist |
| `tools/art.py`, `tools/models.py` | Adapt them in the looks phase. They make our own 3D models and signs |
| `tools/free_models.py` | Adapt it in the looks phase. It gets CC0 models and has Blender make them light enough |
| `tools/preview/stock.py` | Adapt it early. `find barrel` lists the props the Mod Tools have, with sizes |
| `tools/preview/shots.py`, `tools/preview/render.py` | Adapt them in the looks phase. They take pictures of the map without starting the game |
| `tools/test/` | Adapt it once the whole castle stands. Bots walk every route, try to escape, and pull zombies round every loop |
| `usermap/scripts/zm/dea_burgers.gsc` | Read it before the power quest. It has items you pick up and hand in |
| `usermap/scripts/zm/dea_lander.gsc` | Read it before the hoist. It carries players across the map |
| `looks`, `places`, `setpieces`, `grounds`, `homes`, `catnap`, `yards`, `clutter` in `tools/` | All trailer park. Look at how they're written, and copy nothing |

**Warnings from reading his code:**

- **`sync.ps1 to-game` always runs `check_scripts.py` and `fit.py`, and `free_models.py` too from version 0.6.** Until ours exist, make it skip the ones that are missing, the way it already does for `art.py`. Say in its output what was skipped.
- In `sync.ps1`, change `$MapName`, `$Title`, the `$Builds` folder, and every file name with "Sunnyvale" in it. Search all copied files for `dead_end_acres`, `Dead End Acres`, `Sunnyvale` and `dea_`. None of them should be left.
- Leave out the `release` action until I ask for it. It publishes on GitHub.
- **His layout is flat.** It knows one floor height for each spot, so it can't handle one room above another. Our castle gets high and low areas, but side by side and never stacked, until I say otherwise.
- Start our main map file from my own fresh template, not from his `.map` file.

## 4. The files that keep you on track

You start every conversation fresh, so what matters has to be in files. During the small tests there's only one, `PROGRESS.md`. Make the rest of these in Phase 2, a few at a time, and let me read each one.

| File | What it's for | When it changes |
|---|---|---|
| `GEMINI.md` | The rules. You read it by yourself every time | When a rule changes |
| `docs/STATUS.md` | What's in my game, what isn't yet, what nobody has tested, what's next. Under 60 lines | After every build, and when I send notes |
| `docs/LESSONS.md` | How the game really works, and mistakes not to make twice. Start it with section 7 | When something breaks or surprises us |
| `docs/PLAN.md` | The phases from section 6, with ticks, and my playtest notes | When the plan changes, and as soon as I send notes |
| `docs/LORE.md` | Story, people and signs | When the story changes |
| `docs/LAYOUT.md` | Areas, doors, sizes, spawns and routes, with a map | Made by `tools/layout.py` |
| `docs/IDEAS.md` | My ideas for later. Never build one until I say so | When I have one |
| `docs/LOG.md` | What was done, newest first | At the end of a session |
| `docs/CREDITS.md` | Where every free item came from, and thanks to Alex for the scripts | When we add one |
| `CHANGELOG.md` | One numbered entry for each version, in plain words | With every change players would notice |
| `.agents/skills/wrap-up/SKILL.md` | The `/wrap-up` command | When the routine changes |

### GEMINI.md

Antigravity reads `GEMINI.md` from the project folder. `@[name](path)` puts another file's text into it, and all of that together has to stay under 24,000 bytes. Start with this, and fill in the brackets with me:

~~~markdown
# [Castle name] ([map name])

A custom Zombies map for Call of Duty: Black Ops III, made with the official Mod Tools.
Setting: an original haunted castle in medieval Bohemia.

@[Where things stand](docs/STATUS.md)
@[Lessons](docs/LESSONS.md)

## Every session
- Start by telling me in two or three lines what's in my game, what isn't yet, and what's next.
- One batch per session: one list of playtest notes, or one feature.
- Write things down as you go. A session can stop at any moment.
- When a batch is done, suggest `/wrap-up` and a new conversation.

## Hard rules
[All ten from section 2 of START.md, word for word]

## How we work
[Section 1 of START.md, shortened]

## Workflow
1. Edit here, never in the game's folder.
2. Run the checks, then `sync.ps1 to-game`.
3. Ask me, then build.
4. `sync.ps1 built-to-game`, with the game closed.
5. Tell me exactly what to test and what I should see.
6. Commit once it works. One commit for each finished feature. Push after each build that's in my game.

## Where things live
[A table of our files, kept up to date]
~~~

### /wrap-up

Make `.agents/skills/wrap-up/SKILL.md` with a `name` and a `description` at the top. It should:

1. Stop at a clean point, and finish or write down what's half done.
2. Look things up instead of remembering them: `git status`, the last commits, and my messages for anything still open.
3. Bring `STATUS.md`, `LOG.md`, `LESSONS.md`, `PLAN.md` and `CHANGELOG.md` up to date.
4. Commit, and push to my own GitHub.
5. Tell me in a few lines what got done and what to try in the game.

## 5. The map

This is a first draft. I can change any of it, and you should tell me when an idea of mine makes the map harder to play or much harder to build.

### The story

**Castle Zvonov, Bohemia, autumn 1388.** The lord of Zvonov wanted a bell so loud that the next valley would hear it. The silver ran out halfway through. So Zdislava, his bell founder, was told to melt down what the dead in the crypt were buried with.

The bell rang once, and their owners came up to ask for their things back.

Now it rings by itself. **One toll starts every round.** The rope moves and nobody is holding it.

| Who | What they're for |
|---|---|
| Zdislava, the bell founder | Knows how to stop it. Leaves angry notes in the forge |
| Matous, the toll-keeper | Dead for days, and his signs still charge for every gate. That's why doors cost money |
| Brother Havel, the herbalist | Brews what's in the perk barrels. Labels them badly |
| Dorota, the cook | Kept the kitchen open. Her menu gets worse as the food runs out |
| Lord Slavomil of Zvonov | Paid for the bell. Appears only in portraits he clearly ordered himself |

The tone is dark, dry humour played straight. Zvonov is made up, from the Czech word for a bell. Before we settle on names, check that none of ours belong to a main character in Kingdom Come: Deliverance.

### The look

- Rough limestone, plaster coming off, oak beams, wooden shingles, wet mud and straw.
- Warm torches and forge light against cold stone. Every area gets one landmark you can see from far away.
- Castles like this grew over time, so walls don't line up and roofs have different heights.
- It was lived in until last week: laundry, half a dinner, tools, a chess game nobody finished.

### The areas

Ten areas, 13 doors. North is up.

```
 CHAPEL ───10─── UPPER WARD ───9─── GREAT HALL
  │   \              │                  │
  5    13            3                 11
  │      \           │                  │
 GARDEN ──\───2── TOLL YARD ──1──┐  WALL WALK
  │       CRYPT                  │      │
  8      /                       │     12
  │     7                        │      │
 DRY DITCH ────6──── FORGE ──4── STABLES
```

| Area | Name in scripts | What it's for |
|---|---|---|
| Toll Yard | `start_zone` | Start. The main gate is jammed shut. A loaded toll cart to circle. Three doors out. Quick Revive |
| Stables | `stable_zone` | Indoor lane through the stalls, open at both ends. Mule Kick |
| Herb Garden | `garden_zone` | Low walls, beehives and a well to run round. Good early training. Speed Cola |
| Forge | `forge_zone` | Waterwheel, bellows and a half-cast bell. The power is here. Double Tap |
| Dry Ditch | `ditch_zone` | Narrow and low, under the walls. Quick and risky |
| Upper Ward | `ward_zone` | The biggest open space, round the foot of the bell tower and its scaffolding. The main training spot |
| Great Hall | `hall_zone` | Two long tables to run round, and the kitchen behind. Juggernog |
| Wall Walk | `wall_zone` | High and exposed, with a view over the castle. One roofed turret in the middle. Stamin-Up |
| Chapel | `chapel_zone` | Graves outside, broken pews inside. A loop goes through both. Deadshot |
| Crypt | `crypt_zone` | Tombs, and the hidden furnace. Pack-a-Punch. Lower than the rest, beside the other areas and not under them |

| Door | Between | Price |
|---|---|---|
| 1 | Toll Yard and Stables | 750 |
| 2 | Toll Yard and Herb Garden | 750 |
| 3 | Toll Yard and Upper Ward | 1,250 |
| 4 | Stables and Forge | 1,000 |
| 5 | Herb Garden and Chapel | 1,000 |
| 6 | Forge and Dry Ditch | 1,000 |
| 7 | Dry Ditch and Crypt | Opens with the power |
| 8 | Herb Garden and Dry Ditch | 1,000 |
| 9 | Upper Ward and Great Hall | 1,000 |
| 10 | Upper Ward and Chapel | 1,000 |
| 11 | Great Hall and Wall Walk | 1,000 |
| 12 | Wall Walk and Stables | 1,000 |
| 13 | Chapel and Crypt | Opens with the power |

**Rules for the layout**

- `start_zone` keeps its name, because the template's script uses it.
- Sizes are in units, and 1 unit is 1 inch. Aim for a whole castle of about 4,000 by 4,000. Sunnyvale is bigger, at about 4,900 by 5,500.
- Every area has at least two ways out and one loop for training zombies. This has to be true before the power is on, too.
- Main paths are at least 96 wide, and doorways about 160 to 192.
- No big empty spaces. There's always something to run round.
- No floor above another floor.
- Zombies climb out of graves, straw and mud, or through windows of rooms you can't enter.

### Things to do

- **Power: wake the waterwheel.** Find the sluice crank in the Herb Garden, the drive belt in the Stables and a pot of tallow in the Dry Ditch. Bring them to the Forge, in any order and more than one at a time. The wheel turns, the bellows breathe, and the power comes on. All three can be reached without power.
- **Perks** come out of Brother Havel's barrels, with our own shapes and labels. They work like the stock ones. Get them working with the stock machines first, and change how they look later.
- **Mystery box:** a pedlar's trunk, with five spots: Stables, Herb Garden, Upper Ward, Great Hall and Chapel.
- **Pack-a-Punch:** the furnace in the Crypt that melted the grave goods.
- **Guns:** the stock ones. Nobody in the castle can explain them, and that's a running joke. Our own sword or crossbow is a late extra, because each needs a model, animations and a weapon file.
- **Trap:** burning pitch over the passage between the Toll Yard and the Upper Ward. Treyarch's fire trap can do it. Alex's zone file and map script show how it gets packed.
- **Hoist:** an ore lift from the Crypt to the Upper Ward for 500 points. It's a way out when you're cornered.
- **Main quest, last of all: silence the bell.** Find four grave goods and give each one back to its owner in the Crypt while the dead keep coming. After the fourth, the bell cracks. We'll design it together.

## 6. The plan

Do the phases in order. Stop after each one, show me what's done, and wait for my OK.

**Phases 0 and 1 are 12 small tests.** Each one checks one thing, takes a few clicks, and shows me something. Do them in order, one per message. Keep `PROGRESS.md` in the project folder with all 12 as a list, tick each one when I say it worked, and write one line on what I saw. If I come back another day, read it and carry on from there.

### Phase 0: Does everything work?

These don't need the game, so we can do them while Steam is downloading.

| Test | What we do | It passed when |
|---|---|---|
| 1. Can you write here? | You make `PROGRESS.md` with the 12 tests in it. I practise saying yes to a change | I can open it in Notepad |
| 2. Can you run something? | You run one harmless command that shows the date | I see today's date, and I know where to look for what a command says |
| 3. Python | You check it's there with `py --version`. If not, you walk me through installing it. Then you make a three-line script that prints my castle's name, and run it | I see the name |
| 4. Git, and going back | You check it's there, and walk me through it if not. If Git asks who I am, help me set a name and an email. We save this folder with a first commit. I spoil a line in `PROGRESS.md`, and you bring the old one back | The line is back. Now I know mistakes can be undone |
| 5. Where's the game? | You look for Black Ops III, the Mod Tools and Additional Assets in every Steam library, and change nothing | You tell me each folder, or what's still downloading |

### Phase 1: One empty room, changed bit by bit

These need the Mod Tools and Additional Assets to be finished.

| Test | What we do | It passed when |
|---|---|---|
| 6. An empty map | I pick a name that starts with `zm_`, with only small letters, numbers and `_`. `zm_zvonov` for now. You walk me through the Launcher: **New**, the name, the template **ZM Mod Level**, **OK** | It's in the Launcher's list |
| 7. The first build | Nothing is changed yet. In the Launcher: **Compile** on Full, **Light** on Low, **Link**, and **Run** unticked. Then **Build** | The text at the bottom ends with `Linking` and `done`. A complaint about spaces in a folder's name is fine |
| 8. Play it | If the Mod Tools have a folder of their own, the map's folder has to be copied from their `usermaps` to the game's `usermaps`. Show me both paths before you copy. Then **Zombies**, **Solo Game**, and our map | I'm in a small test room with zombies. I stop by round 4, because the template's first dog round never ends |
| 9. My first change | In the map's script, under `zm_usermap::main();`, you add `level.player_starting_points = 5000;`. Show me the line and explain it. Build with only **Link** | I start with 5,000 points instead of 500 |
| 10. Fix a real bug | You add `level.dog_rounds_allowed = false;` just **above** `zm_usermap::main();`, and tell me why it has to be above. Only **Link** | I get past the round where it got stuck. The 5,000 points help |
| 11. Break it on purpose | We take one `;` out of the script and build. You show me how to find the first real error, and we put it back | I found the error myself, and the next build works again |
| 12. My first block | I open Radiant, the level editor. You walk me through moving the camera, drawing one block in the test room, giving it a texture and saving. I close Radiant, and we build with **Compile**, **Light** and **Link** | I'm standing on my own block in the game |

- Copy the map's script somewhere safe before test 9, so we can always go back.
- Close the game before copying a build. It holds on to the map's files while it runs.
- In tests 9 to 11 we edit the map's script right where the Launcher made it, in the Mod Tools' `usermaps` folder, because the project isn't set up yet. It's our own map's file, so rule 6 allows it. From Phase 2 on, we only edit scripts in our project.
- After every build, do the copy from test 8 again if the Mod Tools have a folder of their own. Otherwise I'd be playing the old version.
- Before test 9, open Treyarch's `_zm.gsc` and `zm_usermap.gsc` and check both lines yourself. That's rule 5, and we start as we mean to go on.
- **Done when** all 12 are ticked. Tell me what I've learned, in five lines at most. Then suggest a break and a new conversation. Phase 2 is a good place to start fresh.

### Phase 2: The project
One of these at a time, with a check after each:

1. Clone Alex's project, read it, and tell me in ten lines what you learned.
2. Set up `sync.ps1`. Run `where`, which changes nothing, and show me what it found.
3. Run `import`, which copies our map into the project. Then change the starting points back to 500 in the project, send it with `to-game`, and build with only Link. If I start with 500, the whole route from the project to the game works.
4. Make the files from section 4, and put what's in `PROGRESS.md` into `STATUS.md`.
5. Set up `.gitignore`. Show me the exact list of files before you commit. Then make a **private** repository on my own GitHub, and push.

- **Done when** `sync.ps1 where` finds everything, and my project is on my GitHub.

### Phase 3: The story and the plan
- Interview me about the map, at most three questions at a time. Then write `LORE.md` and change the plan to match.
- **Done when** I've read both and said yes.

### Phase 4: The layout on paper
- Write `tools/layout.py` with every area, door, spawn, loop and thing to run round. It draws a map from above and checks the rules in section 5.
- Show me the picture. Change it until I like it. This is the cheapest moment to change anything.
- **Done when** every check passes and I like the map.

### Phase 5: First playable piece
Plain grey blocks only. Mappers call that a greybox. Build and test after each of these, not at the end:

1. The Toll Yard: floor and walls. I walk along every wall and can't get out.
2. One zombie spawn. It finds me.
3. The other spawns, and the toll cart to circle.
4. The Stables, with an open gap where Door 1 goes. Zombies follow me through.
5. Door 1. I can buy it from both sides.
6. One gun on a wall.

- **Done when** I've played to round 10. Zombies always reach me, I can't get out, and nobody gets stuck.

### Phase 6: The whole castle in grey
- The other eight areas, all doors, zones and spawns, seven perks, five box spots and the wall guns. Two or three areas at a time, with a build in between. Use a simple switch for the power for now.
- Adapt the test bots.
- **Done when** I've played to round 20, and every area has a loop I like.

### Phase 7: Power, Crypt and Pack-a-Punch
- The waterwheel quest takes the switch's place. Doors 7 and 13 open with it.
- **Done when** I've done it start to finish without help from you.

### Phase 8: The looks
- One area at a time, the Toll Yard first, so we find our style before we do ten of them.
- Stock props first, then CC0 ones, then our own models. Then lighting, fog and torches.
- After each area, run `fit.py`, and check that the game still runs smoothly.
- **Done when** every area has its landmark, and nothing is grey, pink or black.

### Phase 9: The fun parts
- The bell on every round, the trap, the hoist, sound, and the main quest. One at a time, each with its own build.
- **Done when** somebody who's never seen the map wants another go.

### Phase 10: Friends and release
- An online game with Alex, a list of notes, and fixes.
- Check `CREDITS.md`, and check that nothing in the map breaks rules 1 and 2. Then help me put it on the Steam Workshop. I press the button.

**Versions:** every build gets a number. The middle one goes up for something new, a third one is for fixes, and 1.0 is the Workshop release. Keep a copy of every version that works.

## 7. What Alex found out the hard way

Put these in `docs/LESSONS.md` on day one. His own page has more.

- **Buttons.** You can only use something if you can see the middle of its trigger from close by. A trigger inside a door, a table or the ground never works. Hang it in open air, about 40 units above the floor. This broke all of his doors once.
- **Packing.** If a script asks for something that isn't in the zone file, the map stops with "Error linking script".
- **Names.** Two models with the same name: the game draws one of them in both places.
- **Mystery box.** Every spot needs its own name, and a `<name>_zbarrier` to go with it. The box starts at the first spot with `start_chest` in its name.
- **Zones.** Outside every zone, players die after a few seconds. Each door needs an `add_adjacent_zone` line in the map script, or zombies won't come through from the other side.
- **Round shapes.** We'll have towers, so this matters. "Convex hull has too many vertices" comes from round blocks that touch exactly. Leave a gap of 0.2.
- **Signs.** On a flat sheet, 1,024 is one whole copy of a picture, whatever its size.
- **Model walls** are only visible from the outside. A barrel or a well you can look into needs faces on the inside too.
- **Bumpy textures** (normal maps) go in the DirectX direction. The other way round, every stone looks pushed in.
- **The build** ends with a complaint about spaces in the folder's name. It's harmless. What counts is that it made a new map file.
- **Copying a build** only works with the game closed.
- **What you need to build:** only scripts changed means just Link. Anything you can see or bump into means Compile, Light and Link.
- **A new check** has to find the old mistake. Put the mistake back in a copy and see.
- **None of the checks can see the game.** Only playing shows how it feels.

## 8. Start here

1. Read this whole file. Build and install nothing.
2. If there's a `PROGRESS.md`, read it, tell me where we were, and carry on from the first test without a tick. Otherwise go on with 3.
3. Say hello in three lines at most: what we're making, and that we start with 12 small tests.
4. Give me **test 1 and nothing else**, in the shape from section 1. Don't explain the castle, the plan or the other tests, and don't ask about my answers yet.
5. Wait for me.
