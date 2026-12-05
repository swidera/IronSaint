# P1 - The Last Bout

**Final draft, Cycle 0 (W5).** Prologue, about 30 minutes of play. Played as Halden Kest.

**What this quest must do:** make the player love Halden in 25 minutes, give the arena its swagger, then take him away while 80,000 people cheer. Peak happy beat: Halden waves to Teren in the stands (P1_S03). Peak sad beat: the same wave, from the sand, as he dies (P1_S05).

**Reading this script**

- Each line shows its line ID, speaker, emotion, non-verbal sound and camera cue, then the text, then the stage direction in brackets.
- Camera cues: `Wide` the whole space; `Two` both characters; `CloseA` close on the speaker; `CloseB` close on the listener, for a reaction while the line plays; `Hands` close on hands or a held object; `Crowd` the stands.
- `END` means the conversation stops there and gameplay (or a trigger) picks up. `BARK` lines are single-line conversations fired by combat events.
- `{Block}`, `{Dodge}` and similar are input tokens replaced by the button glyph. TUTORIAL lines are UI prompts and are not voiced.
- Flags use the build guide's `Q_<id>_<state>` form.

**Plants for later quests (do not explain them in P1):** the Kest forge mark (hammer through a ring, three sparks above it) on Halden's gladius, shield and the hypogeum wall (S11); Halden's prayer to the floor of the arena, where the gods are chained (M29, M34); "something that's owed" as his boon (M29); his Earth-craft (the Unchained keep sanctum lore); "I know whose hand it is" and the gold light that ties the Saint to the emperor (M14); the Saint asking to be hit harder (M35); the Saint keeping Halden's gladius and the clay horse (paid off in M1); the Saint's "So do I" (he remembers every face, M14 and S22).


**Line count:** 156 lines. **Flags set:** `Q_P1_Started`, `Q_P1_ForgeMarkScratched`, `Q_P1_Complete`.

---

## P1_S01 - Cold Open

