

#H1 Varrum: The Iron Saint — Early Playtest and Development Cycles

 · 

#H2 Summary

The full game plan is split into one early playtest and five later cycles, and each cycle ends with a build Alex plays and judges before the next one starts.

The early playtest, called Playtest 0 here, is about 70 minutes of play: the prologue, the first Act 1 quest and a combat practice yard. It asks the two questions that decide whether Varrum is worth building out. Is the fighting fun, and does the story land in text with a Roman voice?

This breakdown keeps the plan's destination: the whole game playable, with the prologue and Act 1 polished first. Three things change in how the 14-day sprint gets there.

The day 4 gate grows. The plan's day 4 gate was a combat prototype alone. Playtest 0 adds the prologue and M1, so story is judged as early as combat.

Gates decide, not dates. Day numbers below are targets carried over from the plan. A cycle ends when Alex passes its gate, and a failed gate means a short fix loop before moving on.

Cycle 0 measures the pace. Nothing has been built yet, so the two-week figure is an assumption. The days after Playtest 0 are re-planned from how long Cycle 0 really took.

This document adds to the full game plan and does not replace any of it. Content IDs (P1, M1 to M37, S1 to S28, A0 to A13) are the plan's. Agents still follow the plan's Agent build guide, and items marked [Alex: feedback] are unsettled until Alex answers.

#H2 Decisions from Alex

Alex settled four points on 2026-12-04: the game is built on Alex's PC, it must run in 16 GB of RAM for now, agents make the animations, and combat is action-oriented without parry timing. Where these differ from the full game plan, these win.

#H3 Combat direction

Combat rewards attacking, moving and mixing weapons and spells. Nothing in it depends on pressing a button inside a tight timing window.

Defense is a dodge and a held block. Holding block stops attacks from the front and costs stamina. There is no timed parry and no perfect-parry bonus.

Enemies are beaten by pressure, positioning, spells and weapon choice, not by waiting for an opening to parry.

The reference is the weight and flow of God of War (2018). Jedi: Fallen Order's parry timing is dropped as a reference.

The full plan leaned on parry in five places. Alex confirmed these replacements on 2026-12-04, and the full plan now carries them.

In the full plan

Replacement

P1 and M1 teach the parry

They teach block and dodge

Hargo the Ox: parry his charge to stagger him

Dodge the charge so he hits the wall and staggers

Crowd Favor: perfect parry gives +6

Dodging through an attack gives +6

Father's Way capstone, Halden's Stance: a perfect parry triggers a free counter-finisher

After any blocked hit, the next attack is a free counter-finisher

A separate parry-window slider in accessibility

Removed. Story difficulty lowers block stamina cost instead

#H3 Animations

Agents make every animation in Blender on Alex's PC, on the one shared skeleton, and no animation packs are bought. This is the least proven part of Cycle 0, so it is its own work package.

ID

Package

What agents build

Done when

W10

Animation

The shared skeleton and rig. For gladius and shield, and for twin sicae: idle, walk and run, a three-hit light string, two heavy attacks, block, blocked-hit, dodge, two hit reactions and a death. Attack, hit and death sets for the legionary and Thraex. The Iron Saint's scripted fight. Halden's death and the key scene poses for P1 and M1

Every action in the build plays its own animation with no sliding feet or snapping, and hit windows in data match what the animation shows

W10 starts on day 1 beside the project skeleton, and W1 and W2 use simple stand-in poses until each animation arrives. First-pass animation is judged on clarity and timing. Polish comes in later cycles.

#H3 The 16 GB profile

The game is built and played on a 16 GB PC from day 1, so memory is a budget every agent works inside. All of these are settings, so they rise later without rework when more RAM is available.

Area

On 16 GB now

With more RAM later

Draw distance

Short view distance and a small streaming range around the player; distant scenery is a painted backdrop

Longer view distance and range

Level size

Small spaces loaded one at a time. Cycle 0's arena, forge yard and practice yard are each a single small level

