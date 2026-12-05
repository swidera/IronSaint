// Varrum: The Iron Saint - shared combat enums and data-table row structs.
// Every balance number lives in a data table row (see Design/CombatData.md and
// Content/Varrum/Data/Combat/*.csv). Member defaults below only mirror the CSV seed
// values so a missing row never produces zeros; the tables are the source of truth.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "GameplayTagContainer.h"
#include "Core/VarrumDifficulty.h" // EVarrumDifficulty (owned by Core)
#include "VarrumCombatTypes.generated.h"

class UAnimMontage;
class UStaticMesh;

/** Weapon families. All share one skeleton; a family is a set of data rows, not code. */
UENUM(BlueprintType)
enum class EVarrumWeaponFamily : uint8
{
	GladiusShield,
	TwinSicae,
	TridentNet,
	SpearPilum,
	WarHammer,
	ScissorBlade,
	ChainWhip,     // stretch
	Greatsword     // stretch (Iron Saint boss weapon)
};

UENUM(BlueprintType)
enum class EVarrumWeaponTier : uint8
{
	Common,
	Forged,
	Legendary,
	FathersDesign
};

UENUM(BlueprintType)
enum class EVarrumAttackKind : uint8
{
	Light,
	Heavy
};

UENUM(BlueprintType)
enum class EVarrumHitResult : uint8
{
	None,
	Hit,
	Blocked,
	GuardBroken,
	Dodged
};

/** One step of an attack string (light combo hit 1..3, heavy 1..2). DT_AttackSteps. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumAttackStepRow : public FTableRowBase
{
	GENERATED_BODY()

	/** Montage for this step. May be empty while W10 animations are pending: fallback timings are used. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Attack")
	TSoftObjectPtr<UAnimMontage> Montage;

	/** Multiplies the weapon's BaseDamage * DamageIndex/100. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Attack")
	float DamageMultiplier = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Attack")
	float PoiseDamage = 10.f;

	/** Multiplies the block stamina cost when this step is blocked (heavies drain more). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Attack")
	float BlockCostMultiplier = 1.f;

	/** Attacker cannot be flinched during this step. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Attack")
	bool bHyperArmor = false;

	/** Use the timed window below even if a montage exists (stand-in poses with no notifies). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Timing")
	bool bUseFallbackWindow = true;

	/** Seconds from step start: weapon trace opens (fallback only). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Timing")
	float HitWindowStart = 0.2f;

	/** Seconds from step start: weapon trace closes (fallback only). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Timing")
	float HitWindowEnd = 0.35f;

	/** Seconds from step start before a press is buffered for the next step. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Timing")
	float InputBufferStart = 0.1f;

	/** Seconds from step start when a buffered press chains into the next step. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Timing")
	float ComboOpenTime = 0.4f;

	/** Total step length when no montage plays (fallback only). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Timing")
	float StepDuration = 0.7f;
};

/** One weapon (family + tier). DT_Weapons. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumWeaponRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weapon")
	EVarrumWeaponFamily Family = EVarrumWeaponFamily::GladiusShield;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weapon")
	EVarrumWeaponTier Tier = EVarrumWeaponTier::Common;

	/** String-table key for the display name (no player-facing text in data rows). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weapon")
	FName DisplayNameKey;

	/** Plan: Common 100, Forged 130, Legendary 165, Father's design 180. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Damage")
	float DamageIndex = 100.f;

	/** Damage of a 1.0x step at DamageIndex 100. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Damage")
	float BaseDamage = 20.f;

	/** Row names in DT_AttackSteps, in order (3 for the light string). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Moveset")
	TArray<FName> LightComboSteps;

	/** Row names in DT_AttackSteps, in order (2 heavies). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Moveset")
	TArray<FName> HeavySteps;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stamina")
	float LightStaminaCost = 8.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stamina")
	float HeavyStaminaCost = 18.f;

	/** Multiplies the block stamina cost while this weapon is held (a shield blocks cheaper). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stamina")
	float BlockCostMultiplier = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	TSoftObjectPtr<UStaticMesh> MainHandMesh;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	TSoftObjectPtr<UStaticMesh> OffHandMesh;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	FName MainHandSocket = TEXT("weapon_r");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	FName OffHandSocket = TEXT("shield_l");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	TSoftObjectPtr<UAnimMontage> SwapInMontage;

	/** Sockets on the weapon static mesh that bound the blade. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Trace")
	FName TraceStartSocket = TEXT("trace_start");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Trace")
	FName TraceEndSocket = TEXT("trace_end");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Trace")
	float TraceRadius = 12.f;

	/** Used when the weapon mesh or its sockets are missing: blade length forward from the hand / actor. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Trace")
	float FallbackTraceLength = 120.f;
};

/** Global combat tuning. DT_CombatTuning, row "Default". */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumCombatTuningRow : public FTableRowBase
{
	GENERATED_BODY()

	// Block (held, no timing)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Block") float BlockStaminaCost = 15.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Block") float BlockConeHalfAngle = 70.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Block") float BlockMoveSpeedMultiplier = 0.45f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Block") float BlockingStaminaRegenMultiplier = 0.35f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Block") float GuardBreakDamageMultiplier = 0.5f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Block") float CounterReadyDuration = 1.5f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Block") float CounterFinisherDamageMultiplier = 2.f;

	// Dodge
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dodge") float DodgeStaminaCost = 20.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dodge") float DodgeDistance = 450.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dodge") float DodgeDuration = 0.45f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dodge") float DodgeIFrameStart = 0.05f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dodge") float DodgeIFrameEnd = 0.35f;

	// Resources
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Resources") float StaminaRegenPerSecond = 30.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Resources") float StaminaRegenDelay = 0.8f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Resources") float PoiseRegenPerSecond = 15.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Resources") float PoiseRegenDelay = 2.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Resources") float FocusPerMeleeHit = 4.f;

	// Reactions
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Reactions") float HitReactDuration = 0.4f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Reactions") float StaggerDuration = 1.2f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Reactions") float GuardBreakDuration = 1.0f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Reactions") float CorpseLifetime = 8.f;

	// Attack assist / lock-on / camera
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Targeting") float AttackAssistRange = 300.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Targeting") float AttackAssistMaxAngle = 60.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Targeting") float LockOnRange = 1500.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Targeting") float LockOnBreakDistance = 2000.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Targeting") float LockOnCameraInterpSpeed = 8.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Targeting") float LockOnCameraPitch = -15.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Targeting") float SwitchTargetStickThreshold = 0.6f;

	// Weapon swap
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weapons") float WeaponSwapTime = 0.4f;

	// Elemental combos
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Combos") float SteamBurstDamage = 40.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Combos") float SteamBurstRadius = 300.f;

	// AI
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "AI") float AttackTokenTimeout = 4.f;
};

