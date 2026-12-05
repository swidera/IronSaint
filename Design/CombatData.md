# Combat data (W1 combat core, W3 spells and Crowd Favor)

All balance numbers live in the tables below. Code never hard-codes them; the C++ defaults only mirror these seed values so a missing row does not give zeros. CSV seeds are in `Content/Varrum/Data/Combat/`. CSV files cannot hold comments, so each column is explained here.

## Setup in the editor (one time)

1. Import each CSV as a DataTable with the row struct named below (drag the CSV into `/Game/Varrum/Data/Combat/`, pick the struct). Re-import after editing the CSV.
2. Create `DA_FavorTuning` (class `VarrumFavorTuning`). Its defaults are the plan's numbers.
3. Create `DA_CombatData` (class `VarrumCombatData`) and point it at the six tables and `DA_FavorTuning`. The effect slots default to the native effects.
4. Either set `CombatData` on the player Blueprint, or add this to `Config/DefaultGame.ini`:
   ```
   [/Script/Varrum.VarrumCombatSubsystem]
   CombatDataPath=/Game/Varrum/Data/Combat/DA_CombatData.DA_CombatData
   ```
5. `BP_Player` (parent `VarrumPlayerCharacter`): set Weapon > Loadout to `Gladius_Common, Sicae_Common`. If no input assets are assigned, a default gamepad-first layout is built in code.
6. Place a `VarrumTrainingDummy` to test against.

Difficulty comes from Core (`UVarrumGameInstance`, enum `EVarrumDifficulty`); DT_Difficulty row names match the enum value names. Hard and Iron rows are seeded for later.

## DT_Weapons (row struct `VarrumWeaponRow`)

One row per family and tier. Every family uses the same shared skeleton; a family is only data.

| Column | Meaning |
|---|---|
| Family | `GladiusShield`, `TwinSicae` (others listed for later: TridentNet, SpearPilum, WarHammer, ScissorBlade, ChainWhip, Greatsword) |
| Tier | `Common`, `Forged`, `Legendary`, `FathersDesign` |
| DisplayNameKey | String-table key for the name (no player-facing text in data) |
| DamageIndex | Plan's tier index: 100 / 130 / 165 / 180 |
| BaseDamage | Damage of a 1.0x step at index 100. Hit damage = BaseDamage x DamageIndex/100 x step DamageMultiplier |
| LightComboSteps | Row names in DT_AttackSteps for the 3-hit light string, in order |
| HeavySteps | Row names in DT_AttackSteps for the 2 heavy attacks, in order |
| LightStaminaCost / HeavyStaminaCost | Stamina per swing. An attack needs stamina above 0 to start; it may drain to 0 |
| BlockCostMultiplier | Multiplies block cost while this weapon is held (shield 0.7, sicae 1.3) |
| MainHandMesh / OffHandMesh | Static meshes (empty until W7 delivers) |
| MainHandSocket / OffHandSocket | Skeleton sockets: `weapon_r`, `shield_l`. Sicae use `weapon_l` for the off-hand blade **[W10: add this socket]** |
| SwapInMontage | Played when swapping to this weapon (else WeaponSwapTime) |
| TraceStartSocket / TraceEndSocket | Sockets on the weapon mesh bounding the blade |
| TraceRadius | Sphere radius of the weapon sweep (cm) |
| FallbackTraceLength | Blade length used when the mesh or its sockets are missing (cm) |

## DT_AttackSteps (row struct `VarrumAttackStepRow`)

One row per swing. Times are seconds from the start of the step.

| Column | Meaning |
|---|---|
| Montage | Attack montage (empty until W10). With no montage the step runs on the timings below |
| DamageMultiplier | Scales the weapon's damage |
| PoiseDamage | Poise removed on hit. Target poise at 0 = stagger |
| BlockCostMultiplier | Scales the defender's block cost (heavies drain more) |
| bHyperArmor | Attacker does not flinch during this step |
| bUseFallbackWindow | True: use HitWindowStart/End even if the montage exists (stand-in poses). False: the montage's "Varrum Hit Window" notify decides |
| HitWindowStart / HitWindowEnd | Weapon trace open / close |
| InputBufferStart | Presses before this are ignored (stops mashing) |
| ComboOpenTime | A buffered press starts the next step here |
| StepDuration | Length of the step when no montage plays |

## DT_Spells (row struct `VarrumSpellRow`)

Row name is `<SpellId>_T<Tier>` (e.g. `Stoneskin_T1`). The ability level is the tier; a missing tier falls back to the highest lower tier.

