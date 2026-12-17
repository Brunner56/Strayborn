# Strayborn: handoff

Read this first. It covers what the game is, what the owner wants, how the code works and what is left.

## What it is

Strayborn (called Backline until 17 December 2026; "Strayborn for now") is a Guitar Hero / Rock Band style game starring a gritty animal metal band. It is one self-contained HTML file with no libraries, played in a desktop browser.

- **Finished game:** `Strayborn.html`
- **Private artifact (same build):** https://claude.ai/artifact/ST9PzmTD2Ma9mA3Emy2Wcb. Slug `ce1afaa2-16e5-4639-86f0-d6ba1aeba18c`, version `1797518465-4cfe` at handoff. Check the live version before updating it, and update this artifact rather than making a new one, so saved progress is kept.

## What the owner asked for

Standing direction, in the owner's own terms:

- It is a **PC game, not mobile**, so higher-resolution models are welcome.
- **Gritty, metalcore, realistic animals.** Not animatronic: earlier versions were rejected for "five nights at Freddy vibes" and for a rigid snout.
- **The target look is `references/1_fox_wolf_concept_sheet_MAIN_TARGET.png`**, and `references/2` for the gig scene. `3` and `4` were earlier examples of detail level; the owner wanted slightly higher resolution than those, and grittier.
- Characters and instruments must not clip, especially while animated.
- Cheap gear looks plain; expensive gear gets fire, lightning and other effects. Players go from broke garage act to rockstar.
- Four animals at the start. The rest unlock through career progress, **not cash**. Progress is saved per character.
- Co-op works for any one to four players, any mix of instruments, in every mode.
- Loading screens before songs are fine if they let everything render fully first.
- Send pictures as work goes along. Before a big visual rework, show a few samples to choose from.
- The owner plays on a Guitar Hero Live PS4 guitar with its USB dongle.

Latest feedback (17 December): "We are trending much closer in the right direction overall." The meerkat redesign, sharper faces and textures, logo and loading screen were made after that and have not had feedback yet, apart from a yes to making the meerkat the band's guitarist.

## What is in the game

- **Modes:** career, quick play, setlists, own songs (MP3, WAV, OGG, FLAC, M4A with automatic charts at five difficulties).
- **Parts:** lead guitar, rhythm/bass, drums, vocals by microphone. Five-lane and six-fret layouts.
- **Controllers:** keyboard, USB guitars, drum kits, gamepads, electronic drums over MIDI, and the GHL PS4 dongle over WebHID.
- **Lyrics:** on screen, with lyric files supported.
- **Songs:** eight original house songs, generated in code.
- **Venues:** The garage, The Rusty Spoke, Battle of the bands, Orpheum Row, Dustbowl festival, Coliseum night, World tour.
- **Animals:** fox, meerkat, wolf, rabbit to start; raccoon, bear, panther, ram, lion and hellhound unlock by beating venues.
- **Character slots:** fur, pattern, hairstyle, eyes, face, ears, teeth, scars, tattoos, nine clothing slots and four instrument types.
- **House band:** meerkat guitar, wolf bass, raccoon drums, fox vocals, with four gear tiers each. The rabbit takes guitar if the player's own character is a meerkat on another part.

## Building

```
cd src
bash build.sh
```

This writes `index.html` (the game), `t.js` (its script) and `test.html` (the game plus a `window.T` hook the tests use). It needs Python 3 and Node, nothing else. The build was confirmed to reproduce `Strayborn.html` byte for byte.

`build.py` starts from `orig.html`, swaps in the source files and applies text replacements. Each replacement asserts how many times its target appears, so if a build fails, read the assertion: it names the text that moved. **Edit the source files, never the built output.**

## Source map