/** Per-difficulty multipliers. DT_Difficulty, one row per EVarrumDifficulty value name (Story, Normal; Hard/Iron later). */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumDifficultyRow : public FTableRowBase
{
	GENERATED_BODY()

	/** Story lowers block stamina cost (replaces the removed parry-window slider). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Difficulty") float BlockStaminaCostMultiplier = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Difficulty") float DamageTakenMultiplier = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Difficulty") float DamageDealtMultiplier = 1.f;
	/** 0 = no Favor decay (Story). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Difficulty") float FavorDecayMultiplier = 1.f;
	/** Max enemies committing attacks on one target at once. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Difficulty") int32 MaxAttackTokens = 2;
};

/** Base stats per character type. DT_CharacterStats. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumCharacterStatsRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stats") float MaxHealth = 100.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stats") float MaxStamina = 100.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stats") float MaxFocus = 100.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stats") float StartingFocus = 50.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stats") float MaxPoise = 50.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Stats") float WalkSpeed = 500.f;
};

/** Element carried by the weapon while a buff (Ember Edge) is active. Filled from DT_Spells by the spell. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumWeaponImbue
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Imbue") FGameplayTag Element;
	UPROPERTY(BlueprintReadOnly, Category = "Imbue") float StatusDuration = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Imbue") float DamagePerTick = 0.f;
};

/** Runtime description of one swing, filled by the melee ability and consumed by the weapon trace. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumAttackParams
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadWrite, Category = "Attack") float Damage = 0.f;
	UPROPERTY(BlueprintReadWrite, Category = "Attack") float PoiseDamage = 0.f;
	UPROPERTY(BlueprintReadWrite, Category = "Attack") float BlockCostMultiplier = 1.f;
	UPROPERTY(BlueprintReadWrite, Category = "Attack") bool bUnblockable = false;
	UPROPERTY(BlueprintReadWrite, Category = "Attack") bool bCounterFinisher = false;
	/** Ability tag of the attack (Ability.Melee.Light etc.). */
	UPROPERTY(BlueprintReadWrite, Category = "Attack") FGameplayTag AttackTag;
};
