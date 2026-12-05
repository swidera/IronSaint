#include "Combat/Abilities/VarrumGA_Defense.h"
#include "Characters/VarrumCharacterBase.h"
#include "Combat/VarrumAttributeSet.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumGameplayTags.h"
#include "Combat/VarrumWeaponComponent.h"
#include "AbilitySystemComponent.h"
#include "Abilities/Tasks/AbilityTask_WaitGameplayEvent.h"
#include "Animation/AnimMontage.h"
#include "GameFramework/CharacterMovementComponent.h"

// =====================================================================================
// Block
// =====================================================================================

UVarrumGA_Block::UVarrumGA_Block()
{
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_Block));
	ActivationOwnedTags.AddTag(VarrumTags::State_Blocking);

	ActivationBlockedTags.AddTag(VarrumTags::State_HitReact);
	ActivationBlockedTags.AddTag(VarrumTags::State_Staggered);
	ActivationBlockedTags.AddTag(VarrumTags::State_Dodging);
	ActivationBlockedTags.AddTag(VarrumTags::State_SwappingWeapon);

	// Raising the guard interrupts an attack's recovery.
	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_Melee);
}

void UVarrumGA_Block::ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData)
{
	Super::ActivateAbility(Handle, ActorInfo, ActivationInfo, TriggerEventData);
	if (!CommitAbility(Handle, ActorInfo, ActivationInfo))
	{
		EndSelf(true);
		return;
	}

	// Player block is held: if the button is already up, stop. AI blocks until cancelled.
	const FGameplayAbilitySpec* Spec = GetCurrentAbilitySpec();
	if (ActorInfo && ActorInfo->IsLocallyControlledPlayer() && Spec && !Spec->InputPressed)
	{
		EndSelf(false);
		return;
	}

	if (AVarrumCharacterBase* Character = GetVarrumCharacter())
	{
		if (UCharacterMovementComponent* Movement = Character->GetCharacterMovement())
		{
			SavedMaxWalkSpeed = Movement->MaxWalkSpeed;
			Movement->MaxWalkSpeed = SavedMaxWalkSpeed * GetTuning().BlockMoveSpeedMultiplier;
		}
	}

	UAbilityTask_WaitGameplayEvent* WaitBlocked = UAbilityTask_WaitGameplayEvent::WaitGameplayEvent(
		this, VarrumTags::Event_Combat_Blocked, nullptr, /*OnlyTriggerOnce*/ false, /*OnlyMatchExact*/ true);
	WaitBlocked->EventReceived.AddDynamic(this, &UVarrumGA_Block::OnBlockedHit);
	WaitBlocked->ReadyForActivation();
}

void UVarrumGA_Block::OnBlockedHit(FGameplayEventData Payload)
{
	AVarrumCharacterBase* Character = GetVarrumCharacter();
	UVarrumWeaponComponent* Weapon = GetWeapon();
	if (Character && Weapon)
	{
		if (UAnimMontage* Montage = Weapon->ResolveMontage(Character->BlockedHitMontage))
		{
			Character->PlayAnimMontage(Montage);
		}
	}
}

void UVarrumGA_Block::InputReleased(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo)
{
	Super::InputReleased(Handle, ActorInfo, ActivationInfo);
	EndSelf(false);
}

void UVarrumGA_Block::EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled)
{
	if (SavedMaxWalkSpeed > 0.f)
	{
		if (AVarrumCharacterBase* Character = GetVarrumCharacter())
		{
			if (UCharacterMovementComponent* Movement = Character->GetCharacterMovement())
			{
				Movement->MaxWalkSpeed = SavedMaxWalkSpeed;
			}
		}
		SavedMaxWalkSpeed = 0.f;
	}
	Super::EndAbility(Handle, ActorInfo, ActivationInfo, bReplicateEndAbility, bWasCancelled);
}

// =====================================================================================
// Dodge
// =====================================================================================

UVarrumGA_Dodge::UVarrumGA_Dodge()
{
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_Dodge));
	ActivationOwnedTags.AddTag(VarrumTags::State_Dodging);

	ActivationBlockedTags.AddTag(VarrumTags::State_Dodging);
	ActivationBlockedTags.AddTag(VarrumTags::State_HitReact);
	ActivationBlockedTags.AddTag(VarrumTags::State_Staggered);
	ActivationBlockedTags.AddTag(VarrumTags::State_SwappingWeapon);

	// Dodge cancels attack recovery and block.
	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_Melee);
	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_Block);
}

bool UVarrumGA_Dodge::CanActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayTagContainer* SourceTags, const FGameplayTagContainer* TargetTags, FGameplayTagContainer* OptionalRelevantTags) const
{
	if (!Super::CanActivateAbility(Handle, ActorInfo, SourceTags, TargetTags, OptionalRelevantTags))
	{
		return false;
	}
	const AActor* Avatar = ActorInfo ? ActorInfo->AvatarActor.Get() : nullptr;
	const UAbilitySystemComponent* ASC = ActorInfo ? ActorInfo->AbilitySystemComponent.Get() : nullptr;
	if (!Avatar || !ASC)
	{
		return false;
	}
	const float Cost = UVarrumCombatSubsystem::Tuning(Avatar).DodgeStaminaCost;
	return ASC->GetNumericAttribute(UVarrumAttributeSet::GetStaminaAttribute()) >= Cost;
}