| File | What it holds |
|---|---|
| `orig.html` | Page markup, styles and the base game |
| `build.py` | Assembly, plus later page changes (home logo, loading screen, styles) |
| `kit.js` | **All data:** animals (`ZOO`), looks, clothes, instruments, prices, house band (`HOUSE`), ranks |
| `sculpt.js` | Sculpting toolkit: blended shapes to meshes in background workers, fur strands, body |
| `sculpt2.js` | Heads: proportions per animal (`SKULLS`), eyes, mouths, fur colour and length (`colour`), hairstyles, horns, scars |
| `sculpt3.js` | Clothes, shoes, gloves, accessories and the crowd |
| `rig.js`, `poses.js` | Skeleton and performances |
| `paint.js` | Jacket, denim and shirt artwork, banners, and the leather/denim/knit close-up textures |
| `gfx.js` | WebGL2 setup and shaders (all materials) |
| `gfx2.js` | Stage, venues, lights, crowd, dressing characters, cameras, loading (`X3`) |
| `career.js` | Career, locker, shop, character creator |
| `game.js`, `draw.js`, `geo.js` | Play logic, scoring, HUD and note board |
| `ctl.js` | Controllers |
| `vox.js`, `ly.js` | Vocals and lyrics |
| `logo.py` | Draws the logo and writes `logo.js`, `logo.json` and SVG/PNG files. `logo_sym.html` is the logo as used on the page |
| `ward.js` | Guitar outlines, used by the clipping test |

## Things worth knowing

- **Do not rename the save keys.** `backline-v1` (localStorage) and the `backline` database still carry the old name on purpose. Changing them wipes the owner's progress and songs.
- Bones: 0 pelvis, 1 chest, 2 neck, 3 head, 4-6 left arm, 7-9 right arm, 10-12 left leg, 13-15 right leg, 16 jaw, 17-18 ears, 19-21 tail. Rest pose faces +z with left at +x.
- Materials are chosen by number per vertex: 16 cloth, 20+ fur, 40-51 cloth patterns, 52 denim, 60 leather, 61-62 eyes, 63 metal, 64 wet skin, 65 horn, 66 guitar lacquer.
- Clothes are the body's own shape pushed outward, so they follow it exactly.
- Characters appear only once every piece is built.
- A new animal needs an entry in `ZOO` (kit.js), `SKULLS` and `colour` (sculpt2.js), and `FORM` (gfx2.js). New clothes and colours are mostly one line in kit.js.

## Tests and pictures

Run from `src` after a build. They use Playwright with Chrome at `/usr/bin/google-chrome`.

| Command | Checks |
|---|---|
| `python3 career_test.py` | Career, shop, unlocks, saving |
| `python3 coop_test.py classic` | Co-op and controllers |
| `python3 lyrics_test.py` | Lyrics |
| `python3 four_player_test.py` | Three and four players, high and low graphics |
| `python3 loading_test.py` | Loading screen from start to song |
| `python3 cancel_test.py` | Cancel and Start now |
| `node clip_test.js .88 vee` | Guitar clipping for a body width and guitar shape |
| `node wrist_test.js` | Every hand and elbow in every performance: wrist bend within 46°, hand on the forearm's end, sticks and mic in the palm, no elbow bending the wrong way. Fails (exit 1) if not |
| `python3 view.py view_animals.json out.png 900 900 2` | Character pictures |

`view.py` takes a list of `{a: animal, p: part ("s" is standing, "g" guitar), z: "face", y: turn, w: wait in ms, e: {slot: item id}}`. Without a graphics card the first picture needs a wait of about 40000 ms and later ones 14000. Keep to four or five per run.

The career and clipping tests were rerun from this package and passed. The others passed on 17 December, before the last small change to the house band.

## Known weak spots

- **Never tested on a real graphics card.** Loading took about a minute on a test machine without one. Ask the owner how it runs and how long loading takes.
- Throat fur still looks long and stringy up close.
- Fur does not have the thick painted tufts of the concept sheet.
- The first starter guitar shape (`tele`) sinks up to about 5 mm into the meerkat's forearm in some poses, roughly the depth of his fur.
- The characters are generated in code and will not fully match painted concept art. Real 3D models made in Blender or by an artist remain an option and would need a loader.

## Good next steps

1. Get the owner's reaction to the new look, and real performance numbers from their PC.
2. Fix the throat fur.
3. Work towards the thicker, layered fur in the concept sheet.
