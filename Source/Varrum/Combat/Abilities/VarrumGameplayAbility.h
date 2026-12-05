// Varrum: The Iron Saint - base gameplay ability with combat helpers.
#pragma once

#include "CoreMinimal.h"
#include "Abilities/GameplayAbility.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "TimerManager.h"
#include "VarrumGameplayAbility.generated.h"

class AVarrumCharacterBase;
class UVarrumWeaponComponent;
class UAnimMontage;
struct FVarrumCombatTuningRow;

UCLASS(Abstract)
class VARRUM_API UVarrumGameplayAbility : public UGameplayAbility
{
	GENERATED_BODY()

public:
	UVarrumGameplayAbility();

protected:
	virtual void EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled) override;

	AVarrumCharacterBase* GetVarrumCharacter() const;
	UVarrumWeaponComponent* GetWeapon() const;
	const FVarrumCombatTuningRow& GetTuning() const;
	double GetWorldTime() const;

	float GetStamina() const;
	void SpendStamina(float Amount) const;

	/** Plays a montage through the ASC; Callback fires when it starts blending out (bInterrupted on interruption). */
	bool PlayMontageWithCallback(UAnimMontage* Montage, FOnMontageBlendingOutStarted& Callback, float PlayRate = 1.f);

	/** Stops the montage if this ability is still the animating ability. */
	void StopAbilityMontage();

	/** Runs Delegate after Delay seconds, or immediately if Delay <= 0. Timers are cleared on EndAbility. */
	void ScheduleOrRun(float Delay, const FTimerDelegate& Delegate);
	void ClearAbilityTimers();

	/** Tells listeners (Crowd Favor) an attack or spell started. Token = ability tag used for combo strings. */
	void SendAttackStarted(const FGameplayTag& Token) const;

	/** Root-motion dash for dodge / Gale Step fallback. Calls OnDashFinished when done. */
	bool StartDash(const FVector& WorldDirection, float Distance, float Duration, bool bEnableGravity);

	UFUNCTION()
	void HandleDashFinished();
	virtual void OnDashFinished() {}

	/** Direction of current movement input, or the character's facing if none (flattened, normalized). */
	FVector GetInputDirectionOrForward(bool bBackstepIfNoInput) const;

	/** Simple helper to end this ability from timers/callbacks. */
	void EndSelf(bool bWasCancelled = false);

private:
	TArray<FTimerHandle> AbilityTimers;
};
