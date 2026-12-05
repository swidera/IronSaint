// Varrum: The Iron Saint - Crowd Favor tuning data asset (create DA_FavorTuning from this class).
// Defaults are the Full Game Plan "Crowd Favor" numbers; tune in the asset, not here.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "VarrumFavorTuning.generated.h"

UENUM(BlueprintType)
enum class EVarrumCrowdIntensity : uint8
{
	Low,
	Mid,
	High
};

UCLASS(BlueprintType)
class VARRUM_API UVarrumFavorTuning : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	// ---- Meter ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meter") float MaxFavor = 100.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meter") float StartFavor = 20.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meter") float DecayPerSecond = 2.f;
	/** Seconds without attacking before decay starts. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meter") float DecayDelay = 4.f;

	// ---- Gains ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Gains") float NewComboGain = 4.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Gains") float DodgeThroughGain = 6.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Gains") float ElementalComboGain = 8.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Gains") float EnvironmentalKillGain = 10.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Gains") float ClutchKillGain = 12.f;

	// ---- Combo strings ----
	/** A string ends after this many seconds without a new attack or spell. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Combos") float StringBreakTime = 1.5f;
	/** Attacks needed for a string to count as a combo. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Combos") int32 MinStringLength = 2;

	// ---- Repetition ----
	/** The same string this many times in a row triggers the penalty. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Repetition") int32 RepetitionCount = 3;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Repetition") float RepetitionPenaltyDuration = 10.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Repetition") float RepetitionGainMultiplier = 0.5f;

	// ---- Clutch kill ----
	/** A hit taken at or below this health fraction arms the clutch-kill bonus. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clutch") float ClutchHealthFraction = 0.25f;
	/** Seconds the clutch bonus stays armed after the hit (0 = until the next kill). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clutch") float ClutchArmedDuration = 0.f;

	// ---- Thresholds (50 executions, 75 crowd throws gear, 100 doubles shard charge) ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Thresholds") float ExecutionThreshold = 50.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Thresholds") float GearThrowThreshold = 75.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Thresholds") float ShardChargeThreshold = 100.f;

	// ---- Crowd sound (W8 plays these named cues) ----
	/** Favor at or above this is Mid intensity. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Audio") float MidIntensityFavor = 35.f;
	/** Favor at or above this is High intensity. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Audio") float HighIntensityFavor = 70.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Audio") FName CrowdCueLow = TEXT("Crowd_Low");
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Audio") FName CrowdCueMid = TEXT("Crowd_Mid");
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Audio") FName CrowdCueHigh = TEXT("Crowd_High");
};
