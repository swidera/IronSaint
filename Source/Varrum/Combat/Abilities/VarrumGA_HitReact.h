// Varrum: The Iron Saint - flinch, stagger (poise broken) and guard break.
#pragma once

#include "CoreMinimal.h"
#include "Combat/Abilities/VarrumGameplayAbility.h"
#include "VarrumGA_HitReact.generated.h"

/**
 * Triggered by Event.Combat.HitReact / Stagger / GuardBreak. Cancels attacks, block and spells.
 * Plays the character's hit-react or stagger montage, or holds State.HitReact for the data-driven
 * duration (DT_CombatTuning) when no montage exists yet.
 */
UCLASS()
class VARRUM_API UVarrumGA_HitReact : public UVarrumGameplayAbility
{
	GENERATED_BODY()

public:
	UVarrumGA_HitReact();

protected:
	virtual void ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData) override;
	virtual void EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled) override;

private:
	void OnMontageBlendOut(UAnimMontage* Montage, bool bInterrupted, int32 Serial);

	bool bAddedStaggerTag = false;
	int32 Serial = 0;
};
