# M1 - Twelve Winters

**Final draft, Cycle 0 (W5).** First Act 1 quest, about 20 minutes of play. Played as Teren Kest, now an adult.

**What this quest must do:** feel like a real mother and child before anything happens to them; show Brannoc starving to pay for the Games; put Halden's gladius and shield in Teren's hands for the first fight; send Teren toward the tithe wagons (M2).

**Reading this script**

- Each line shows its line ID, speaker, emotion, non-verbal sound and camera cue, then the text, then the stage direction in brackets.
- Camera cues: `Wide` the whole space; `Two` both characters; `CloseA` close on the speaker; `CloseB` close on the listener, for a reaction while the line plays; `Hands` close on hands or a held object; `Crowd` not used in M1.
- `END` means the conversation stops there and gameplay (or a trigger) picks up. `BARK` lines are single-line conversations fired by events. `REQUIRES` lines are skipped unless the flag is set.
- Teren can be either body preset. No line refers to Teren as he, she, son, daughter, boy, girl, lad or lass. Wenna calls Teren "child" or "love"; others say "Kest", "young Kest" or "smith".
- Flags use the build guide's `Q_<id>_<state>` form. The small player choice sets one of `Q_M1_ToldWennaTruth`, `Q_M1_LiedToWenna` or `Q_M1_DeflectedWenna`, and Wenna remembers it in M1_S06.

**Plants and payoffs:** the clay horse (P1) comes home tied to the gladius: someone in Caelestra sent it back (the Saint, revealed later). "The forge remembers" is shown to be Halden's own saying. The forge mark is on the anvil, the floor stone under the quench tub (M3's hidden yard), the shield over the door and Halden's memorial stone. Wenna's last line points at S2 ("I gave you one already"). Fesk names Warden Hask (M5).


**Line count:** 165 lines. **Flags set:** `Q_M1_Started`, `Q_M1_ToldWennaTruth`, `Q_M1_LiedToWenna`, `Q_M1_DeflectedWenna`, `Q_M1_FathersGladius`, `Q_M1_Complete`.

---

## M1_S01 - Twelve Winters

| | |
|---|---|
| Scene | `M1_S01` (2 lines) |
| Location | Title card over the grey-green hills of Brannoc, in rain |
| Emotional target | Quiet. Time has passed; nothing has healed. |
| Music cue | MUS_M1_Title (the forge theme, solo and slow) |
| Play time | about 0.5 min |

`M1_S01_010` **NARRATOR** _(Neutral, Wide)_  
Brannoc. Twelve winters later.  
<sub>[Painted panel: grey-green hills in drizzle, a thin line of smoke from one forge chimney.] **SETS** `Q_M1_Started`</sub>

`M1_S01_020` **NARRATOR** _(Neutral, Wide)_  
The Games still come round. The tribute still goes to the capital. And the Kest forge still burns, most days.  
<sub>[Dissolve to the forge at dawn.] **END**</sub>


---

## M1_S02 - The Forge at Dawn

| | |
|---|---|
| Scene | `M1_S02` (68 lines) |
| Location | Kest forge and yard, Brannoc. Grey drizzle. An open-sided smithy under a sod roof, a small stone house behind it. |
| Emotional target | Love spoken through chores and insults. A mother and child who know each other completely and cannot say the one thing. No combat, no objective. |
| Music cue | MUS_M1_ForgeQuiet (the forge theme, sparse, under rain and real hammer strikes) |
| Play time | about 8 min |

_Dawn and drizzle. TEREN KEST, now an adult, hammers a ploughshare at the anvil. WENNA KEST, in her fifties, grey-streaked and lean as a nail, works the bellows without looking. They move around each other like two people who have shared one small room for twelve years._

_**Gameplay:** Teren is free to work and wander the forge and yard. Pressing {Light} at the anvil strikes the iron (no score, no objective marker). The conversation runs on its own as the player works. Four optional objects play short exchanges when examined (lines 900 to 990)._

`M1_S02_010` **WENNA** _(Neutral, CloseA)_  
You're hitting that like it owes you money.  
<sub>[Wenna at the bellows, not looking up.]</sub>

`M1_S02_020` **TEREN** _(Neutral, grunt, CloseA)_  
Everything in Brannoc owes somebody money.  
<sub>[Teren keeps hammering.]</sub>

`M1_S02_030` **WENNA** _(Neutral, scoff, CloseA)_  
Clever. Clever doesn't draw out iron. Again.  

