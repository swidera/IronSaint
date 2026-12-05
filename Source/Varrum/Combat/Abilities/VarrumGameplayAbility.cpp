#include "Combat/Abilities/VarrumGameplayAbility.h"
#include "Characters/VarrumCharacterBase.h"
#include "Combat/VarrumAttributeSet.h"
#include "Combat/VarrumCombatStatics.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumGameplayTags.h"
#include "Combat/VarrumWeaponComponent.h"
#include "AbilitySystemComponent.h"
#include "Abilities/Tasks/AbilityTask_ApplyRootMotionConstantForce.h"
#include "Animation/AnimMontage.h"
#include "Engine/World.h"
#include "TimerManager.h"

UVarrumGameplayAbility::UVarrumGameplayAbility()
{
	InstancingPolicy = EGameplayAbilityInstancingPolicy::InstancedPerActor;
	NetExecutionPolicy = EGameplayAbilityNetExecutionPolicy::LocalPredicted;

	ActivationBlockedTags.AddTag(VarrumTags::State_Dead);
}

void UVarrumGameplayAbility::EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled)
{
	ClearAbilityTimers();
	Super::EndAbility(Handle, ActorInfo, ActivationInfo, bReplicateEndAbility, bWasCancelled);
}

AVarrumCharacterBase* UVarrumGameplayAbility::GetVarrumCharacter() const
{
	return CurrentActorInfo ? Cast<AVarrumCharacterBase>(CurrentActorInfo->AvatarActor.Get()) : nullptr;
}

UVarrumWeaponComponent* UVarrumGameplayAbility::GetWeapon() const
{
	const AVarrumCharacterBase* Character = GetVarrumCharacter();
	return Character ? Character->GetWeaponComponent() : nullptr;
}

const FVarrumCombatTuningRow& UVarrumGameplayAbility::GetTuning() const
{
	return UVarrumCombatSubsystem::Tuning(GetAvatarActorFromActorInfo());
}

double UVarrumGameplayAbility::GetWorldTime() const
{
	const UWorld* World = GetWorld();
	return World ? World->GetTimeSeconds() : 0.0;
}

float UVarrumGameplayAbility::GetStamina() const
{
	return UVarrumCombatStatics::GetAttribute(GetAvatarActorFromActorInfo(), UVarrumAttributeSet::GetStaminaAttribute());
}

void UVarrumGameplayAbility::SpendStamina(float Amount) const
{
	if (Amount > 0.f)
	{
		UVarrumCombatStatics::AddToAttribute(GetAvatarActorFromActorInfo(), UVarrumAttributeSet::GetStaminaAttribute(), -Amount);
	}
}

bool UVarrumGameplayAbility::PlayMontageWithCallback(UAnimMontage* Montage, FOnMontageBlendingOutStarted& Callback, float PlayRate)
{
	UAbilitySystemComponent* ASC = GetAbilitySystemComponentFromActorInfo();
	UAnimInstance* AnimInstance = CurrentActorInfo ? CurrentActorInfo->GetAnimInstance() : nullptr;
	if (!Montage || !ASC || !AnimInstance)
	{
		return false;
	}
	const float Duration = ASC->PlayMontage(this, GetCurrentActivationInfo(), Montage, PlayRate);
	if (Duration <= 0.f)
	{
		return false;
	}
	AnimInstance->Montage_SetBlendingOutDelegate(Callback, Montage);
	return true;
}

void UVarrumGameplayAbility::StopAbilityMontage()
{
	UAbilitySystemComponent* ASC = GetAbilitySystemComponentFromActorInfo();
	if (ASC && ASC->GetAnimatingAbility() == this)
	{
		ASC->CurrentMontageStop();
	}
}

void UVarrumGameplayAbility::ScheduleOrRun(float Delay, const FTimerDelegate& Delegate)
{
	UWorld* World = GetWorld();
	if (Delay <= 0.f || !World)
	{
		Delegate.ExecuteIfBound();
		return;
	}
	FTimerHandle& Handle = AbilityTimers.AddDefaulted_GetRef();
	World->GetTimerManager().SetTimer(Handle, Delegate, Delay, false);
}

void UVarrumGameplayAbility::ClearAbilityTimers()
{
	if (UWorld* World = GetWorld())
	{
		for (FTimerHandle& Handle : AbilityTimers)
		{
			World->GetTimerManager().ClearTimer(Handle);
		}
	}
	AbilityTimers.Reset();
}

void UVarrumGameplayAbility::SendAttackStarted(const FGameplayTag& Token) const
{
	AActor* Avatar = GetAvatarActorFromActorInfo();
	UVarrumCombatStatics::SendEvent(Avatar, VarrumTags::Event_Combat_AttackStarted, Avatar, nullptr, 0.f, FGameplayTagContainer(Token));
}

bool UVarrumGameplayAbility::StartDash(const FVector& WorldDirection, float Distance, float Duration, bool bEnableGravity)
{
	if (Duration <= 0.f || Distance <= 0.f)
	{
		return false;
	}
	UAbilityTask_ApplyRootMotionConstantForce* Task = UAbilityTask_ApplyRootMotionConstantForce::ApplyRootMotionConstantForce(
		this, NAME_None, WorldDirection.GetSafeNormal(), Distance / Duration, Duration,
		/*bIsAdditive*/ false, /*StrengthOverTime*/ nullptr,
		ERootMotionFinishVelocityMode::SetVelocity, /*SetVelocityOnFinish*/ FVector::ZeroVector,
		/*ClampVelocityOnFinish*/ 0.f, bEnableGravity);
	if (!Task)
	{
		return false;
	}
	Task->OnFinish.AddDynamic(this, &UVarrumGameplayAbility::HandleDashFinished);
	Task->ReadyForActivation();
	return true;
}

void UVarrumGameplayAbility::HandleDashFinished()
{
	OnDashFinished();
}

FVector UVarrumGameplayAbility::GetInputDirectionOrForward(bool bBackstepIfNoInput) const
{
	const ACharacter* Character = Cast<ACharacter>(GetAvatarActorFromActorInfo());
	if (!Character)
	{
		return FVector::ForwardVector;
	}
	const FVector Input = Character->GetLastMovementInputVector().GetSafeNormal2D();
	if (!Input.IsNearlyZero())
	{
		return Input;
	}
	const FVector Forward = Character->GetActorForwardVector().GetSafeNormal2D();
	return bBackstepIfNoInput ? -Forward : Forward;
}

void UVarrumGameplayAbility::EndSelf(bool bWasCancelled)
{
	if (IsActive())
	{
		EndAbility(GetCurrentAbilitySpecHandle(), GetCurrentActorInfo(), GetCurrentActivationInfo(), true, bWasCancelled);
	}
}
