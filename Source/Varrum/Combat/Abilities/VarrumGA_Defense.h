// Varrum: The Iron Saint - held block, dodge and weapon swap.
#pragma once

#include "CoreMinimal.h"
#include "Combat/Abilities/VarrumGameplayAbility.h"
#include "VarrumGA_Defense.generated.h"

/**
 * Held block. No timing window: while held, frontal hits inside DT_CombatTuning.BlockConeHalfAngle
 * are stopped and drain BlockStaminaCost (x difficulty, x weapon, x attack step). Running out of
 * stamina breaks the guard (UVarrumCombatStatics::ResolveMeleeHit). Each blocked hit grants
 * State.CounterReady (counter-finisher hook). The block pose itself is driven by the AnimBP from
 * State.Blocking; the blocked-hit montage plays here.
 */
UCLASS()
class VARRUM_API UVarrumGA_Block : public UVarrumGameplayAbility
{
	GENERATED_BODY()

public:
	UVarrumGA_Block();

protected:
	virtual void ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData) override;
	virtual void InputReleased(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo) override;
	virtual void EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled) override;

private:
	UFUNCTION()
	void OnBlockedHit(FGameplayEventData Payload);

	float SavedMaxWalkSpeed = 0.f;
};

/** Dodge with a data-driven i-frame window (State.Invulnerable). Attacks passing through give Favor. */
UCLASS()
class VARRUM_API UVarrumGA_Dodge : public UVarrumGameplayAbility
{
	GENERATED_BODY()

public:
	UVarrumGA_Dodge();

protected:
	virtual bool CanActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayTagContainer* SourceTags = nullptr, const FGameplayTagContainer* TargetTags = nullptr,
		FGameplayTagContainer* OptionalRelevantTags = nullptr) const override;
	virtual void ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData) override;
	virtual void EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled) override;
	virtual void OnDashFinished() override;

private:
	void SetIFrames(bool bEnable);
	void OnMontageBlendOut(UAnimMontage* Montage, bool bInterrupted);

	bool bIFramesOn = false;
};

/** Cycles the weapon component's loadout (gladius and shield <-> twin sicae). */
UCLASS()
class VARRUM_API UVarrumGA_SwapWeapon : public UVarrumGameplayAbility
{
	GENERATED_BODY()

public:
	UVarrumGA_SwapWeapon();

protected:
	virtual void ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData) override;

private:
	void OnMontageBlendOut(UAnimMontage* Montage, bool bInterrupted);
};