| Column | Used by | Meaning |
|---|---|---|
| School | all | Earth, Water, Wind, Fire |
| Tier | all | 1-3 (informational) |
| DisplayNameKey | all | String-table key |
| FocusCost | all | Focus spent per cast |
| Cooldown | all | Seconds before the spell can be cast again |
| Duration | Stoneskin, Ember Edge | Shield / burning-weapon time |
| Magnitude | Stoneskin, Tidal Lash | Stoneskin: damage absorbed. Tidal Lash: hit damage |
| Range | Tidal Lash | Max target distance |
| TargetConeHalfAngle | Tidal Lash | Targeting cone when not locked on |
| MaxTargets | Tidal Lash | Targets pulled (tier 2 = 2) |
| PullStrength / PullUpward | Tidal Lash | Launch speed toward the caster / upward |
| DashDistance / DashDuration | Gale Step | Air dash (i-frames for the whole dash) |
| StatusDuration | Tidal Lash, Ember Edge | Soaked / Burning time on the target |
| StatusDamagePerTick | Ember Edge | Burning damage per second |
| CastTime | all | Seconds from cast to effect |
| CastMontage | all | Optional cast animation |

Elemental combo in this build: **Soaked + Fire = Steam Burst** (fire on a soaked target, or water on a burning target). It removes both states, deals SteamBurstDamage in SteamBurstRadius (DT_CombatTuning) and gives the Favor elemental-combo gain.

## DT_CombatTuning (row struct `VarrumCombatTuningRow`, row `Default`)

| Column | Meaning |
|---|---|
| BlockStaminaCost | Stamina per blocked hit (before multipliers). No timing involved |
| BlockConeHalfAngle | Degrees either side of facing that the held block covers |
| BlockMoveSpeedMultiplier | Walk speed while blocking |
| BlockingStaminaRegenMultiplier | Stamina regen while blocking |
| GuardBreakDamageMultiplier | Damage that goes through when the block runs out of stamina |
| CounterReadyDuration | After any blocked hit, seconds the counter-finisher stays available (needs the Halden's Stance skill, later) |
| CounterFinisherDamageMultiplier | Damage scale of that counter-finisher |
| DodgeStaminaCost | Stamina per dodge (dodge needs the full cost) |
| DodgeDistance / DodgeDuration | Stand-in dodge movement until the animation exists |
| DodgeIFrameStart / DodgeIFrameEnd | Invulnerable window, seconds from dodge start. Attacks passing through give Favor |
| StaminaRegenPerSecond / StaminaRegenDelay | Regen and the pause after spending |
| PoiseRegenPerSecond / PoiseRegenDelay | Poise regen and the pause after poise damage |
| FocusPerMeleeHit | Focus regained per landed weapon hit |
| HitReactDuration / StaggerDuration / GuardBreakDuration | Reaction lengths when no montage exists |
| CorpseLifetime | Seconds before a dead enemy is removed |
| AttackAssistRange / AttackAssistMaxAngle | Attacks snap to face an enemy inside this range and cone |
| LockOnRange / LockOnBreakDistance | Lock-on acquire / release distance |
| LockOnCameraInterpSpeed / LockOnCameraPitch | Camera follow speed and pitch while locked |
| SwitchTargetStickThreshold | Right-stick flick strength that switches targets |
| WeaponSwapTime | Swap length when no swap montage exists |
| SteamBurstDamage / SteamBurstRadius | Soaked + Fire combo |
| AttackTokenTimeout | Seconds an enemy may hold an attack token before it expires |

## DT_Difficulty (row struct `VarrumDifficultyRow`, one row per difficulty: Story, Normal; Hard and Iron seeded for later)

| Column | Meaning |
|---|---|
| BlockStaminaCostMultiplier | Player block cost. Story lowers it (replaces the removed parry slider) |
| DamageTakenMultiplier / DamageDealtMultiplier | Player side only |
| FavorDecayMultiplier | 0 = no Favor decay (Story) |
| MaxAttackTokens | Enemies that may commit attacks on one target at once (2 on Normal) |

## DT_CharacterStats (row struct `VarrumCharacterStatsRow`)

MaxHealth, MaxStamina, MaxFocus, StartingFocus, MaxPoise, WalkSpeed per character type (Teren, Halden, Legionary, Thraex, TrainingDummy). Characters pick their row with `StatsRowName`.

## DA_FavorTuning (data asset `VarrumFavorTuning`)

Meter 0-100, start 20, decay 2/s after 4 s without attacking. Gains: new combo +4, dodge through an attack +6, elemental combo +8, environmental kill +10, hit taken under 25% health then a kill +12. The same string 3 times in a row halves gains for 10 s. Thresholds 50 / 75 / 100 broadcast events. Crowd sound cues `Crowd_Low` / `Crowd_Mid` / `Crowd_High` switch at 35 and 70 Favor.

A combo string is the run of attacks, spells and weapon swaps with gaps under StringBreakTime (1.5 s); it needs MinStringLength (2) to count. **[Alex: feedback]** "New combo" is read as: a string different from the one before it gives +4. Should "new" instead mean a string not used at all this fight?