| | |
|---|---|
| Scene | `P1_S01` (5 lines) |
| Location | Black screen, then painted fresco panels of the Grand Arena |
| Emotional target | Awe, with a cold edge. Short: get the player into Halden's boots fast. |
| Music cue | MUS_P1_ColdOpen_Hymn (the empire's hymn: low choir, brass held back) |
| Play time | about 1 min |

_Black. A low choir sings the empire's hymn. Painted fresco panels fade up one at a time._

`P1_S01_010` **NARRATOR** _(Neutral, Wide)_  
Every ten years, Varrum holds the Ascension Games.  
<sub>[Fresco panel 1: the Grand Arena from above, packed to the rim.] **SETS** `Q_P1_Started`</sub>

`P1_S01_020` **NARRATOR** _(Neutral, Wide)_  
Fighters bleed in every province for one chance to stand on the sand of the Grand Arena.  
<sub>[Panel 2: provincial arenas, sawdust, a body dragged away on a hook.]</sub>

`P1_S01_030` **NARRATOR** _(Neutral, Wide)_  
The last one standing may ask the emperor for anything. Anything at all.  
<sub>[Panel 3: a scarred hand reaching up toward a gilded imperial box.]</sub>

`P1_S01_040` **NARRATOR** _(Neutral, Wide)_  
For longer than most of the crowd has been alive, the last one standing has been the same man.  
<sub>[Panel 4: a huge armored figure seen from behind, greatsword point-down in the sand.]</sub>

`P1_S01_050` **NARRATOR** _(Neutral, Wide)_  
They call him the Iron Saint.  
<sub>[Hold on panel 4. The hymn swells and cuts dead. Hard cut to the hypogeum.] **END**</sub>


---

## P1_S02 - The Hypogeum

| | |
|---|---|
| Scene | `P1_S02` (55 lines) |
| Location | Tunnels under the Grand Arena: the finalist's cell, the warm-up post, the wall of names, the ramp to the gate |
| Emotional target | Warmth under dread. The player must like Halden, and laugh with him, before the gate opens. |
| Music cue | MUS_P1_Hypogeum (low strings; the crowd above heard as thunder through stone; one soft anvil note when Halden prays) |
| Play time | about 8 min |

_Torchlight. Each time the crowd above roars, dust sifts down from the ceiling. HALDEN KEST, a big provincial smith in his forties, sits on a bench wrapping his scarred hands. Beside him sit his gladius, his round shield, and a small, lumpy clay figure on a cord. VASSO, the old gatekeeper, shuffles in with a lamp._

`P1_S02_010` **VASSO** _(Neutral, Wide)_  
Up you get, Brannoc. They're raking the sand. That's the last thing before you.  
<sub>[Vasso in the doorway, lamp raised. Dust falls on a crowd roar.]</sub>

`P1_S02_020` **HALDEN** _(Neutral, grunt, CloseA)_  
They rake it before every bout?  
<sub>[Halden keeps wrapping his hand and doesn't look up.]</sub>

`P1_S02_030` **VASSO** _(Neutral, CloseA)_  
Every one. Fresh blood shows better on clean sand. The crowd likes it fresh.  
<sub>[Matter-of-fact. Not cruel, just old.]</sub>

`P1_S02_040` **HALDEN** _(Laugh, chuckle, CloseA)_  
Thoughtful of them.  
<sub>[Dry. He ties off the wrap with his teeth.]</sub>

`P1_S02_050` **HALDEN** _(Neutral, Two)_  
What do they call you, old man?  
<sub>[He looks up for the first time. Friendly.]</sub>

`P1_S02_060` **VASSO** _(Neutral, CloseA)_  
Vasso. Thirty years on this gate. Before that, I fought on the sand above it.  
<sub>[He taps the low ceiling with his lamp.]</sub>

`P1_S02_070` **HALDEN** _(Neutral, hmm, CloseB)_  
And?  

`P1_S02_080` **VASSO** _(Laugh, chuckle, CloseA)_  
And I lived. Worst luck a man can have. Now I open doors for a living.  
<sub>[Gallows humor; he enjoys the line.]</sub>

`P1_S02_090` **VASSO** _(Neutral, Hands)_  
What's that you've got there? Some Brannoc god?  
<sub>[He points his lamp at the clay figure on the bench.]</sub>

`P1_S02_100` **HALDEN** _(Tender, chuckle, Hands)_  
A horse. My little one made it. Fired it in my own forge, too, while I wasn't looking.  
<sub>[Halden picks up the figure: a lumpy, four-legged thing with a long neck. He holds it like it's made of glass.]</sub>

`P1_S02_110` **HALDEN** _(Laugh, laugh, CloseA)_  
Teren swears it's a horse. I've got eyes. That's a dog.  

`P1_S02_120` **VASSO** _(Laugh, laugh, CloseA)_  
That's a dog. A worried one.  
<sub>[Vasso leans in, squints, and laughs properly for the first time.]</sub>

`P1_S02_130` **HALDEN** _(Happy, Hands)_  
Don't say that where it can hear you. There. Now it's a war horse.  
<sub>[He knots the cord around the hilt of his gladius. The horse dangles from it.]</sub>

`P1_S02_140` **VASSO** _(Neutral, Two)_  
How old's the little one?  

`P1_S02_150` **HALDEN** _(Tender, CloseA)_  
Eight. Already wants to work the bellows. Can't lift the handle, so Teren just hangs off it like a bat.  
<sub>[He mimes it with one hand. His face is soft.]</sub>

`P1_S02_160` **VASSO** _(Laugh, chuckle, CloseA)_  
Ha. A smith in the making, then.  

`P1_S02_170` **VASSO** _(Neutral, Wide)_  
Come on. Warm your arms on the post first. Cold arms die first.  
<sub>[Vasso shuffles off down the tunnel toward a scarred wooden post. ON END: player control.] **END**</sub>

`P1_S02_180` **TUTORIAL** _(Neutral)_  
Use {Move} to walk. Push it further to run.  
<sub>[Shows when control begins. Clears after the player moves for a short while.] **END**</sub>

`P1_S02_190` **TUTORIAL** _(Neutral)_  
Use {Look} to turn the camera.  
<sub>[Shows after 180 clears.] **END**</sub>

`P1_S02_200` **TUTORIAL** _(Neutral)_  
Press {Light} for quick strikes.  
<sub>[Shows at the warm-up post.] **END**</sub>

`P1_S02_210` **HALDEN** _(Happy, grunt, CloseA)_  
Quick and light. Like tapping a rivet home.  
<sub>[BARK. Trigger: after three light hits on the post.] **END**</sub>

`P1_S02_220` **TUTORIAL** _(Neutral)_  
Press {Heavy} for a slow, heavy blow. Heavy blows break an enemy's guard.  
<sub>[Shows after 210.] **END**</sub>

`P1_S02_230` **HALDEN** _(Determined, grunt, CloseA)_  
Slow and heavy. Like drawing out a bar.  
<sub>[BARK. Trigger: first heavy hit on the post.] **END**</sub>

`P1_S02_240` **TUTORIAL** _(Neutral)_  
Mix light and heavy strikes into chains. The crowd tires of a fighter who repeats himself.  
<sub>[Shows after 230. Clears after one mixed chain.] **END**</sub>

`P1_S02_250` **VASSO** _(Laugh, chuckle, Two)_  
That post has taken a beating from every finalist in thirty years. You're the first one who made it creak.  
<sub>[Plays when the post tutorial ends. Vasso waves Halden on toward a wall covered in scratches.] **END**</sub>

`P1_S02_260` **VASSO** _(Neutral, Wide)_  
Finalists scratch their names on this wall before they go up. For luck.  
<sub>[Trigger: Halden reaches the wall of names. Hundreds of scratched names, some hundreds of years old, crowd the stone.]</sub>

`P1_S02_270` **HALDEN** _(Neutral, hmm, CloseA)_  
Does it work?  

`P1_S02_280` **VASSO** _(Neutral, Wide)_  
Look how full the wall is.  
<sub>[He lifts the lamp so the light runs across all the names. Let it land.]</sub>

`P1_S02_290` **HALDEN** _(Laugh, chuckle, CloseA)_  
Ah.  

`P1_S02_300` **HALDEN** _(Neutral, CloseA)_  
I never learned to write much. I'll leave my mark instead.  
<sub>[He draws a nail from his belt pouch. ON END: interact prompt.] **END**</sub>

`P1_S02_310` **TUTORIAL** _(Neutral)_  
Press {Interact} to scratch your mark into the wall.  
<sub>[Interact point on a clear patch of stone.] **END**</sub>

`P1_S02_320` **HALDEN** _(Neutral, Hands)_  
Hammer through a ring. Three sparks over it. Same mark as on every hinge in Brannoc.  
<sub>[Close on the wall: the Kest forge mark scratched among the names. PLANT: the forge mark. It must read clearly; S11 returns here.] **SETS** `Q_P1_ForgeMarkScratched`</sub>

`P1_S02_330` **VASSO** _(Neutral, CloseA)_  
A smith's stamp. Well. Now the wall knows who you were.  

`P1_S02_340` **HALDEN** _(Determined, CloseA)_  
Who I am, old man. The wall can wait a bit for the other one.  
<sub>[A small smile. He pockets the nail.]</sub>

`P1_S02_350` **VASSO** _(Neutral, Two)_  
What'll you ask for? If you win.  
<sub>[They walk on together.]</sub>

`P1_S02_360` **HALDEN** _(Surprise, hmm, CloseA)_  
If. You're the first one today who's said if.  

`P1_S02_370` **VASSO** _(Neutral, CloseA)_  
I'm the only one down here who's heard the Saint work.  
<sub>[He glances up at the ceiling.]</sub>

`P1_S02_380` **HALDEN** _(Neutral, CloseA)_  
Something that's owed. Has been for a long time.  
<sub>[Quiet, careful. He chooses the words. HINT ONLY: Halden's boon.]</sub>

`P1_S02_390` **VASSO** _(Neutral, hmm, CloseA)_  
Owed to you?  

`P1_S02_400` **HALDEN** _(Laugh, chuckle, CloseA)_  
To a lot of folk. Some of them even older than you.  
<sub>[He covers it with a joke.]</sub>

`P1_S02_410` **VASSO** _(Laugh, laugh, CloseA)_  
Nothing's older than me, Brannoc. Not down here.  

`P1_S02_420` **HALDEN** _(Tender, Hands)_  
Anvil-Father. Hold on. It won't be long now.  
<sub>[Halden kneels and lays his palm flat on the floor stones, like a man feeling for a heartbeat. One soft anvil note in the score, deep under the floor. HINT ONLY: the gods are chained under this arena.]</sub>

`P1_S02_430` **VASSO** _(Surprise, hmm, CloseA)_  
Hold on? Who's holding on?  

`P1_S02_440` **HALDEN** _(Laugh, chuckle, CloseA)_  
Me, old man. I'm asking him to hold on to me.  
<sub>[He gets up, dusting his knee. Easy cover.]</sub>

`P1_S02_450` **HALDEN** _(Sad, Two)_  
You've opened that gate for a lot of fathers, I expect.  
<sub>[They reach the foot of the ramp. Daylight leaks under the gate above. The jokes drain out of him.]</sub>

`P1_S02_460` **VASSO** _(Neutral, CloseA)_  
Fathers, mothers, whole families. The sand doesn't ask.  

`P1_S02_470` **HALDEN** _(Fear, CloseA)_  
If it goes the other way, it's not the dying I mind. Six is young. Will Teren even remember my face?  
<sub>[The real fear, said plainly for the only time. He looks at the clay horse.]</sub>

`P1_S02_480` **VASSO** _(Tender, CloseA)_  
They remember. Not the face, maybe. A voice. The smell of the smoke on you. Something always stays.  
<sub>[Vasso puts a hand on Halden's arm. The first time he touches him.]</sub>

`P1_S02_490` **HALDEN** _(Determined, CloseA)_  
Then I'd better give the little one something worth keeping.  
<sub>[PLANT: this is why he waves the way he does in S03.]</sub>

`P1_S02_500` **HALDEN** _(Neutral, Two)_  
And if it does go wrong, the sword goes home? To Brannoc?  

`P1_S02_510` **VASSO** _(Sad, CloseA)_  
It goes to the winner. Spoils. The Saint's people sell it on, most times.  
<sub>[PLANT: the gladius should never have come home. In M1, it has.]</sub>

`P1_S02_520` **HALDEN** _(Sad, sigh, Hands)_  
Ah. Pity. It's a good sword. I made it.  
<sub>[He turns the gladius once in his hand; the horse swings.]</sub>

`P1_S02_530` **VASSO** _(Neutral, Wide)_  
That's the sand raked. Up the ramp, Brannoc. Walk slow. Let them get a look at you.  
<sub>[A huge roar above; dust pours. ON END: player walks up the ramp to the gate.] **END**</sub>

`P1_S02_540` **VASSO** _(Tender, CloseA)_  
Brannoc. I hope you carry that dog back down this ramp yourself.  
<sub>[Trigger: Halden reaches the gate. Vasso calls after him from the foot of the ramp.]</sub>

`P1_S02_550` **HALDEN** _(Laugh, laugh, CloseA)_  
It's a horse.  
<sub>[He doesn't turn round, just lifts the gladius so the horse swings. Gate chains begin to grind. Go straight into P1_S03.] **GOES TO** `P1_S03_010`</sub>


---

## P1_S03 - The Gate

| | |
|---|---|
| Scene | `P1_S03` (31 lines) |
| Location | Grand Arena floor and stands, noon. Gallo on the speaker's tower at the midline. The imperial box gilded above. |
| Emotional target | Awe, then joy. The peak happy beat: love seen through a child's eyes, and 80,000 people sharing it for a moment. |
| Music cue | MUS_P1_ArenaFanfare (brass and crowd) into MUS_P1_ChildInTheStands (the forge theme, full and warm, the only time we hear it this way in P1) |
| Play time | about 6 min |

_The gate grinds up. White light. Eighty thousand voices hit like weather. Halden walks out onto clean, raked sand. GALLO THE GOLDEN-VOICED stands on his tower in gold-trimmed robes, arms wide, loving every second._

`P1_S03_010` **GALLO** _(Happy, shout, Crowd)_  
CITIZENS OF VARRUM! Senators! Augurs! And you lot in the cheap seats, staring at the back of a column!  
<sub>[Arms wide. A showman at the top of his game.]</sub>

`P1_S03_020` **GALLO** _(Laugh, laugh, CloseA)_  
I am Gallo the Golden-Voiced! And yes, it's real gold. I gargle it every morning.  
<sub>[He taps his throat.]</sub>

`P1_S03_030` **GALLO** _(Happy, CloseA)_  
Ten years we've waited! Ten years of heats and beasts and bouts, and a truly upsetting number of funerals!  

`P1_S03_040` **GALLO** _(Happy, shout, Crowd)_  
And it all comes down to today! The final of the Ascension Games!  
<sub>[The crowd roars. Banners drop along the upper tiers.]</sub>

`P1_S03_050` **GALLO** _(Happy, CloseA)_  
From the grey, wet and deeply unfashionable province of Brannoc...  
<sub>[Big comic pause. Scattered boos and laughs.]</sub>

`P1_S03_060` **GALLO** _(Laugh, laugh, CloseA)_  
He shoes horses! He mends ploughs! This season he has killed nine men and fixed the hinges on their coffins after!  

`P1_S03_070` **GALLO** _(Happy, shout, Crowd)_  
The blacksmith they couldn't bend! HALDEN KEST, THE HAMMER OF BRANNOC!  
<sub>[The roar peaks. Halden squints into the light.]</sub>

`P1_S03_080` **HALDEN** _(Surprise, hmm, CloseA)_  
Anvil-Father. That's a lot of people.  
<sub>[To himself. A small, honest laugh at the size of it. ON END: player control.] **END**</sub>

`P1_S03_090` **TUTORIAL** _(Neutral)_  
Walk to the center of the arena. Use {Look} to search the stands.  
<sub>[Player walks to the center mark. The wave scene triggers when the camera finds the marked section of stands, or on reaching the center.] **END**</sub>

`P1_S03_100` **HALDEN** _(Happy, gasp, Crowd)_  
There. There you are.  
<sub>[Camera finds them, forty rows up: a small child standing on a bench, and beside the child a woman gripping the rail.]</sub>

`P1_S03_110` **TEREN_CHILD** _(Happy, shout, Crowd)_  
DA! DA! UP HERE!  
<sub>[Teren, age eight, on tiptoe on the bench, both arms windmilling. Halden can't hear this over the roar; the player can.]</sub>

`P1_S03_120` **HALDEN** _(Laugh, shout, CloseA)_  
TEREN! I SEE YOU!  
<sub>[He waves with both arms, huge, like a fool. PLANT: Teren will remember this wave and not his face (M1).]</sub>

`P1_S03_130` **HALDEN** _(Laugh, laugh, Wide)_  
Oof! Knocked flat by a wave! Gods, you're strong!  
<sub>[He staggers back clutching his chest as if bowled over, and nearly falls. Up in the stands the child doubles over laughing.]</sub>

`P1_S03_140` **GALLO** _(Laugh, laugh, CloseA)_  
Oh, look at this. Look at this, citizens! The Hammer of Brannoc is waving at someone!  
<sub>[Gallo leans out over his rail, delighted.]</sub>

`P1_S03_150` **GALLO** _(Tender, CloseA)_  
Is that your little one up there, blacksmith?  
<sub>[Halden nods, grinning, and raises the gladius so the clay horse swings toward the stands.]</sub>

`P1_S03_160` **GALLO** _(Happy, Hands)_  
He's holding up... a dog? A little dog on his sword, citizens! Eighty thousand people, and he's found the one that matters!  
<sub>[Close on the clay horse spinning on its cord in the sunlight.]</sub>

`P1_S03_170` **CROWD** _(Happy, Crowd)_  
Ahhhhh!  
<sub>[Eighty thousand people sigh fondly at once. The child, stunned, hides behind the woman's skirts, then peeks out.]</sub>

`P1_S03_180` **GALLO** _(Laugh, sob, CloseA)_  
Somebody hand me a cloth. I've got sand in both eyes.  
<sub>[A fake sob, dabbing his eyes with his sleeve. Big laugh from the crowd.]</sub>

`P1_S03_190` **HALDEN** _(Tender, CloseB)_  
Wenna.  
<sub>[Quietly. His eyes move to the woman beside the child. WENNA does not wave. She grips the rail and nods once. He nods back. Her face: love, dread, and something like guilt. HINT ONLY: she knows what he came here to do.]</sub>

`P1_S03_200` **GALLO** _(Neutral, CloseA)_  
And now. Now, citizens. You know him. Your fathers knew him.  
<sub>[The comedy drops out of his voice. The crowd hushes.]</sub>

`P1_S03_210` **GALLO** _(Neutral, CloseA)_  
Your grandfathers knew him too, if they were rich enough to get a seat.  

`P1_S03_220` **GALLO** _(Laugh, chuckle, CloseA)_  
Two hundred and six bouts. Two hundred and six wins. Never beaten, never cut, and never once laughed at one of my jokes.  

`P1_S03_230` **GALLO** _(Happy, shout, Crowd)_  
Champion of the Throne! THE IRON SAINT!  

`P1_S03_240` **CROWD** _(Happy, shout, Crowd)_  
IRON! IRON! IRON!  
<sub>[The far gate rises. THE IRON SAINT walks out: huge, scarred armor, a greatsword dragged in a furrow behind him. Iron bracers on both wrists; a thin line of gold glows at the edge of each, like heat under a crust. He does not look at the crowd.]</sub>

`P1_S03_250` **GALLO** _(Laugh, chuckle, CloseA)_  
He doesn't wave. He's never waved. We asked him to, once. We don't ask any more.  

`P1_S03_260` **GALLO** _(Happy, Wide)_  
By tradition, the challenger names his boon before the eyes of His Radiance!  
<sub>[Camera on the imperial box: EMPEROR VAELIUS, younger than the player will meet him, lounging, eating figs. A faint gold shimmer in his eyes. He does not speak.]</sub>

`P1_S03_270` **GALLO** _(Happy, CloseA)_  
So, blacksmith! What will you ask for? Gold? Land? A nicer province?  

`P1_S03_280` **HALDEN** _(Determined, CloseA)_  
I'll ask for it when I've won it.  
<sub>[Shouted up to the tower. Plain, no show. HINT ONLY: he won't say it in front of the emperor.]</sub>

`P1_S03_290` **GALLO** _(Laugh, laugh, CloseA)_  
Oh! Modesty! From a Brannoc man! Odds-men, scratch your tablets!  
<sub>[The crowd laughs. In the box, Vaelius stops eating for a moment and looks at Halden.]</sub>

`P1_S03_300` **GALLO** _(Laugh, chuckle, CloseA)_  
And the Saint, as always, asks for nothing at all. Saves His Radiance a fortune.  

`P1_S03_310` **GALLO** _(Happy, shout, Crowd)_  
His Radiance gives the sign! Let the final of the Ascension Games... BEGIN!  
<sub>[Vaelius lifts two fingers. Horns. The roar falls away in the mix as the two fighters close in.] **GOES TO** `P1_S04_010`</sub>


---

## P1_S04 - The Last Bout

| | |
|---|---|
| Scene | `P1_S04` (34 lines) |
| Location | Grand Arena floor |
| Emotional target | Fun and swagger, then real hope. The player should believe Halden can win. |
| Music cue | MUS_P1_SaintDuel (combat stems that rise with Crowd Favor) |
| Play time | about 8 min |

_The two men circle. The crowd noise drops to a hum under them, so the next exchange feels private._

`P1_S04_010` **SAINT** _(Neutral, CloseA)_  
Brannoc.  
<sub>[Low, flat, tired. He does not raise his sword yet.]</sub>

`P1_S04_020` **HALDEN** _(Neutral, CloseA)_  
Saint.  

`P1_S04_030` **SAINT** _(Neutral, CloseA)_  
You waved at someone.  

`P1_S04_040` **HALDEN** _(Tender, CloseA)_  
My little one.  

`P1_S04_050` **SAINT** _(Sad, CloseA)_  
Then don't look up there while we do this. It makes it worse.  
<sub>[He says it like advice from long experience. PLANT: he turns this around in S05.]</sub>

`P1_S04_060` **HALDEN** _(Determined, grunt, CloseB)_  
Worse for me, or for you?  
<sub>[Close on the Saint. For a moment, he has no answer.]</sub>

`P1_S04_070` **SAINT** _(Neutral, CloseA)_  
Raise your shield.  
<sub>[He lifts the greatsword. The fight begins. ON END: combat.] **END**</sub>

`P1_S04_080` **TUTORIAL** _(Neutral)_  
Press {LockOn} to lock on to the Saint.  
<sub>[Shows at fight start.] **END**</sub>

`P1_S04_090` **TUTORIAL** _(Neutral)_  
Hold {Block} to raise your shield. It stops blows from the front. No timing needed.  
<sub>[Shows as the Saint winds up his first overhead blow. Brief slow-down until the player holds block.] **END**</sub>

`P1_S04_100` **TUTORIAL** _(Neutral)_  
Each blocked blow costs stamina. If your stamina runs dry, your guard breaks.  
<sub>[Shows after the first blocked hit.] **END**</sub>

`P1_S04_110` **HALDEN** _(Laugh, grunt, CloseA)_  
Hah! Like catching a hammer. Hurts about the same.  
<sub>[BARK. Trigger: first blocked hit.] **END**</sub>

`P1_S04_120` **SAINT** _(Neutral, CloseA)_  
Good. Again.  
<sub>[BARK. Trigger: third blocked hit. Like a trainer, not an enemy.] **END**</sub>

`P1_S04_130` **TUTORIAL** _(Neutral)_  
Glowing blows can't be blocked. Press {Dodge} to roll clear.  
<sub>[Shows on the Saint's first sweeping blow: the greatsword's edge shimmers gold on the wind-up. That gold is the only saturated gold on screen.] **END**</sub>

`P1_S04_140` **TUTORIAL** _(Neutral)_  
Dodge through an attack and the crowd will love you for it.  
<sub>[Shows after the first successful dodge.] **END**</sub>

`P1_S04_150` **HALDEN** _(Laugh, laugh, CloseA)_  
Missed me! I've shod angrier mules than you.  
<sub>[BARK. Trigger: first dodge through a gold blow.] **END**</sub>

`P1_S04_160` **TUTORIAL** _(Neutral)_  
Press {Spell} to cast Stoneskin. Stone covers your body and soaks up blows for a few heartbeats.  
<sub>[Shows as the Saint begins his first flurry.] **END**</sub>

`P1_S04_170` **TUTORIAL** _(Neutral)_  
Spells cost Focus. Landing blows fills it again.  
<sub>[Shows after the first Stoneskin.] **END**</sub>

`P1_S04_180` **GALLO** _(Surprise, gasp, CloseA)_  
Burning Eye's balls! Is that Earth-craft? On my sand?  
<sub>[Trigger: first Stoneskin cast. Gallo nearly drops off his tower.]</sub>

`P1_S04_190` **GALLO** _(Laugh, laugh, CloseA)_  
Where does a man who shoes horses learn sanctum tricks? The augurs will want a word, blacksmith!  
<sub>[In the box, an augur in white leans to whisper to the emperor.]</sub>

`P1_S04_200` **HALDEN** _(Laugh, shout, CloseA)_  
My grandmother was a very stubborn woman!  
<sub>[Shouted up mid-fight. Cover story. HINT ONLY: the Unchained keep sanctum lore alive.] **END**</sub>

`P1_S04_210` **GALLO** _(Happy, shout, Crowd)_  
He holds! Like a barn door in a gale!  
<sub>[BARK. Trigger: blocked hit (pool A, first use).] **END**</sub>

`P1_S04_220` **GALLO** _(Laugh, laugh, Crowd)_  
That shield was made by a man who knows exactly what a hammer feels like!  
<sub>[BARK. Trigger: blocked hit (pool A, second use).] **END**</sub>

`P1_S04_230` **GALLO** _(Happy, shout, Crowd)_  
Over the blade! Gods, the man has knees like a mountain goat!  
<sub>[BARK. Trigger: dodge through an attack.] **END**</sub>

`P1_S04_240` **GALLO** _(Laugh, gasp, Crowd)_  
Oof! I felt that one up here! Somebody count the blacksmith's teeth!  
<sub>[BARK. Trigger: Halden takes a heavy hit.] **END**</sub>

`P1_S04_250` **GALLO** _(Surprise, shout, Crowd)_  
The Saint is cut! The Saint is CUT! Somebody carve the date in marble!  
<sub>[BARK. Trigger: first damage to the Saint.] **END**</sub>

`P1_S04_260` **SAINT** _(Determined, CloseA)_  
Harder.  
<sub>[BARK. Trigger: Halden's first heavy hit lands. Quiet, almost pleading; only Halden can hear. HINT ONLY: the Saint wants it to end.] **END**</sub>

`P1_S04_270` **HALDEN** _(Determined, CloseA)_  
Anvil-Father, steady my hand.  
<sub>[BARK. Trigger: Halden below half health.] **END**</sub>

`P1_S04_280` **CROWD** _(Happy, shout, Crowd)_  
BRAN-NOC! BRAN-NOC! BRAN-NOC!  
<sub>[BARK. Trigger: Crowd Favor passes 50. The chant spreads around the bowl.] **END**</sub>

`P1_S04_290` **GALLO** _(Laugh, laugh, Crowd)_  
Listen to them! They're singing for Brannoc! I didn't know half of you could find Brannoc on a map!  
<sub>[BARK. Trigger: plays after 280.] **END**</sub>

`P1_S04_300` **GALLO** _(Happy, Crowd)_  
The Hammer of Brannoc! The Anvil-Armed! The Bellows of the North! I'll have a better name for him by the next bell!  
<sub>[BARK. Trigger: Halden lands a long combo.] **END**</sub>

`P1_S04_310` **GALLO** _(Surprise, shout, Crowd)_  
I don't believe it. The Saint is giving ground! Citizens, the Saint is giving GROUND!  
<sub>[BARK. Trigger: the Saint drops below a quarter health. Crowd on its feet.] **END**</sub>

`P1_S04_320` **HALDEN** _(Determined, grunt, CloseA)_  
Come on, Saint. You're not iron. Nobody's iron.  
<sub>[BARK. Trigger: plays after 310.] **END**</sub>

`P1_S04_330` **SAINT** _(Sad, CloseA)_  
Harder, Brannoc. Finish it.  
<sub>[The Saint is staggered and on one knee, guard open. He looks straight at Halden. On replay this should be unbearable.]</sub>

`P1_S04_340` **TUTORIAL** _(Neutral)_  
The Saint is open. Press {Heavy} to strike the killing blow.  
<sub>[Slow-down until the player presses Heavy. The finisher plays into P1_S05.] **END**</sub>


---

## P1_S05 - Not Today

| | |
|---|---|
| Scene | `P1_S05` (21 lines) |
| Location | Grand Arena floor |
| Emotional target | Hope, then the floor drops away. Halden's death must be quiet, personal, and seen through the child. |
| Music cue | MUS_P1_NotToday (on the killing blow, music and crowd cut to silence; a single held low string and a slow drum like a heartbeat; for the wave, the forge theme returns on one instrument; on the death, one anvil strike) |
| Play time | about 5 min |

_The killing blow. Halden drives the gladius up under the Saint's arm, deep into his chest. The Saint drops to both knees. Silence. Eighty thousand people hold their breath._

`P1_S05_010` **GALLO** _(Surprise, gasp, CloseA)_  
He's in. Gods below... the blacksmith is in.  
<sub>[Barely above a whisper, and still the whole arena hears it.]</sub>

`P1_S05_020` **HALDEN** _(Sad, Two)_  
Rest now, Saint.  
<sub>[He means it kindly. He lets go of the hilt and steps back. Hold two beats of silence.]</sub>

`P1_S05_030` **SAINT** _(Sad, sigh, CloseA)_  
Not today.  
<sub>[Gold light pours from the wound; threads of it knit the flesh shut. In the imperial box, Vaelius flinches and presses a hand to his own chest, and the gold in his eyes flares. The Saint does not look at Halden. He looks up at the box. HINT ONLY: the bond (M14).]</sub>

`P1_S05_040` **SAINT** _(Grief, CloseA)_  
It's never today.  

`P1_S05_050` **HALDEN** _(Fear, gasp, CloseA)_  
No. No, I felt it go in.  

`P1_S05_060` **SAINT** _(Neutral, Hands)_  
Pick it up. They won't let you die on your knees.  
<sub>[He draws Halden's gladius out of his own chest and holds it out to Halden, hilt first. The clay horse swings on its cord between them.]</sub>

`P1_S05_070` **GALLO** _(Happy, shout, Crowd)_  
HE RISES! Citizens, the Saint RISES! As he always rises!  
<sub>[Sound slams back in. The crowd explodes.]</sub>

`P1_S05_080` **CROWD** _(Happy, shout, Crowd)_  
IRON! IRON! IRON!  
<sub>[ON END: combat resumes. Scripted loss, about a minute. Halden's blows do nothing now; his Stoneskin shatters; the Saint is patient and unstoppable.] **END**</sub>

`P1_S05_090` **HALDEN** _(Fear, grunt, CloseA)_  
Come on. Come on!  
<sub>[BARK. Trigger: the Saint ignores Halden's first hit after rising.] **END**</sub>

`P1_S05_100` **HALDEN** _(Fear, pain, CloseA)_  
Anvil's teeth, it's like hitting a mountain.  
<sub>[BARK. Trigger: Stoneskin shatters. Then the Saint disarms him; the gladius spins away across the sand and Halden falls.] **END**</sub>

`P1_S05_110` **GALLO** _(Happy, shout, Crowd)_  
Down goes the Hammer! The Saint stands, as the Saint will always stand!  
<sub>[Trigger: Halden falls. Cinematic from here to the end of P1.]</sub>

`P1_S05_120` **GALLO** _(Happy, Wide)_  
Your Radiance! The blacksmith fought well! What says the throne?  
<sub>[All eyes on the box.]</sub>

`P1_S05_130` **GALLO** _(Neutral, shout, Crowd)_  
The throne has spoken!  
<sub>[Vaelius, bored, closes his fist. Gold flickers in his eyes. The crowd's roar doubles.]</sub>

`P1_S05_140` **CROWD** _(Happy, shout, Crowd)_  
IRON! IRON! IRON!  
<sub>[The Saint stands over Halden with the greatsword raised. His arms tremble. A thin seam of gold flares under his breastplate and at his bracers, as if something is pulling on him. His jaw is locked. He hesitates.]</sub>

`P1_S05_150` **HALDEN** _(Tender, chuckle, CloseA)_  
Go on. It's all right.  
<sub>[Blood on his teeth. He is looking at the Saint, not afraid of him.]</sub>

`P1_S05_160` **HALDEN** _(Tender, CloseB)_  
I know whose hand it is.  
<sub>[Close on the Saint: shock. No one has ever said this to him. HINT ONLY: Halden knows the Saint is bound.]</sub>

`P1_S05_170` **SAINT** _(Sad, CloseA)_  
Then don't look at me. Look at them.  
<sub>[The Saint tips his head toward the stands. The turn on his line in S04: now he is giving Halden the only thing he can.]</sub>

`P1_S05_180` **HALDEN** _(Tender, Crowd)_  
There you are.  
<sub>[Halden turns his head on the sand and finds the child in the stands. Slowly, he lifts one scarred hand and waves. The forge theme enters on a single instrument.]</sub>

`P1_S05_190` **TEREN_CHILD** _(Happy, Crowd)_  
Da!  
<sub>[Teren waves back, small and uncertain, smiling because Da is waving. Beside the child, Wenna has both hands over her mouth.]</sub>

`P1_S05_200` **HALDEN** _(Tender, Hands)_  
The forge remembers.  
<sub>[A breath, not a voice. Close on his raised hand, fingers open. Then: Wenna's hand covers the child's eyes. Cut to black on the blow. One anvil strike in the score. Then the crowd erupts.]</sub>

`P1_S05_210` **SAINT** _(Grief, CloseA)_  
So do I.  
<sub>[The Saint kneels beside the body. Very quiet; only we hear it. He closes Halden's eyes with two fingers. HINT ONLY: he remembers every face (M14, S22).] **END**</sub>


---

## P1_S06 - The Crowd Cheers

| | |
|---|---|
| Scene | `P1_S06` (10 lines) |
| Location | Grand Arena: the sand, the speaker's tower, the stands |
| Emotional target | Grief turned to injustice. The crowd's joy is the wound. End on the child. |
| Music cue | MUS_P1_Aftermath (the crowd bed at full roar; under it, the forge theme on one low string, out of time with the cheering) |
| Play time | about 2 min |

`P1_S06_010` **GALLO** _(Happy, laugh, Crowd)_  
THE IRON SAINT! Two hundred and seven bouts! Two hundred and seven wins!  
<sub>[Wide on the cheering bowl. Flowers and coins rain onto the sand.]</sub>

`P1_S06_020` **GALLO** _(Laugh, laugh, CloseA)_  
And give it up for the blacksmith from Brannoc, citizens! He came, he saw, he... well. He came!  
<sub>[The crowd laughs and cheers. It must sound like a good time.]</sub>

`P1_S06_030` **GALLO** _(Happy, shout, Crowd)_  
The boon goes unclaimed for another ten years! Bread and wine at the north gates, courtesy of His Radiance!  

`P1_S06_040` **CROWD** _(Happy, shout, Crowd)_  
VAELIUS! VAELIUS! VAELIUS!  
<sub>[The emperor rises in his box and lifts his hands. Gold light catches in his eyes. The chant moves from the Saint to the throne. PLANT: the crowd motif.]</sub>

`P1_S06_050` **GALLO** _(Happy, shout, CloseA)_  
There's your trophy, Saint! Hold it up! Hold it up for them!  
<sub>[The Saint picks up Halden's gladius. Close on his hands: the forge mark on the pommel, the clay horse on its cord. He winds the cord carefully around the hilt so the horse won't fall. He does not hold it up. PLANT: he keeps the sword (paid off in M1).]</sub>

`P1_S06_060` **GALLO** _(Laugh, chuckle, CloseA)_  
No? No. He never does. Saves his arm for the next poor fool.  
<sub>[The Saint walks out through his gate with the gladius held low.]</sub>

`P1_S06_070` **GALLO** _(Sad, sigh, CloseA)_  
Shame. I liked the blacksmith.  
<sub>[Off the speaking-horn, to nobody, as Gallo turns from the crowd for a moment. The only quiet voice in the arena. Then he spins back, arms wide, golden again.]</sub>

`P1_S06_080` **TEREN_CHILD** _(Fear, Crowd)_  
Ma? Why's Da lying down?  
<sub>[In the stands, the child has pulled Wenna's hand away and is looking down at the sand.]</sub>

`P1_S06_090` **WENNA** _(Grief, sob, CloseA)_  
Look at me, little one. Don't look down there. Just look at me.  
<sub>[She turns the child's face into her shoulder. Her grief is real; her surprise is not. Something in her face says she knew this could be the price. HINT ONLY (S2).]</sub>

`P1_S06_100` **NARRATOR** _(Neutral, Wide)_  
VARRUM: THE IRON SAINT  
<sub>[Cut to black on the forge theme's last note. Title card. Then load M1.] **SETS** `Q_P1_Complete` **END**</sub>

