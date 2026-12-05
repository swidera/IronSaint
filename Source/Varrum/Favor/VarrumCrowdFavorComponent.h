// Varrum: The Iron Saint - Crowd Favor meter (0-100). All numbers in UVarrumFavorTuning.
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GameplayTagContainer.h"
#include "Favor/VarrumFavorTuning.h"
#include "VarrumCrowdFavorComponent.generated.h"

class UAbilitySystemComponent;
struct FGameplayEventData;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FVarrumFavorChanged, float, NewFavor, float, Delta);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FVarrumFavorGained, FGameplayTag, Source, float, Amount);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FVarrumFavorThreshold, float, Threshold);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FVarrumCrowdIntensityChanged, EVarrumCrowdIntensity, Intensity, FName, CueName);

/**
 * Listens to the owner's gameplay events:
 *  - Event.Combat.AttackStarted / MeleeHit: counts as attacking (resets decay) and builds combo strings
 *  - Event.Favor.DodgeThrough / ElementalCombo / EnvironmentalKill / ClutchKill: direct gains
 *  - Event.Combat.HitTaken (low health arms the clutch bonus), Event.Combat.Kill (environmental / clutch)
 * A string (attack and spell tokens with gaps under StringBreakTime) that is different from the
 * previous one gives NewComboGain. The same string RepetitionCount times in a row halves all gains
 * for RepetitionPenaltyDuration.
 */
UCLASS(ClassGroup = (Varrum), meta = (BlueprintSpawnableComponent))
class VARRUM_API UVarrumCrowdFavorComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UVarrumCrowdFavorComponent();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Optional per-actor override; otherwise DA_CombatData.FavorTuning is used. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Favor")
	TObjectPtr<UVarrumFavorTuning> TuningOverride;

	/** Call at the start of each fight (arena bout, wave set). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Favor")
	void ResetForFight();

	/** Adds a gain from Source, applying the repetition penalty. Returns the amount added. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Favor")
	float AddFavor(FGameplayTag Source, float BaseAmount);

	/** Spends Favor (executions, Showstopper). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Favor")
	bool SpendFavor(float Amount);

	UFUNCTION(BlueprintPure, Category = "Varrum|Favor")
	float GetFavor() const { return Favor; }

	UFUNCTION(BlueprintPure, Category = "Varrum|Favor")
	float GetFavorNormalized() const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Favor")
	bool IsRepetitionPenaltyActive() const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Favor")
	EVarrumCrowdIntensity GetCrowdIntensity() const { return Intensity; }

	/** Named audio cue for the current crowd intensity (W8 maps the name to a sound). */
	UFUNCTION(BlueprintPure, Category = "Varrum|Favor")
	FName GetCrowdCueName() const;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Favor")
	FVarrumFavorChanged OnFavorChanged;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Favor")
	FVarrumFavorGained OnFavorGained;

	/** 50: Favor executions unlock. 75: crowd throws gear. 100: shard charge doubles. */
	UPROPERTY(BlueprintAssignable, Category = "Varrum|Favor")
	FVarrumFavorThreshold OnThresholdReached;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Favor")
	FVarrumFavorThreshold OnThresholdLost;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Favor")
	FVarrumCrowdIntensityChanged OnCrowdIntensityChanged;

private:
	const UVarrumFavorTuning* GetTuning() const;
	void HandleGameplayEvent(FGameplayTag EventTag, const FGameplayEventData* Payload);
	void RecordAttackToken(const FGameplayTag& Token);
	void FinishString();
	void SetFavor(float NewFavor);
	void UpdateIntensity(bool bForceBroadcast);
	double Now() const;

	TWeakObjectPtr<UAbilitySystemComponent> BoundASC;
	FGameplayTagContainer EventFilter;
	FDelegateHandle EventHandle;

	float Favor = 0.f;
	EVarrumCrowdIntensity Intensity = EVarrumCrowdIntensity::Low;
	double LastAttackTime = -1000.0;

	TArray<FName> CurrentString;
	double LastStringInputTime = 0.0;
	FString LastStringKey;
	int32 RepeatCount = 0;
	double PenaltyEndTime = 0.0;

	bool bClutchArmed = false;
	double ClutchArmedTime = 0.0;
};