The plan's 1 to 2 km² areas

Textures

Lower resolutions and a small streaming pool. The hand-painted style holds up well at low resolution

Higher resolutions

Lighting

Simple baked or static lighting. Lumen and Nanite off

Lumen as an option on high settings, as the plan allows

Crowds

A painted crowd with sound, no simulated spectators

The plan's simulated crowd with full characters in the front rows

Enemies on screen

Up to about six at once

More, tuned by measurement

Effects and shadows

Low particle counts, short shadow distance

Raised by preset

Working on the PC

One level open in the editor at a time. Blender and the Unreal editor are not run together. Playtests use the packaged build, which needs far less memory than the editor

Both tools open together

The automated checks record peak memory for every build, and a build that goes over budget fails its check.

#H2 Playtest 0: the early playtest

Playtest 0 is a packaged Windows build with three parts, about 70 minutes in total, handed to Alex at the end of Cycle 0 (target: day 4).

#H3 What is in the build

Part

Content

Play time

Why it is in

P1 The Last Bout

Play as Halden in the Grand Arena final. Teaches movement, light and heavy attacks, block, dodge and one Earth spell. The Iron Saint shrugs off a killing blow and Halden dies

30 min

It is the scene the whole game answers. If Halden's death does not land in text, the story plan needs rework before 140,000 words are written in that form

M1 Twelve Winters

Twelve years later. Teren and Wenna at the forge, the tribute collectors arrive, first fight with the father's gladius and shield

20 min

Tests a quiet scene, the mother's voice, provincial speech and the first fight as Teren

The practice yard

A graybox arena outside the story. Gladius and shield, twin sicae, four tier-1 spells (Stoneskin, Tidal Lash, Gale Step, Ember Edge), Crowd Favor, endless waves of two enemy types

20 min

This is the plan's combat prototype. It shows where combat is heading, beyond what the tutorial quests allow

#H3 What it must prove

Combat is fun. After 20 minutes in the practice yard, Alex wants to keep playing. This is the plan's day 4 gate, unchanged.

The story lands without voice. Halden's death and the forge scene with Wenna produce a feeling, carried by text, faces, staging and music alone.

The dialogue voice works. Alex understands every line on first read, and it still sounds like Varrum and not a modern office.

The look is right. Alex approves the style sheet and the first characters in the painted myth style, or says what to change.

The loop works. Agents can deliver a build Alex can install and play, and Alex's feedback reaches the next build. Cycle 0 also shows how fast agents really build.

#H3 What is deliberately left out

Everything here waits for Cycle 1 or later, so Cycle 0 stays small enough to judge quickly.

Skill trees, levels and XP, the forge, loot, Fame, the economy and vendors.

The quest journal, the map, the codex and all menus beyond pause, settings and controls.

Manual saves. The build has checkpoints only.

The 80,000-seat crowd. The Grand Arena uses a simple painted crowd with a reactive crowd sound bed, which also keeps memory low.

Polished animation. Agents make first-pass animations in Blender, and refinement comes in later cycles.

Brannoc's open area. M1 takes place in the forge and its yard.

Side quests, companions, the ludus and every system that first appears in Act 2.

#H3 Built in from the start, even though Playtest 0 does not show it

These cost little now and are expensive to retrofit, so they are part of Cycle 0. All come from the plan's "Build now for what comes later" table.

Every dialogue line has a stable ID, a speaker tag, an emotion tag and an empty audio slot, ready for voice-over later.

All player-facing text lives in string tables.

Quests are data on one quest graph, with named flags.

Balance numbers live in data tables Alex can tune.

Input is gamepad first through Enhanced Input, with keyboard and mouse working.

#H2 Cycle 0: building Playtest 0

Cycle 0 is eleven work packages, the ten below and the animation package W10 above, that agents run in parallel after the project skeleton exists, with one short check-in on day 2 and the full build on day 4.

