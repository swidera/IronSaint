// Varrum: The Iron Saint - spell data rows (DT_Spells). Row name = <SpellId>_T<Tier>, e.g. Stoneskin_T1.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "VarrumSpellTypes.generated.h"

class UAnimMontage;

UENUM(BlueprintType)
enum class EVarrumSpellSchool : uint8
{
	Earth,
	Water,
	Wind,
	Fire
};

/**
 * Generic spell tunables. Columns a spell does not use are ignored (see Design/CombatData.md
 * for which spell reads which column).
 */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumSpellRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spell")
	EVarrumSpellSchool School = EVarrumSpellSchool::Earth;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spell")
	int32 Tier = 1;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spell")
	FName DisplayNameKey;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cost")
	float FocusCost = 25.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cost")
	float Cooldown = 6.f;

	/** Effect duration (Stoneskin shield, Ember Edge buff). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	float Duration = 4.f;

	/** Stoneskin: absorb amount. Tidal Lash: hit damage. Gale Step / Ember Edge: unused. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	float Magnitude = 0.f;

	/** Tidal Lash: max target distance. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	float Range = 0.f;

	/** Tidal Lash: half-angle of the targeting cone (degrees) when not locked on. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	float TargetConeHalfAngle = 35.f;

	/** Tidal Lash: number of targets pulled. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	int32 MaxTargets = 1;

	/** Tidal Lash: launch speed toward the caster. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	float PullStrength = 0.f;

	/** Tidal Lash: upward launch speed added to the pull (keeps targets off the ground briefly). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	float PullUpward = 0.f;

	/** Gale Step: dash distance (cm) and time (s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	float DashDistance = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect")
	float DashDuration = 0.f;

	/** Status applied: Soaked (Tidal Lash) or Burning (Ember Edge hits). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Status")
	float StatusDuration = 0.f;

	/** Burning: damage per tick (ticks once per second). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Status")
	float StatusDamagePerTick = 0.f;

	/** Seconds from cast start until the effect lands (with or without a cast montage). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cast")
	float CastTime = 0.15f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cast")
	TSoftObjectPtr<UAnimMontage> CastMontage;
};