`M1_S02_040` **WENNA** _(Neutral, hmm, CloseA)_  
Better. Now you're hitting it like it owes me money.  
<sub>[Plays after Teren's next strike.]</sub>

`M1_S02_060` **WENNA** _(Neutral, Two)_  
Show me your hands.  
<sub>[She stops the bellows.]</sub>

`M1_S02_090` **TEREN** _(Neutral, sigh, Hands)_  
There. Happy?  
<sub>[Teren holds out both palms: blistered, two blisters split open and raw. PLANT: the hands motif.]</sub>

`M1_S02_100` **WENNA** _(Sad, Hands)_  
Gods below. You've split them again.  
<sub>[She takes a crock of goose fat from the shelf.]</sub>

`M1_S02_110` **WENNA** _(Tender, Hands)_  
Hold still.  
<sub>[She works the grease into Teren's palms with her thumbs. Firm, not gentle, and careful all the same.]</sub>

`M1_S02_120` **TEREN** _(Neutral, pain, CloseA)_  
Ah! That stings!  

`M1_S02_130` **WENNA** _(Laugh, chuckle, CloseA)_  
Good. Means you're still alive. Some mornings I have to check.  

`M1_S02_140` **WENNA** _(Neutral, Hands)_  
Eat.  
<sub>[She breaks the last heel of bread in two and presses the larger half on Teren.]</sub>

`M1_S02_150` **TEREN** _(Neutral, hmm, CloseA)_  
That's the bigger half.  

`M1_S02_160` **WENNA** _(Neutral, CloseA)_  
They're the same.  

`M1_S02_170` **TEREN** _(Neutral, CloseA)_  
One's twice the size of the other. Have you eaten?  

`M1_S02_180` **WENNA** _(Neutral, CloseA)_  
Before you were up.  

`M1_S02_190` **TEREN** _(Laugh, scoff, CloseA)_  
Liar. The cloth's still on the crock. You tie it in that daft knot every night.  

`M1_S02_200` **WENNA** _(Angry, CloseA)_  
It is not a daft knot. Eat the bread, Teren.  
<sub>[PLANT: the knot. She uses it again in M1_S06.]</sub>

`M1_S02_210` **TEREN** _(Determined, Hands)_  
There. Now they're the same.  
<sub>[Teren tears the big half in two and slaps one piece down on the anvil beside Wenna's hand.]</sub>

`M1_S02_220` **WENNA** _(Neutral, sigh, CloseA)_  
Stubborn as a split hoof. You get that from your...  
<sub>[She stops dead. The word she nearly said hangs there.]</sub>

`M1_S02_230` **WENNA** _(Neutral, CloseA)_  
...from the goats.  

`M1_S02_240` **TEREN** _(Laugh, laugh, CloseA)_  
We haven't kept goats in six winters.  

`M1_S02_250` **WENNA** _(Laugh, chuckle, CloseA)_  
Then it keeps, doesn't it.  
<sub>[She eats the bread. A small win; let it sit.]</sub>

`M1_S02_260` **TEREN** _(Sad, CloseB)_  
You were going to say Da.  
<sub>[Close on Wenna. Her jaw tightens.]</sub>

`M1_S02_270` **WENNA** _(Neutral, CloseA)_  
Eat your bread.  

`M1_S02_280` **TEREN** _(Angry, CloseA)_  
Twelve winters, Ma. You've never once said his name in this house.  

`M1_S02_290` **WENNA** _(Angry, CloseA)_  
Then you know how it's said in this house.  
<sub>[Cold and final. She goes back to the bellows. Long silence: only rain and the fire breathing. Hold it.]</sub>

`M1_S02_300` **TEREN** _(Sad, CloseA)_  
I can't remember his face any more. Did you know that?  
<sub>[Quietly, to the fire, not to her.]</sub>

`M1_S02_310` **TEREN** _(Sad, Hands)_  
I remember his hands. Big, scarred, burns all over them like freckles. And him waving at me. That's all I've got left.  
<sub>[Teren looks at their own split palms. PAYOFF: the wave from P1.]</sub>

`M1_S02_320` **WENNA** _(Grief, CloseA)_  
Both arms. He waved with both arms, like a great fool.  
<sub>[Her hand stops on the bellows. She does not turn round. Her eyes are shut.]</sub>

`M1_S02_330` **WENNA** _(Neutral, sigh, CloseA)_  
Work the iron. It's losing its heat.  
<sub>[She starts the bellows again, harder than she needs to.]</sub>

`M1_S02_340` **WENNA** _(Neutral, hmm, CloseA)_  
You rushed the heat. Do it again. The forge remembers a lazy blow.  
<sub>[Teren rushes the quench; the iron hisses and warps. PAYOFF: Halden's dying words were his everyday saying.]</sub>

`M1_S02_350` **TEREN** _(Surprise, CloseB)_  
He used to say that.  
<sub>[Close on Wenna. She freezes.]</sub>

`M1_S02_360` **WENNA** _(Neutral, CloseA)_  
Every smith in Varrum says that.  

`M1_S02_390` **TEREN** _(Neutral, CloseA)_  
What did he mean by it?  

`M1_S02_400` **WENNA** _(Neutral, CloseA)_  
He meant fix your heat.  
<sub>[She doesn't look up.]</sub>

`M1_S02_410` **TEREN** _(Neutral, hmm, Hands)_  
His mark's on everything here. The anvil, the tongs, the hinges. Even the floor stone under the quench tub.  
<sub>[Teren rubs a thumb over the stamp on the anvil: a hammer through a ring, three sparks above it. Camera drifts to the flagstone under the tub, which carries the same mark. PLANT: M3's hidden yard.]</sub>

`M1_S02_420` **WENNA** _(Fear, CloseA)_  
Charcoal's low. Fetch some from the shed.  
<sub>[Too quickly. She has seen where Teren's eyes went.]</sub>

`M1_S02_430` **TEREN** _(Neutral, sigh, CloseA)_  
Fine. Charcoal.  
<sub>[ON END: Teren walks to the shed and back (free movement). Triggers 450 on return.] **END**</sub>

`M1_S02_450` **WENNA** _(Surprise, hmm, CloseA)_  
Thirteen. There are three more crowns in this jar than I ever put in it.  
<sub>[Trigger: Teren returns with charcoal. Wenna has tipped the tribute jar onto the anvil and counted the crowns twice.]</sub>

`M1_S02_460` **WENNA** _(Neutral, CloseA)_  
Where did they come from, Teren?  
<sub>[She looks up. PLAYER CHOICE. Flavor only; Wenna remembers it in M1_S06.] **CHOICES:** `M1_S02_470` / `M1_S02_480` / `M1_S02_490`</sub>

`M1_S02_470` **[CHOICE]** **TEREN** _(Determined, CloseA)_  
The sawdust pits behind the tannery. I fought for them.  
<sub>[Choice: tell the truth.] **SETS** `Q_M1_ToldWennaTruth` **GOES TO** `M1_S02_500`</sub>

`M1_S02_480` **[CHOICE]** **TEREN** _(Neutral, CloseA)_  
I sold the nails we put by for the spring.  
<sub>[Choice: lie.] **SETS** `Q_M1_LiedToWenna` **GOES TO** `M1_S02_600`</sub>

`M1_S02_490` **[CHOICE]** **TEREN** _(Angry, CloseA)_  
Does it matter? It's three crowns we didn't have.  
<sub>[Choice: dodge the question.] **SETS** `Q_M1_DeflectedWenna` **GOES TO** `M1_S02_700`</sub>

`M1_S02_500` **WENNA** _(Fury, shout, CloseA)_  
You fought. In the pits. For coin.  

`M1_S02_510` **WENNA** _(Fear, CloseA)_  
Do you know how many smiths' children end up on that sawdust with their teeth in their hands?  

`M1_S02_520` **TEREN** _(Determined, CloseA)_  
Six bouts. I won all six.  

`M1_S02_530` **WENNA** _(Grief, CloseA)_  
Everyone wins. Right up until the day they don't.  
<sub>[She is not talking only about Teren.]</sub>

`M1_S02_540` **WENNA** _(Sad, Hands)_  
So that's what split your hands. Not my anvil.  
<sub>[She takes one of Teren's hands again and looks at the palm.] **GOES TO** `M1_S02_800`</sub>

`M1_S02_600` **WENNA** _(Neutral, hmm, CloseA)_  
The nails.  

`M1_S02_610` **TEREN** _(Neutral, CloseA)_  
The nails.  

`M1_S02_620` **WENNA** _(Neutral, CloseA)_  
The nails I counted last night, by the lamp. Every one of them.  

`M1_S02_630` **WENNA** _(Sad, sigh, CloseA)_  
Fine. Nails, then. We'll say it was nails.  
<sub>[She knows it's a lie and lets it go. She knows all about keeping things.] **GOES TO** `M1_S02_800`</sub>

`M1_S02_700` **WENNA** _(Angry, CloseA)_  
It matters to me.  

`M1_S02_710` **TEREN** _(Angry, CloseA)_  
It's bread, Ma. It's tribute. It's Mardoc's men off our step for one more season.  

`M1_S02_720` **WENNA** _(Sad, CloseA)_  
Coin that comes from nowhere goes back there. And it takes something with it when it goes.  
<sub>**GOES TO** `M1_S02_800`</sub>

`M1_S02_800` **WENNA** _(Neutral, sigh, Hands)_  
Ten for the collector, three for flour. We'll live on turnips till the thaw.  
<sub>[She sweeps the crowns back into the jar.]</sub>

`M1_S02_810` **TEREN** _(Laugh, chuckle, CloseA)_  
We've lived on turnips since the last thaw.  

`M1_S02_820` **WENNA** _(Laugh, chuckle, Two)_  
Then we're good at it.  
<sub>[A shared, tired smile. ON END: free movement until Corran arrives (M1_S03 triggers after a short wait or when Teren goes to the yard gate).] **END**</sub>

`M1_S02_900` **TEREN** _(Neutral, CloseA)_  
Da's apron's still on its nail.  
<sub>[Optional examine: a scorched leather apron on a nail by the door, stiff with age.]</sub>

`M1_S02_910` **WENNA** _(Neutral, CloseB)_  
Nail would fall out without it.  
<sub>[From across the forge, without turning.] **END**</sub>

`M1_S02_920` **TEREN** _(Neutral, CloseA)_  
Grain bin's down to the boards.  
<sub>[Optional examine: the grain bin. A spoonful of husks in the corner.]</sub>

`M1_S02_930` **WENNA** _(Neutral, scoff, CloseB)_  
Then sweep it. The mice are eating better than we are.  
<sub>**END**</sub>

`M1_S02_940` **TEREN** _(Neutral, CloseA)_  
Shield over the door's rusting.  
<sub>[Optional examine: an old round shield nailed above the forge entrance as the shop sign, the forge mark on its boss. PLANT: Teren fights with it in M1_S05.]</sub>

`M1_S02_950` **WENNA** _(Neutral, CloseB)_  
It's a sign, not a shield. Signs are allowed to rust.  
<sub>**END**</sub>

`M1_S02_960` **TEREN** _(Sad, CloseA)_  
Somebody's left fresh heather on Da's stone.  
<sub>[Optional examine: a small standing stone in the yard, the forge mark cut into it, a bunch of heather at its foot.]</sub>

`M1_S02_970` **WENNA** _(Neutral, CloseB)_  
Corran's wife. She does it every winter.  

`M1_S02_980` **TEREN** _(Sad, CloseA)_  
There's nothing even under it.  

`M1_S02_990` **WENNA** _(Sad, CloseB)_  
She knows. So do I. Leave it be.  
<sub>[PLANT: the empty grave. Paid off in M1_S06.] **END**</sub>


---

## M1_S03 - Old Corran

| | |
|---|---|
| Scene | `M1_S03` (19 lines) |
| Location | The yard gate and the lane below the Kest forge |
| Emotional target | Earthy comedy that drains into dread. Brannoc is starving to pay for the Games. |
| Music cue | MUS_M1_ForgeQuiet, then MUS_M1_Dread (low drum enters on line 090) |
| Play time | about 3 min |

_A bent old farmer leads a mule up the muddy lane, a snapped ploughshare roped across its back. CORRAN is a neighbor who has known the Kests all their lives._

`M1_S03_010` **CORRAN** _(Happy, shout, Wide)_  
Morning, Kests! Anvil-Father bless the forge and everyone sweating in it!  
<sub>[Corran waves from the gate.]</sub>

`M1_S03_020` **WENNA** _(Neutral, CloseA)_  
Corran. What have you broken now?  

`M1_S03_030` **CORRAN** _(Laugh, laugh, CloseA)_  
Ploughshare. Hit a stone the size of a senator's head. Didn't budge either. Just like a senator.  

`M1_S03_040` **TEREN** _(Laugh, chuckle, CloseA)_  
What are you paying with this time?  

`M1_S03_050` **CORRAN** _(Happy, CloseA)_  
Turnips! Or, if you'd rather, a larger number of turnips.  

`M1_S03_060` **WENNA** _(Neutral, scoff, CloseA)_  
We've got turnips coming out of our ears, Corran.  

`M1_S03_080` **CORRAN** _(Neutral, CloseA)_  
But that's not why I came up the hill this early.  
<sub>[The joke drains out of him. He looks back down the lane.]</sub>

`M1_S03_090` **CORRAN** _(Fear, CloseA)_  
Mardoc's collectors are on the north road. Fesk is riding with them, the pox-faced weasel.  
<sub>[Music: the dread drum enters.]</sub>

`M1_S03_100` **WENNA** _(Neutral, CloseA)_  
It's tribute day. We knew. We've got the ten.  

`M1_S03_110` **CORRAN** _(Sad, CloseA)_  
Ten was last season. The Governor's doubled it. Twenty a hearth, or goods to match.  

`M1_S03_120` **WENNA** _(Fear, gasp, CloseA)_  
Twenty.  

`M1_S03_130` **CORRAN** _(Angry, CloseA)_  
For the Games, they say. The capital wants more lions, more gold on the sand. And Brannoc pays for the show.  

`M1_S03_140` **CORRAN** _(Sad, CloseA)_  
Marrowfield's eating bark. I saw the Tavin family boiling their belts for the leather.  

`M1_S03_150` **TEREN** _(Angry, CloseA)_  
So we starve to pay for the Games.  

`M1_S03_160` **TEREN** _(Fury, CloseA)_  
The same Games that killed him.  

`M1_S03_170` **WENNA** _(Angry, CloseB)_  
Teren.  
<sub>[Sharp. A warning, and a plea.]</sub>

`M1_S03_180` **CORRAN** _(Sad, CloseA)_  
I'm sorry, young Kest. Your da was the best of us. Everybody in Brannoc knows it.  
<sub>[HINT ONLY: the village knows more about Halden than Teren does (S2).]</sub>

`M1_S03_190` **CORRAN** _(Neutral, CloseA)_  
I'm off to hide my seed grain in the privy. Nobody searches a privy twice.  
<sub>[He unloads the ploughshare and turns the mule round.]</sub>

`M1_S03_200` **CORRAN** _(Laugh, chuckle, Wide)_  
If anyone asks, I've no seed and a bad back. Only one of those is a lie.  
<sub>[He goes. Shortly after, hooves and boots on the lane: M1_S04 triggers.] **END**</sub>


---

## M1_S04 - The Collectors

| | |
|---|---|
| Scene | `M1_S04` (28 lines) |
| Location | Kest forge yard |
| Emotional target | Humiliation, then the sword and the horse, then rage. The music drops out for the horse. |
| Music cue | MUS_M1_Collectors (low drums, tension); silence for lines 190 to 220; MUS_M1_FirstFight on line 280 |
| Play time | about 4 min |

_Three guards in Governor Mardoc's green, and a thin man on a mule with a wax tablet: FESK, the tribute-collector, in a city-cut cloak with mud to the knees, a scented cloth held under his nose._

`M1_S04_010` **COLLECTOR** _(Happy, scoff, Wide)_  
Widow Kest! Tribute day again. Gods, how the seasons fly when you're bleeding a province.  
<sub>[Fesk stays on his mule.]</sub>

`M1_S04_020` **WENNA** _(Neutral, Hands)_  
Ten crowns.  
<sub>[She holds out the coins and does not come one step closer.]</sub>

`M1_S04_030` **COLLECTOR** _(Laugh, chuckle, CloseA)_  
Ten. How quaint. The Governor's tribute this season is twenty.  

`M1_S04_040` **WENNA** _(Neutral, CloseA)_  
We heard. We have ten.  

`M1_S04_050` **COLLECTOR** _(Neutral, CloseA)_  
Then His Excellency will accept goods in place of coin. Tools. Iron. That anvil, for instance.  

`M1_S04_060` **TEREN** _(Angry, CloseA)_  
That anvil feeds this house.  

`M1_S04_070` **COLLECTOR** _(Happy, CloseA)_  
And now it will feed the Games. Everyone does their part. That's what makes us an empire.  

`M1_S04_080` **COLLECTOR** _(Neutral, CloseA)_  
Search the house. Take anything that isn't nailed down.  

`M1_S04_090` **GUARD** _(Laugh, chuckle, CloseA)_  
And the things that are nailed down?  
<sub>[Guard Duro, a big man with a pry bar.]</sub>

`M1_S04_100` **COLLECTOR** _(Neutral, scoff, CloseA)_  
Pry them up, Duro. That's what the pry bar is for.  

`M1_S04_110` **GUARD** _(Angry, CloseA)_  
Back, smith. Unless you'd like to pay the rest in teeth.  
<sub>[Teren steps forward; the guard shoves Teren back into the anvil.]</sub>

`M1_S04_120` **GUARD** _(Happy, Wide)_  
Fesk! Look what was tucked up in the rafters.  
<sub>[A second guard comes out of the house with a long oilcloth bundle. Wenna goes white.]</sub>

`M1_S04_130` **WENNA** _(Fear, CloseA)_  
Put that down.  

`M1_S04_140` **GUARD** _(Surprise, Hands)_  
Well, look at that. Arena steel.  
<sub>[He unwraps it: a gladius, oiled and perfect, the Kest forge mark on its pommel. A lumpy clay figure on a cord is wound around the hilt.]</sub>

`M1_S04_150` **COLLECTOR** _(Happy, CloseA)_  
A gladius. In a smithy that can't pay its tribute. Widow Kest, have we been keeping secrets?  

`M1_S04_160` **TEREN** _(Surprise, gasp, CloseA)_  
That's Da's.  

`M1_S04_170` **TEREN** _(Angry, CloseA)_  
Ma. You told me it went to the Saint. You told me it was gone.  

`M1_S04_180` **WENNA** _(Grief, CloseA)_  
I know what I told you.  
<sub>[She can't look at Teren.]</sub>

`M1_S04_190` **GUARD** _(Laugh, laugh, Hands)_  
And what's this ugly thing? A dog?  
<sub>[He pulls the clay figure off the hilt by its cord and dangles it. Music cuts out.]</sub>

`M1_S04_200` **TEREN** _(Sad, Hands)_  
It's a horse.  
<sub>[Quiet. Everyone hears it anyway.]</sub>

`M1_S04_210` **TEREN** _(Grief, CloseA)_  
I made it.  

`M1_S04_220` **GUARD** _(Laugh, scoff, CloseA)_  
Looks like a dog.  
<sub>[He flicks it over his shoulder. It hits the yard stones with a small, sharp crack in total silence.]</sub>

`M1_S04_230` **COLLECTOR** _(Neutral, CloseA)_  
The sword and the anvil, then. And if the child objects, take the child's teeth as well.  

`M1_S04_240` **TEREN** _(Fury, shout, CloseA)_  
Give it back.  
<sub>[Teren tears the old shield down off its nails above the door.]</sub>

`M1_S04_250` **GUARD** _(Laugh, chuckle, CloseA)_  
Or what, smith?  

`M1_S04_260` **WENNA** _(Fury, shout, Wide)_  
Or this!  
<sub>[Wenna brings a pair of red-hot tongs down across the guard's wrist. He drops the gladius; it lands at Teren's feet.]</sub>

`M1_S04_270` **GUARD** _(Fear, pain, CloseA)_  
AH! Gods below, my hand!  

`M1_S04_280` **WENNA** _(Determined, CloseA)_  
Well? You've got it now. Use it.  
<sub>[The first thing of Halden's she has ever given Teren. Teren picks up the gladius. REWARD: Father's gladius (common). ON END: combat.] **SETS** `Q_M1_FathersGladius` **END**</sub>


---

## M1_S05 - First Blood

| | |
|---|---|
| Scene | `M1_S05` (11 lines) |
| Location | Kest forge yard, rain |
| Emotional target | Fury, release, and the surprise of being good at it. |
| Music cue | MUS_M1_FirstFight (the forge theme on war drums, fast) |
| Play time | about 4 min |

_**Gameplay:** Teren with gladius and shield against three collectors' guards (legionary variant). Wenna stays near the forge and has barks but does not fight as an AI ally. Fesk cowers behind his mule._

`M1_S05_010` **TUTORIAL** _(Neutral)_  
Your father's gladius and shield. Hold {Block} to raise the shield. No timing needed.  
<sub>[Shows at fight start.] **END**</sub>

`M1_S05_020` **TUTORIAL** _(Neutral)_  
Press {Dodge} to roll clear of blows the shield can't stop.  
<sub>[Shows on the first guard's shield-charge, which cannot be blocked.] **END**</sub>

`M1_S05_030` **TUTORIAL** _(Neutral)_  
Mix {Light} and {Heavy}. A heavy blow breaks a raised shield.  
<sub>[Shows when a guard first raises his shield.] **END**</sub>

`M1_S05_040` **GUARD** _(Angry, shout, CloseA)_  
It's one smith! Surround the smith!  
<sub>[BARK. Trigger: fight start.] **END**</sub>

`M1_S05_050` **GUARD** _(Fear, gasp, CloseA)_  
Gods, the smith can fight! Fesk, you said they'd pay quiet!  
<sub>[BARK. Trigger: first guard staggered.] **END**</sub>

`M1_S05_060` **COLLECTOR** _(Fear, shout, CloseA)_  
Mind the anvil! The anvil is TRIBUTE!  
<sub>[BARK. Trigger: any hit near the anvil.] **END**</sub>

`M1_S05_070` **WENNA** _(Fury, shout, CloseA)_  
Not in my forge, you dog!  
<sub>[BARK. Trigger: a guard steps under the forge roof. Wenna swings the bellows pole at him.] **END**</sub>

`M1_S05_080` **WENNA** _(Laugh, shout, CloseA)_  
And that one's for the turnips!  
<sub>[BARK. Trigger: plays after 070 if the same guard is hit again.] **END**</sub>

`M1_S05_090` **TEREN** _(Fury, shout, CloseA)_  
Get off our step!  
<sub>[BARK. Trigger: Teren's first heavy hit.] **END**</sub>

`M1_S05_110` **GUARD** _(Fear, pain, CloseA)_  
My knee! My knee bends the wrong way now!  
<sub>[BARK. Trigger: the second guard goes down.] **END**</sub>

`M1_S05_120` **GUARD** _(Fear, shout, Wide)_  
Not for a crown a week, I'm not!  
<sub>[BARK. Trigger: the last guard breaks and runs. Fight ends; cut to M1_S06.] **END**</sub>


---

## M1_S06 - Ash and Oilcloth

| | |
|---|---|
| Scene | `M1_S06` (37 lines) |
| Location | Kest forge yard, rain heavier |
| Emotional target | Shaking aftermath; grief cracking open; a mother's love finally said out loud. End on the hook to M2 and a chill. |
| Music cue | MUS_M1_Aftermath (the forge theme, solo, slow), then MUS_M1_Hook (one low sting) on line 370 |
| Play time | about 5 min |

`M1_S06_010` **COLLECTOR** _(Fear, CloseA)_  
You... you struck the Governor's men. In front of the Governor's collector.  
<sub>[Fesk backs his mule away, tablet clutched to his chest. Two guards groan in the mud.]</sub>

`M1_S06_020` **COLLECTOR** _(Fear, CloseA)_  
Do you know what Mardoc does to collectors who come back light? He hangs them off the bridge for the crows.  

`M1_S06_030` **TEREN** _(Angry, CloseA)_  
Then don't go back.  

`M1_S06_040` **COLLECTOR** _(Angry, scoff, CloseA)_  
Don't go back? Where would I go? This is Brannoc! There's nowhere to go but mud!  

`M1_S06_050` **COLLECTOR** _(Angry, CloseA)_  
He won't send me next time. He'll send Warden Hask and his stone-men, and they don't stop for tongs.  
<sub>[PLANT: Warden Hask (M5).]</sub>

`M1_S06_060` **COLLECTOR** _(Determined, Wide)_  
The tithe wagons leave Marrowfield at first light with every grain in this valley. Raise one hand to them and you'll hang beside me.  
<sub>[He kicks the mule into a trot. The guards limp after him. HOOK: M2.] **END**</sub>

`M1_S06_070` **TEREN** _(Sad, Hands)_  
Its leg's come off.  
<sub>[Teren kneels in the rain and picks up the clay horse. One leg has snapped clean away.]</sub>

`M1_S06_080` **WENNA** _(Sad, Hands)_  
It was always cracked. You fired it too fast. You never would wait.  
<sub>[She kneels beside Teren and takes the pieces gently.]</sub>

`M1_S06_100` **WENNA** _(Sad, CloseA)_  
It went to the Saint. And a month after, it came back. Wrapped in oilcloth, left on our step in the night.  

`M1_S06_110` **WENNA** _(Neutral, CloseA)_  
No letter. No name. And that horse still tied round the hilt, just the way he tied it.  
<sub>[PAYOFF: the Saint kept the horse safe in P1_S06. Do not name who sent it.]</sub>

`M1_S06_120` **TEREN** _(Surprise, CloseA)_  
Who sends a dead man's sword home?  

`M1_S06_130` **WENNA** _(Fear, hmm, CloseA)_  
Nobody in Caelestra. That's what frightened me.  

`M1_S06_140` **TEREN** _(Angry, CloseA)_  
Then why hide it? Twelve years, Ma.  

`M1_S06_150` **WENNA** _(Grief, CloseA)_  
Because you'd have done exactly what you just did.  

`M1_S06_160` **WENNA** _(Grief, sob, CloseA)_  
And I'd have two stones in that yard with nothing under them.  
<sub>[PAYOFF: the empty memorial stone. She looks at it across the yard.]</sub>

`M1_S06_170` **WENNA** _(Sad, hmm, CloseA)_  
Six bouts in the pits. I should have known it from the way you held that shield.  
<sub>[REQUIRES Q_M1_ToldWennaTruth.] **REQUIRES** `Q_M1_ToldWennaTruth`</sub>

`M1_S06_180` **WENNA** _(Neutral, hmm, CloseA)_  
Nails, you said. Selling nails doesn't teach anybody to fight like that.  
<sub>[REQUIRES Q_M1_LiedToWenna. She lets the lie stand; she just wants Teren to know she saw it.] **REQUIRES** `Q_M1_LiedToWenna`</sub>

`M1_S06_190` **WENNA** _(Neutral, hmm, CloseA)_  
Three crowns from nowhere. I think I know where nowhere is now.  
<sub>[REQUIRES Q_M1_DeflectedWenna.] **REQUIRES** `Q_M1_DeflectedWenna`</sub>

`M1_S06_200` **WENNA** _(Tender, chuckle, Hands)_  
Your da said it looked like a dog.  
<sub>[The first time she has spoken of him without flinching. She almost smiles.]</sub>

`M1_S06_210` **TEREN** _(Laugh, sob, CloseA)_  
It's a horse.  
<sub>[Laughing and crying at once.]</sub>

`M1_S06_220` **WENNA** _(Tender, sob, Two)_  
I know, love. I know it's a horse.  
<sub>[She pulls Teren's head against her shoulder, just for a moment, in the rain. The emotional peak of M1. Hold it.]</sub>

`M1_S06_230` **TEREN** _(Determined, CloseA)_  
The wagons leave Marrowfield at first light.  
<sub>[They separate. Teren stands.]</sub>

`M1_S06_240` **WENNA** _(Neutral, CloseA)_  
No.  

`M1_S06_250` **TEREN** _(Angry, CloseA)_  
Every grain in the valley, Ma. Marrowfield's boiling belts. Corran's hiding seed in a privy.  

`M1_S06_260` **WENNA** _(Angry, CloseA)_  
And the Governor will hang you off the bridge next to that weasel.  

`M1_S06_270` **WENNA** _(Grief, CloseA)_  
Your father went off to fix the world with that sword. It came home in oilcloth.  

`M1_S06_280` **TEREN** _(Tender, CloseA)_  
And the horse came home with it.  

`M1_S06_290` **WENNA** _(Sad, sigh, Hands)_  
Then it goes with you. He took it onto the sand. You take it to Marrowfield.  
<sub>[Long silence first. Then she ties the horse back onto the gladius hilt with the same knot she ties on the bread crock. Close on her hands.]</sub>

`M1_S06_300` **WENNA** _(Neutral, CloseA)_  
The hunters meet at the old mill above Marrowfield. They hate Mardoc more than they hate me.  
<sub>[HOOK: the M2 hunters.]</sub>

`M1_S06_310` **TEREN** _(Laugh, chuckle, CloseA)_  
That's a lot of hate.  

`M1_S06_320` **WENNA** _(Laugh, chuckle, CloseA)_  
It's the one crop Brannoc never runs short of.  

`M1_S06_330` **WENNA** _(Tender, CloseA)_  
Come back, Teren. That's the only tribute I'll take from you.  

`M1_S06_340` **TEREN** _(Tender, CloseA)_  
I'll be back before the bread goes stale.  

`M1_S06_350` **WENNA** _(Laugh, scoff, CloseA)_  
We haven't got any bread.  

`M1_S06_360` **TEREN** _(Laugh, laugh, Two)_  
Then I'd better be quick.  
<sub>[Teren slings the shield, the gladius at the hip, the clay horse swinging. Teren walks out down the lane into the rain. Camera stays in the forge.]</sub>

`M1_S06_370` **WENNA** _(Grief, CloseA)_  
Anvil-Father. I gave you one already.  
<sub>[Alone in the forge. She lays her palm flat on the forge mark on the anvil: the same gesture Halden made on the hypogeum floor in P1. HINT ONLY (S2).]</sub>

`M1_S06_380` **WENNA** _(Determined, CloseA)_  
You don't get this one.  
<sub>[Hold on her face. Cut to black. ON END: the M2 objective appears (meet the hunters at the old mill).] **SETS** `Q_M1_Complete` **END**</sub>