#H3 Work packages

ID

Package

What agents build

Done when

W0

Project skeleton

UE5 project, source control, the plan's folder and naming rules, a one-command packaged Windows build, string tables, dialogue line data with voice-ready slots

A clean machine can build and launch an empty level from the repository

W1

Player combat core

Movement, camera, lock-on, light and heavy attacks, held block, dodge, stamina and health on the Gameplay Ability System. Gladius and shield, then twin sicae, on the W10 animations

Both weapons have full strings, hit reactions on both sides, and a block that needs no timing, with its stamina cost in a data table

W2

Enemies

Legionary and Thraex with the attack-token system. Collectors' guards as a legionary variant. The Iron Saint's scripted fight for P1

Three enemies can surround the player and only two commit at once. The Saint fight always ends in the scripted loss

W3

Spells and Crowd Favor

Four tier-1 spells, Focus, the soaked and burning states, and the Favor meter with the plan's gains and the 50 threshold

Each spell works with both weapons, at least one elemental combo fires, and crowd sound follows the meter

W4

Dialogue and scenes

A Hexwick-style dialogue bubble, smaller than Hexwick's but with text at the same size, with portrait, speaker name and choices, showing one to three short lines at a time. Expression poses, short non-verbal sounds, scene cameras, a minimal quest graph and checkpoints

P1 and M1 play start to finish from data, with no text typed into Blueprints

W5

Script

Final-draft scripts for P1 and M1. First drafts of M2 to M7 and S1 to S5, for Alex to read during the playtest

Every line passes the voice guide's test, and each scene names its emotional target

W6

Levels

Graybox Grand Arena, the Kest forge and yard, and the practice yard

Each space is laid out for its fights and scenes and runs on the low preset

W7

Art

The one-page style sheet (hero, a legionary, a Brannoc house, a gladius). First-pass models of Halden, Teren, the Saint and Wenna with expression poses. The shared stylized master material

Alex has seen the style sheet on day 2. The four characters are in the build, or the build ships with stand-ins and says so

W8

Audio

One library track standing in for the forge theme, a crowd bed in three intensities, weapon impacts for both families, spell sounds

Music and crowd play through named cues that later tracks can replace by name

W9

Build, checks and hand-off

The packaged build, an automated run that boots the game and finishes P1 and M1 unattended, a crash check, and Alex's playtest sheet

The automated run passes on the build that is handed over, and its results come with it

#H3 Order of work

Day

Agents

Alex

1

W0 first, since everything depends on it. W5 and W7 start alongside. W1 starts once the project builds

Answers the Cycle 0 questions in the decisions section

2

W1 playable against a training dummy. W2, W3, W4 and W6 under way. Style sheet finished

15-minute check-in: move and hit a dummy, read the style sheet, read the P1 script

3

P1 assembled end to end. Practice yard working with both enemies and all four spells

Nothing, unless the day 2 check-in raised a blocker

4

M1 assembled. Fix pass from the automated run. Build and playtest sheet handed over

Plays Playtest 0

The day 2 check-in is there to catch a wrong direction after two days and not four. It is a look, not a gate.

#H2 Alex's Playtest 0 session

The session takes about 90 minutes: 70 minutes of play and 20 minutes of feedback, in this order.

Play P1 and M1 straight through (50 min). No notes and no pausing to report bugs. The first impression of the story only happens once, so it is protected.

Write down the feeling (5 min). Before anything else, a few sentences on how the prologue's ending and the forge scene felt.

Play the practice yard (20 min). Try both weapons, all four spells, blocking and dodging. Press the feedback key whenever something feels off.

Fill in the playtest sheet (15 min).

#H3 The feedback key

One key press in the build saves a screenshot, the player's position, the current quest step and a typed note to a file. Agents read that file directly, so Alex never has to describe where something happened. It is built in W9 and stays in every later build.

#H3 The playtest sheet

Each line is rated 1 to 5 with room for a comment. A rating of 1 or 2 on a bold line fails the gate.

