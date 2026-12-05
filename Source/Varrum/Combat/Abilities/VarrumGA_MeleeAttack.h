// Varrum: The Iron Saint - light combo string (3 hits) and heavy attacks (2), driven by weapon data.
#pragma once

#include "CoreMinimal.h"
#include "Combat/Abilities/VarrumGameplayAbility.h"
#include "Combat/VarrumCombatTypes.h"
#include "VarrumGA_MeleeAttack.generated.h"

/**
 * Plays the equipped weapon's steps for its AttackKind in order. Pressing the input again after
 * the step's InputBufferStart queues the next step, which starts at ComboOpenTime.
 * Hit windows come from UAnimNotifyState_VarrumHitWindow on the montage, or from the step row's
 * fallback timings (bUseFallbackWindow, or no montage yet).
 */
UCLASS()
class VARRUM_API UVarrumGA_MeleeAttack : public UVarrumGameplayAbility
{
	GENERATED_BODY()

public:
	UVarrumGA_MeleeAttack();

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Melee")
	EVarrumAttackKind AttackKind = EVarrumAttackKind::Light;

protected:
	virtual void ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData) override;
	virtual void InputPressed(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo) override;
	virtual void EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled) override;

	FGameplayTag GetAttackTag() const;

private:
	bool AdvanceStep();
	void FaceAssistTarget() const;
	void SetHyperArmor(bool bEnable);
	void TryChain();

	void OnHitWindowOpen(int32 Serial);
	void OnHitWindowClose(int32 Serial);
	void OnComboOpen(int32 Serial);
	void OnStepFinished(int32 Serial);
	void OnStepMontageBlendOut(UAnimMontage* Montage, bool bInterrupted, int32 Serial);

	FVarrumAttackStepRow CurrentStep;
	int32 StepIndex = INDEX_NONE;
	int32 StepSerial = 0;
	double StepStartTime = 0.0;
	bool bInputQueued = false;
	bool bComboOpen = false;
	bool bHyperArmorApplied = false;
};

/** Light string: Ability.Melee.Light, bound to InputTag.LightAttack. */
UCLASS()
class VARRUM_API UVarrumGA_LightAttack : public UVarrumGA_MeleeAttack
{
	GENERATED_BODY()
public:
	UVarrumGA_LightAttack();
};

/** Heavy attacks: Ability.Melee.Heavy, bound to InputTag.HeavyAttack. */
UCLASS()
class VARRUM_API UVarrumGA_HeavyAttack : public UVarrumGA_MeleeAttack
{
	GENERATED_BODY()
public:
	UVarrumGA_HeavyAttack();
};
