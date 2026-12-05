# Cast for Cycle 0 (P1 and M1)

Speaker IDs used in `DT_Dialogue_P1.csv` and `DT_Dialogue_M1.csv`, with voice notes for writers, future voice actors and the face/portrait work (W7). The 12 expressions are the format's set: Neutral, Happy, Laugh, Sad, Grief, Angry, Fury, Fear, Surprise, Disgust, Determined, Tender.

"Must have" lists the expressions these scripts actually use, most-used first. Build those first; the rest of the 12 can follow in Cycle 1.

Four speaker IDs are new to the format's starting list: `TEREN_CHILD`, `VASSO`, `CORRAN` and `TUTORIAL`. The validator (`Tools/validate_dialogue.ps1`) knows all of them.

| Speaker ID | Display name | Lines (P1 + M1) | Portrait set |
|---|---|---|---|
| `HALDEN` | Halden Kest | 48 | Full key-cast set |
| `SAINT` | The Iron Saint | 12 | Full key-cast set |
| `GALLO` | Gallo the Golden-Voiced | 42 | Minor set |
| `VASSO` | Vasso | 23 | Minor set |
| `TEREN_CHILD` | Teren | 3 | Child version of Teren, minor set |
| `TEREN` | Teren Kest | 49 | Full key-cast set, both body presets |
| `WENNA` | Wenna Kest | 75 (1 of them in P1, as her younger self) | Full key-cast set, plus a younger variant for P1 |
| `CORRAN` | Old Corran | 11 | Minor set |
| `COLLECTOR` | Fesk, Tribute-Collector | 14 | Minor set |
| `GUARD` | Collector's Guard | 12 | Generic legionary set |
| `CROWD` | The Crowd | 6 | No portrait: chant banner style |
| `NARRATOR` | (none shown) | 8 | No portrait: title-card style |
| `TUTORIAL` | (none shown) | 18 | No portrait: UI prompt style; never voiced |

---

## HALDEN - Halden Kest

A big Brannoc blacksmith in his forties, playable in P1. Provincial and blunt, but warm all the way through: he jokes to put other people at ease, and he makes everything into smith talk (rivets, bars, hinges, mules he has shod). Short sentences, contractions, no rhetoric. He never explains himself; when a question gets close to his secret (the Unchained, his boon, his Earth-craft) he answers with a joke and moves on. He swears and prays by the Anvil-Father ("Anvil-Father", "Anvil's teeth"), and he talks to that god as if it can hear him from under the floor. His tenderness for Teren and Wenna should be visible on his face even when the line is a joke. Voice: deep, unhurried, a laugh always close.

- **Must have:** Laugh, Tender, Neutral, Determined, Fear, Sad, Happy, Surprise.
- **Special poses:** dying on his side on the sand, head turned to the stands, one raised hand (P1_S05_180 to 200); the two-armed wave (P1_S03_120); kneeling palm-flat on the floor (P1_S02_420).

## SAINT - The Iron Saint (Orsen Dray)

A frontier soldier bound to the emperor's life for decades. He talks like a tired veteran: as few words as possible, flat, no threats and no boasts. The surface reads as cold; underneath it is exhaustion and a man who wants to die and is not allowed to. Every line in P1 can be read two ways, and on a second playthrough the second reading must hurt ("Harder." "Not today. It's never today." "So do I."). He never swears and never names a god. Faces matter more than words for him: the player should catch hesitation, shame and, once, hope (just before the killing blow), then the hope going out.

- **Must have:** Neutral, Sad, Grief, Determined. **Also build:** Surprise (his reaction to "I know whose hand it is", P1_S05_160, played as a CloseB reaction shot).
- **Special poses:** kneeling to close Halden's eyes; holding the gladius hilt-first; winding the clay horse's cord around the hilt (Hands camera). Gold light at the bracers and under the breastplate when the bond pulls on him.

## GALLO - Gallo the Golden-Voiced

The Grand Arena's announcer, city-born and a showman to the bone. Fast, loud, rhythmic, built in threes ("He shoes horses! He mends ploughs! He has killed nine men..."). He mocks provinces, senators, the crowd and himself, flatters the emperor without ever sounding sincere, and swears colorfully by the gods ("Burning Eye's balls!", "Gods below"). His jokes are edgy: death, funerals and teeth are all material. He is the arena's swagger, so he must be genuinely funny. Exactly once (P1_S06_070), off the speaking-horn, we see the man under the gold: "Shame. I liked the blacksmith." Then the mask goes straight back on. Calls the emperor "His Radiance" and the crowd "citizens".

- **Must have:** Happy, Laugh, Surprise, Neutral, Sad, Tender.
- **Special poses:** arms wide on the tower; leaning out over the rail; fake sob into his sleeve.

## VASSO - Vasso, the gatekeeper

An old ex-gladiator who has opened the finalists' gate under the Grand Arena for thirty years and survived the sand himself ("Worst luck a man can have"). Dry, gallows humor; matter-of-fact about death because he has listened to hundreds of them through the ceiling. He starts by treating Halden as one more dead man and ends by hoping, against all his experience, that he is wrong. No oaths beyond "Gods". City-poor speech: plain, a little rough.

- **Must have:** Neutral, Laugh, Tender, Sad, Surprise.

## TEREN_CHILD - Teren, age eight