Area

Alex rates

Combat

I wanted to keep playing after 20 minutes

Combat

Attacks respond the moment I press the button

Combat

Blocking and dodging work without precise timing

Combat

Hits have weight, on enemies and on me

Combat

I could read what enemies were about to do

Combat

The camera and lock-on stayed out of my way

Combat

Spells felt worth casting next to the sword

Combat

Crowd Favor changed how I fought

Story

Halden's death made me feel something

Story

I understood every line the first time I read it

Story

The speech sounds like an ancient Roman world, not a modern one

Story

Wenna and Teren felt like a real mother and child

Story

Text speed, scene length and pacing felt right without voice

Story

Faces and staging carried emotion the text alone could not

Look

The style sheet is the look I want for Varrum

Look

The first characters match the style sheet

Overall

I want to see what happens next

#H3 The gate

Alex gives one of three answers, and agents do not start Cycle 1 until one is given.

Answer

When

What happens next

Go

No bold line fails and nothing blocks play

Cycle 1 starts. Remaining feedback is fixed inside Cycle 1

Fix first

A bold line fails but the cause is clear, such as attack speed or one scene's script

A fix loop of one or two days on that point alone, then Alex replays only that part

Rethink

Combat or story fails for a reason a fix loop will not cure

Agents and Alex revise the plan before building more. It is far cheaper here than after Act 1

Within a day of the session, agents sort every piece of feedback into fixed now, fixed in the next cycle, parked with a reason, or needs Alex's decision, and show Alex the list.

#H2 Later cycles

Five cycles follow Playtest 0, one per act and then a full playthrough, and each builds on a core Alex has already played and approved.

Read each row left to right: agents build, Alex plays, and Alex's answer releases the next row. Day numbers are the plan's targets and get re-planned after Cycle 0.

Cycle

Agents build

Alex's playtest

Gate

1: Act 1 complete

M2 to M7 and S1 to S5. The Brannoc area. The Quarry Sanctum, the Marble Sentinel and the three Earth mastery trials. Warden Hask and Hargo the Ox. Arena A1 to A3. Trident and net. The forge, one skill tree, levels, Fame, journal, map and saves. The Brannoc province choice with its after state. The Brannoc beauty corner. A first build of the Saint duel (M35) as the combat bar

The prologue and all of Act 1, about 4.5 hours with side quests, over two or three sittings

Alex rates Act 1 fun and approves the beauty corner as the art target. This is the plan's day 9 gate

2: The Capital

M8 to M14 and M17. The Caelestra hub, Ludus Corva, its upgrades and the companions. The Grand Arena with its full crowd. Arena A4 to A6, including the team battle and chariot race. The patron choice. The Drowned Archive and the Tide Warden. Vulcan Isle's first visit. Spear and pilum, war hammer, scissor blade. The other two skill trees. S6 to S11 and S13

About 2 hours: the ludus feast in M8, the first Grand Arena bout, both banquets in M10, the chariot race, the Saint's quarters in M14 and the Tide Warden

The ludus feels like a family, the arena has swagger, and the patron choice feels like a real decision

3: The Provinces

Three drops, one per province, then the capital. Maren: M15, M16, M18, S15 to S19. Frontier: M19 to M23, S20 to S24. Sarrhan: M24 to M27, S25 to S28. Then M28 to M31, arena A7 to A10, S12 and S14. The Wind and Fire sanctums. Maelra, the War Construct or Brakka, the Elder Sand Wyrm and the Gilded Blade. Every province's before and after state

30 minutes per drop: one key scene, the boss, the choice and its after state. Then M29 and M30 in full, since the twist and the betrayal are the story's hinge

Each choice costs something Alex cared about, and the burning ludus hurts

4: The Ascension

M32 to M37. The Undercity. Morrow the Hound. The Iron Saint duel polished to final. Emperor Vaelius in his three variants. The three endings and about 90 epilogue slides. The optional Fame gauntlet