void UVarrumGA_Dodge::ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData)
{
	Super::ActivateAbility(Handle, ActorInfo, ActivationInfo, TriggerEventData);
	if (!CommitAbility(Handle, ActorInfo, ActivationInfo))
	{
		EndSelf(true);
		return;
	}

	const FVarrumCombatTuningRow& Tuning = GetTuning();
	SpendStamina(Tuning.DodgeStaminaCost);

	AVarrumCharacterBase* Character = GetVarrumCharacter();
	const FVector Direction = GetInputDirectionOrForward(/*bBackstepIfNoInput*/ true);

	// Free dodge faces the roll direction; locked-on dodge keeps facing the target (strafe/back-step).
	if (Character && !Character->GetCombatTarget())
	{
		Character->SetActorRotation(Direction.Rotation());
	}

	// I-frame window from data.
	ScheduleOrRun(Tuning.DodgeIFrameStart, FTimerDelegate::CreateUObject(this, &ThisClass::SetIFrames, true));
	ScheduleOrRun(FMath::Max(Tuning.DodgeIFrameEnd, Tuning.DodgeIFrameStart), FTimerDelegate::CreateUObject(this, &ThisClass::SetIFrames, false));

	UVarrumWeaponComponent* Weapon = GetWeapon();
	UAnimMontage* Montage = (Character && Weapon) ? Weapon->ResolveMontage(Character->DodgeMontage) : nullptr;
	FOnMontageBlendingOutStarted Callback;
	Callback.BindUObject(this, &UVarrumGA_Dodge::OnMontageBlendOut);
	if (PlayMontageWithCallback(Montage, Callback))
	{
		return; // root motion from the animation
	}

	// Stand-in: constant-force root motion over the data distance/duration.
	if (!StartDash(Direction, Tuning.DodgeDistance, Tuning.DodgeDuration, /*bEnableGravity*/ true))
	{
		ScheduleOrRun(Tuning.DodgeDuration, FTimerDelegate::CreateUObject(this, &ThisClass::EndSelf, false));
	}
}

void UVarrumGA_Dodge::SetIFrames(bool bEnable)
{
	UAbilitySystemComponent* ASC = GetAbilitySystemComponentFromActorInfo();
	if (!ASC || bEnable == bIFramesOn)
	{
		return;
	}
	if (bEnable)
	{
		ASC->AddLooseGameplayTag(VarrumTags::State_Invulnerable);
	}
	else
	{
		ASC->RemoveLooseGameplayTag(VarrumTags::State_Invulnerable);
	}
	bIFramesOn = bEnable;
}

void UVarrumGA_Dodge::OnDashFinished()
{
	EndSelf(false);
}

void UVarrumGA_Dodge::OnMontageBlendOut(UAnimMontage* Montage, bool bInterrupted)
{
	EndSelf(bInterrupted);
}

void UVarrumGA_Dodge::EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled)
{
	SetIFrames(false);
	if (bWasCancelled)
	{
		StopAbilityMontage();
	}
	Super::EndAbility(Handle, ActorInfo, ActivationInfo, bReplicateEndAbility, bWasCancelled);
}

// =====================================================================================
// Weapon swap
// =====================================================================================

UVarrumGA_SwapWeapon::UVarrumGA_SwapWeapon()
{
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_SwapWeapon));
	ActivationOwnedTags.AddTag(VarrumTags::State_SwappingWeapon);

	ActivationBlockedTags.AddTag(VarrumTags::State_Attacking);
	ActivationBlockedTags.AddTag(VarrumTags::State_HitReact);
	ActivationBlockedTags.AddTag(VarrumTags::State_Staggered);
	ActivationBlockedTags.AddTag(VarrumTags::State_Dodging);
	ActivationBlockedTags.AddTag(VarrumTags::State_Casting);
	ActivationBlockedTags.AddTag(VarrumTags::State_SwappingWeapon);
}

void UVarrumGA_SwapWeapon::ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData)
{
	Super::ActivateAbility(Handle, ActorInfo, ActivationInfo, TriggerEventData);
	UVarrumWeaponComponent* Weapon = GetWeapon();
	if (!Weapon || !CommitAbility(Handle, ActorInfo, ActivationInfo) || !Weapon->CycleWeapon())
	{
		EndSelf(true);
		return;
	}

	// Mixing weapons inside a string counts toward a new combo for Crowd Favor.
	SendAttackStarted(VarrumTags::Ability_SwapWeapon);

	const FVarrumWeaponRow* Row = Weapon->GetEquippedRow();
	UAnimMontage* Montage = Row ? Weapon->ResolveMontage(Row->SwapInMontage) : nullptr;
	FOnMontageBlendingOutStarted Callback;
	Callback.BindUObject(this, &UVarrumGA_SwapWeapon::OnMontageBlendOut);
	if (!PlayMontageWithCallback(Montage, Callback))
	{
		ScheduleOrRun(GetTuning().WeaponSwapTime, FTimerDelegate::CreateUObject(this, &ThisClass::EndSelf, false));
	}
}

void UVarrumGA_SwapWeapon::OnMontageBlendOut(UAnimMontage* Montage, bool bInterrupted)
{
	EndSelf(bInterrupted);
}