Only seen in the stands in P1 and only heard by the player, never by Halden. Three lines: a shout of pure joy, a happy "Da!" while Halden is dying, and a puzzled "Why's Da lying down?" Play them as a happy child who does not understand; never as crying. Gender-neutral in look and line, to match whichever preset the player picks later (Cycle 0 ships one preset).

- **Must have:** Happy, Fear (puzzled, not yet frightened).

## TEREN - Teren Kest

The hero, nineteen or so, the fixed name for both body presets. No line, from Teren or anyone else, uses he, she, son, daughter, boy, girl, lad or lass for Teren: people say "Teren", "Kest", "young Kest", "smith", "the child" or "love". Provincial like both parents: blunt, quick, earthy. Teren has Halden's humor and Wenna's temper, and turns grief into anger fast ("The same Games that killed him."). Calls the parents "Ma" and "Da". Swears by the Anvil-Father and "gods below", like everyone in Brannoc. Teren's softer side shows only with Wenna, and mostly through jokes.

- **Must have:** Neutral, Angry, Laugh, Sad, Determined, Fury, Surprise, Tender, Grief.
- **Special poses:** holding out blistered palms (Hands camera, M1_S02_090); kneeling in the rain with the broken clay horse.

## WENNA - Wenna Kest

Halden's widow, fifties in M1 (about forty in P1, so she needs a younger variant for P1_S03 and P1_S06). Provincial, blunt and spare: says the least she can, gives orders instead of affection ("Eat." "Show me your hands." "Hold still."), and deflects anything about Halden with a dry joke or a chore. She is bitter, not cold; the love is in what she does (the bigger half of the bread, the goose fat). She keeps Halden's secret and her own: she knew what he went to Caelestra to do (S2), and her face in P1 should show grief without surprise. Swears "Gods below" and prays to the Anvil-Father as if bargaining with it ("I gave you one already. You don't get this one."). When she finally breaks (M1_S06_160, 220) it should be brief and hit hard.

- **Must have:** Neutral, Sad, Grief, Laugh, Angry, Fear, Tender, Fury, Determined, Surprise.
- **Special poses:** hands over her mouth in the stands; covering the child's eyes; tying the clay horse to the hilt with her bread-crock knot (Hands camera); palm flat on the anvil's forge mark.

## CORRAN - Old Corran

A bent old Brannoc farmer and neighbor who has known the Kests all their lives. Loud, cheerful, gossipy, and funny about how poor everyone is (pays in turnips, hides seed grain in the privy). The humor drains out of him when he brings the news, and his anger is the province's. Blesses by the Anvil-Father. His wife leaves heather on Halden's stone; he hints the village knew Halden better than Teren did.

- **Must have:** Sad, Neutral, Happy, Laugh, Angry, Fear.

## COLLECTOR - Fesk, Tribute-Collector

Governor Mardoc's tribute-collector for the Kest valley. A provincial clerk wearing capital airs: scented cloth under his nose, a city-cut cloak with mud to the knees, sarcasm he thinks is wit ("How quaint."). Cowardly, and also afraid in a way the player should half-pity: Mardoc hangs collectors who come back short. He names Warden Hask (M5) and the tithe wagons (M2). Calls Mardoc "His Excellency" and "the Governor".

- **Must have:** Neutral, Fear, Happy, Angry, Determined, Laugh. **Also build:** Disgust (his resting face at Brannoc).

## GUARD - Collector's Guard

Mardoc's hired muscle in green, built on the legionary rig. Short sentences, crude jokes, quick to bully and quicker to run. One is named in the lines (Duro, with the pry bar). Shared portrait set; vary by helmet.

- **Must have:** Fear, Laugh, Angry, Happy, Surprise.

## CROWD, NARRATOR, TUTORIAL

- `CROWD`: chants and one fond sigh. Show as a large banner line, not a bubble with a portrait. Emotion drives the crowd sound bed (W8) only.
- `NARRATOR`: title cards in P1 and M1, and the game title. Calm, weighty, never jokey. Voice later, or keep as text cards.
- `TUTORIAL`: control prompts. `{Move}`, `{Look}`, `{Light}`, `{Heavy}`, `{Block}`, `{Dodge}`, `{LockOn}`, `{Spell}`, `{Interact}` are replaced by the current input glyph. Never voiced.

---

## Recurring objects the scripts depend on

- **The Kest forge mark:** a hammer through a ring, with three short sparks above it. On Halden's gladius pommel and shield boss, scratched on the hypogeum wall (P1_S02_320), and in M1 on the anvil, the floor stone under the quench tub, the shield over the forge door and Halden's memorial stone.
- **The clay horse:** a lumpy, long-necked figure on a cord that everyone except Teren thinks is a dog. Tied to the gladius hilt in P1; returns in M1; loses a leg in M1_S04.
- **Gold light:** only on the Saint's bracers, under his breastplate, on his unblockable sweep, in the healing wound, and in the emperor's eyes.

## Music cues named in the scripts (for W8)

`MUS_P1_ColdOpen_Hymn`, `MUS_P1_Hypogeum`, `MUS_P1_ArenaFanfare`, `MUS_P1_ChildInTheStands`, `MUS_P1_SaintDuel`, `MUS_P1_NotToday`, `MUS_P1_Aftermath`, `MUS_M1_Title`, `MUS_M1_ForgeQuiet`, `MUS_M1_Dread`, `MUS_M1_Collectors`, `MUS_M1_FirstFight`, `MUS_M1_Aftermath`, `MUS_M1_Hook`.