About 2 hours: the Saint duel, the boon choice, the emperor, and one ending of each kind

The Saint asking Teren to end it lands, and the three endings feel different and earned

5: Full playthrough and polish

Balance across all 25 hours. A fuller art pass, area by area. The four difficulty modes. The accessibility list. Performance on the minimum-spec PC. The chain whip and greatsword, if Alex wants them

The whole game start to finish at Alex's own pace, about 25 hours

Alex judges the game proven good and ready for outside players

#H3 The story track runs one cycle ahead

Agents draft each cycle's script during the cycle before it, so Alex reads the key scenes before they are built. Act 1's drafts are written during Cycle 0, Act 2's during Cycle 1, and so on. Story problems are then caught on the page, where a fix costs minutes.

#H3 After Cycle 5

The plan's later phases start only once the game is proven good: outside players and a demo of the prologue and Act 1, then voice-over, an original score, custom animation, localization and a store release. Each drops into slots built in Cycle 0.

#H2 How every cycle runs

Every cycle follows the same eight steps, so agents and Alex always know what comes next and what is being asked.

Brief. Agents post the cycle's scope by content ID, the questions the playtest will ask, and any [Alex: feedback] items the cycle depends on.

Script first. Alex reads the cycle's key scenes before agents build them. Agents also show one sample of each new content type before mass-producing it, as the plan's risk table requires.

Build. Agents work in parallel packages and keep a build that launches at the end of every day.

Automated checks. Quest flags, save and load, a full unattended run of the cycle's quests, a crash check and a low-preset performance capture.

Hand-off. The build comes with what changed, what to test, how long it takes and the check results. Each separate test request stays under 30 minutes.

Alex plays. Story first and uninterrupted, then systems, using the feedback key and the playtest sheet.

Triage. Within a day, every piece of feedback is marked fixed now, next cycle, parked with a reason, or needs Alex's decision.

Gate. Alex answers go, fix first or rethink. Agents do not start the next cycle's build without it.

#H3 Standing rules

Feedback from one playtest is confirmed fixed in the next. The hand-off lists each earlier item and what was done.

Content Alex has not played stays tagged unpolished in data and in the journal, so a scaffold is never mistaken for finished work.

A gate that fails leads to a fix loop on that point, never to building further on top of it.

Where neither the plan nor Alex answers a question, agents draft the likely answer, mark it [Alex: feedback] and keep building around it.

#H2 Murky areas for Alex

All seven questions that had to be answered before Cycle 0 starts are decided, and the rest can wait until the cycle named beside them. Each has a working assumption that stands until Alex says otherwise. Questions carried over from the full plan's feedback list are marked (plan).

#H3 Before Cycle 0

#

[Alex: feedback] question

Working assumption

1

Is Playtest 0 the right early playtest: the prologue, M1 and the practice yard? The alternative is a combat-only build, which arrives sooner but tests no story

Decided: yes, all three parts. Story is the priority, so it is tested first too

2

Where do agents build? Unreal Engine 5 has to run somewhere with a graphics card, and Alex has to be able to play the result

Decided: on Alex's PC, with agents working through Blender and the Unreal editor there. The PC's graphics card, free disk space and installed Unreal version have not been checked yet

3

Has the PC been upgraded to 32 GB of RAM, as the plan's next steps ask?

Decided: stay on 16 GB for now and make it work, using the 16 GB profile above

4

Which games does the combat feel aim at? (plan)

Decided: action-oriented, with no parry timing. See Combat direction above

5

How dark can the story go? Halden's death is in Playtest 0, so this matters at once (plan)

Decided: rated M, and edgy humor is fine. On-screen violence and grief. The no-torture and no-sexual-violence line stays as an assumption Alex has not spoken to

6

How does text dialogue appear on screen with no voice?

