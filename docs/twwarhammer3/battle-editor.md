# Making custom battles

Two ways to make a battle for the evals, both ending as an entry in
`configs/twwarhammer3/scenarios/custom.json` that `play --scenario NAME` starts:

- **Draw it** in the battle editor. No game needed.
- **Place it by hand** in the game and import the start.

Nothing here has been tried in the running game yet: whether a battle saved by the editor starts
as drawn, and whether a watched battle's start is recorded, are both **unverified**. The first
check to agree is at the end of this page.

## Draw it

```bash
uv run python -m twwarhammer3 scenario edit
```

This opens a page in your browser, served from this computer only. Your army is on the left, the
enemy on the right and the map in the middle, with the game's own hills, unit cards and prices.
The first start on a new game build takes a few seconds to read the game's files.

1. Click the map's name to choose a map, by photo, name and battle type.
2. Pick each side's race and faction, then **Add units**. The price and the funds left are above
   the cards. **Line up** makes a plain battle line of what you have.
3. Place the units. Each one is drawn at its true width with its front edge marked.

| To | Do |
|---|---|
| move | drag; arrow keys move 1 m, with Shift 10 m |
| set a line | right-drag from the left flank to the right flank, as in the game; several units share it |
| turn | Q and E, or drag the front handle |
| set the width | drag a side handle, or type it below the map |
| select several | drag a box, Shift-click, or Ctrl+A |
| copy, remove | Ctrl+D, Delete |
| undo, redo | Ctrl+Z, Ctrl+Y |
| look around | wheel to zoom, middle button to move |

4. The button at the top right shows who attacks, the time limit, funds and AI level; click it to
   change them. For a siege it also sets the attacker's rams and siege towers. The saved battle
   always names them, because the game's lobby otherwise keeps the last siege's.
5. **Save battle** asks for a name, a group, and one sentence on what the battle tests.

Selecting a unit shows its shooting range, the distance to the nearest enemy and how long it would
take to run there. Red ground is where the game does not let units stand. On a map with a recorded
battle that is the game's own answer. On any other map it is only the steep slopes, and the page
says so.

**Start where I put them** can be turned off for either army; the game then places it.

**Open a battle** lists the battles that exist. One made here opens for editing until it has a
recorded result or a new status. Any other opens as a copy that needs a new name and does not join
a benchmark. Some battles hold back enemy units, or group yours under captains, by their place in
the army list. When you change that list the copy loses the setting, and the page says so.

Domination and survival maps are left out: those battles need reinforcing armies, which the editor
cannot make.

## Place it by hand in the game

```bash
uv run python -m twwarhammer3 launch --watch
```

Set up a custom battle, deploy both armies as you want them and start it. The mod gives no orders
in this mode. When the battle begins it saves where every unit stands and prints the command that
makes a scenario of it:

```bash
uv run python -m twwarhammer3 scenario import my-battle runs/twwarhammer3/launch-DATE/start-1.json --map "Dread Crossing"
```

The start does not record the map's name, the funds, the timer, the AI level or a siege's rams and
towers. You name the map; the import refuses one whose type or ground differs from the battle's,
and says so when the ground cannot tell (a flat map, for example). The rest takes the editor's
defaults; open the battle in the editor to change it. An episode of an earlier job works too: give
its directory and leave out `--map`. Episodes from before 2026-11-05 did not record facing and
width, and are refused.

## Check and list

```bash
uv run python -m twwarhammer3 scenario check my-battle   # all battles without a name
uv run python -m twwarhammer3 scenario list
```

The check covers the roster, the price, mounts, the map's type, units outside the field, on bad
ground or on top of each other, and what `play` checks about a scenario before it starts the game.
What depends on the job is left to `play`: its name, its controller and committed files.

## Before you play it

`play` runs only committed sources, so commit `custom.json` first. A battle you saved is a
`candidate` in the `development` split ([scenario guidelines](../archive/scenario-guidelines.md)). Once it
has a result, change it under a new name (`-v2`), so that the result keeps its battle; the editor
refuses to overwrite it.

## What the map picture rests on

The hills come from the game's height files, whose layout was worked out from the files
themselves on 2026-12-26 (`engine/relief.py`). Checked against the ground the game reported in
recorded battles on seven maps: the field's edge agrees within 2 m on all seven, and all 452 cells
the editor calls steep are cells the game reported blocked.

| Map | Battle type | Steep cells | Of those blocked in the game |
|---|---|---|---|
| Dread Crossing | land | 43 | 43 |
| Helmgart | siege | 51 | 51 |
| Alpine Ridge | conquest | 2 | 2 |
| Osterwald | minor settlement | 142 | 142 |
| Backwoods Path | ambush | 0 | 0 |
| Arnheim | domination | 60 | 60 |
| The Hunting Fields | survival | 154 | 154 |

No file read so far says where the field starts on every map. Of the 785 maps the lobby offers, 7
have a recorded battle. For 519 the start is worked out by a rule that held on the four recorded
maps it applies to, and the page refuses units outside that field. For 151 it is a guess, and the
page warns that the hills may be drawn some way off. 108 are built from small pieces the editor
cannot draw. A watched battle settles a map's position when its ground confirms the map.

Unit depth is an estimate from the game's spacing table. The game forms units up itself.

## Proposed check (not agreed)

1. In the editor, make a small battle on a map with a recorded battle, with one unit turned and
   one widened, and save it.
2. Play one episode with `hold`. Before it hands over, `play` compares each unit's place with the
   declared one, refuses a unit that missed it, and records the difference in facing and width.
3. Do the same start by hand with `launch --watch`, import it, and compare the two entries.

Offline: `tests/twwarhammer3/test_wh3_scenario_editor.py` and `test_wh3_gamedata.py` in the gate,
and `check_wh3_editor_browser.cjs` by hand, which drives the page in Chromium.