Decided: like Alex's game Hexwick, with a smaller bubble and the text kept at Hexwick's size. A dialogue bubble with the speaker's portrait and name, one to three short lines at a time, advanced by the player. Portraits change expression per line, with short non-verbal sounds

7

Who buys marketplace animation and asset packs, and what is the cap? (plan)

Decided for animation: agents make it in Blender, no packs. Other asset purchases, if any, are proposed to Alex first

#H3 During Cycle 0

#

[Alex: feedback] question

Working assumption

Needed by

8

Are the art style pillars approved, and which games or artists should the look sit closer to or further from? (plan)

The painted myth pillars as written

Day 2 style sheet

9

Does Playtest 0 need both of Teren's body presets? (plan)

One preset in Playtest 0. The second and the choice screen come in Cycle 1

Day 2

10

How many hours a day can Alex play and review? (plan)

About 2. Playtest 1 then spans two or three days

Day 4

#H3 Later cycles

#

[Alex: feedback] question

Working assumption

Needed by

11

Keep the placeholder cast names? Renaming is cheap in data but touches every script (plan)

Yes, until renamed

Start of Cycle 1

12

Should Alex play Acts 2 to 4 in full during the sprint, or spot-check them and play in full in Cycle 5?

Spot-check in the sprint, full play in Cycle 5, as the plan sets out

End of Cycle 1

13

Romance options for the hero? (plan)

None. Deep friendships with the companions

Start of Cycle 2

14

Arcade or physical chariot handling? (plan)

Arcade, short races

Start of Cycle 2

15

Keep Gallo the Golden-Voiced as a comic announcer? (plan)

Yes

Start of Cycle 2

16

How much puzzle time in sanctums and the Undercity? (plan)

A third of each sanctum, less in the Undercity. Playtest 1's Quarry Sanctum is the test

End of Cycle 1

17

When do the chain whip and greatsword get built? (plan)

Cycle 5, once the six launch families feel right

End of Cycle 4

18

What counts as proven good, the bar that unlocks voice-over and the other later phases?

Alex finishes a full playthrough and wants outside players to see it, and those players finish Act 1 wanting more

Start of Cycle 5

#H2 Risks and what may not fit

The largest risk is that the two-week pace is untested, and Cycle 0 exists partly to test it on a small build before the big cycles depend on it.

Risk

What it would look like

Response

Agents build slower than the plan assumes

Playtest 0 arrives after day 4

The cycles keep their order and gates. Their dates stretch in proportion to how long Cycle 0 took, and Alex sees the new dates before Cycle 1 starts

Agent-made animations are rough or arrive late

Combat rates low on weight or response, though the systems under it are sound

The playtest sheet separates response, weight and readability, so a fix loop can target the animations or their timing data and not the whole system. If animation is what holds up day 4, Playtest 0 moves later and Alex is told by day 2

First characters are not ready by day 4

Agent-made Blender models of four characters with expression poses take longer than three days

Playtest 0 ships with stand-in figures and says so. The style sheet is still judged, and the story test notes that faces were missing

Text alone does not carry the prologue

Halden's death rates 1 or 2

A fix loop on staging, pacing, music and expressions. If that fails, Alex decides whether a few key scenes get voice earlier than planned

The setup on Alex's PC takes longer than a day

Agents cannot yet drive the Unreal editor or produce a packaged build

Setup is done and proven before day 1 is counted, as a short step of its own

Cycle 3 is too large for two days

Three provinces, two sanctums and four bosses do not all reach playable

Provinces ship as separate drops in story order, so a late province delays only itself. The betrayal and Act 4 do not wait for side quests

Alex's play time runs out

25 hours of content against about 2 hours a day

Cycles 2 to 4 ask for spot-checks only. Their real test is the full playthrough in Cycle 5

#H3 What the 14 days do not include

These stay as the full plan sets them out: final art for every area, custom animation, balance across all 25 hours, voice acting, an original score, localization and a store release. In this breakdown they fall into Cycle 5 or the phases after it.
