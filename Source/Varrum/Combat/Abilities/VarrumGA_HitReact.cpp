#include "Combat/Abilities/VarrumGA_HitReact.h"
#include "Characters/VarrumCharacterBase.h"
#include "Combat/VarrumCombatTypes.h"
#include "Combat/VarrumGameplayTags.h"
#include "Combat/VarrumWeaponComponent.h"
#include "AbilitySystemComponent.h"
#include "Animation/AnimMontage.h"

UVarrumGA_HitReact::UVarrumGA_HitReact()
{
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_HitReact));
	ActivationOwnedTags.AddTag(VarrumTags::State_HitReact);

	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_Melee);
	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_Block);
	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_Spell);
	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_SwapWeapon);

	// A new hit restarts the reaction.
	bRetriggerInstancedAbility = true;

	const FGameplayTag TriggerTags[] = { VarrumTags::Event_Combat_HitReact, VarrumTags::Event_Combat_Stagger, VarrumTags::Event_Combat_GuardBreak };
	for (const FGameplayTag& Trigger : TriggerTags)
	{
		FAbilityTriggerData TriggerData;
		TriggerData.TriggerTag = Trigger;
		TriggerData.TriggerSource = EGameplayAbilityTriggerSource::GameplayEvent;
		AbilityTriggers.Add(TriggerData);
	}
}

void UVarrumGA_HitReact::ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData)
{
	Super::ActivateAbility(Handle, ActorInfo, ActivationInfo, TriggerEventData);
	if (!CommitAbility(Handle, ActorInfo, ActivationInfo))
	{
		EndSelf(true);
		return;
	}

	AVarrumCharacterBase* Character = GetVarrumCharacter();
	if (UVarrumWeaponComponent* Weapon = GetWeapon())
	{
		Weapon->EndHitWindow();
	}

	const FVarrumCombatTuningRow& Tuning = GetTuning();
	FGameplayTag EventTag = VarrumTags::Event_Combat_HitReact;
	if (TriggerEventData)
	{
		EventTag = TriggerEventData->EventTag;
	}
	const bool bStagger = EventTag == VarrumTags::Event_Combat_Stagger || EventTag == VarrumTags::Event_Combat_GuardBreak;

	float FallbackDuration = Tuning.HitReactDuration;
	TSoftObjectPtr<UAnimMontage> MontageRef;
	if (bStagger)
	{
		FallbackDuration = EventTag == VarrumTags::Event_Combat_GuardBreak ? Tuning.GuardBreakDuration : Tuning.StaggerDuration;
		if (UAbilitySystemComponent* ASC = GetAbilitySystemComponentFromActorInfo())
		{
			ASC->AddLooseGameplayTag(VarrumTags::State_Staggered);
			bAddedStaggerTag = true;
		}
		if (Character)
		{
			MontageRef = Character->StaggerMontage;
		}
	}
	else if (Character && Character->HitReactMontages.Num() > 0)
	{
		// Front or back reaction from the instigator's position.
		int32 Index = 0;
		const AActor* Source = TriggerEventData ? TriggerEventData->Instigator.Get() : nullptr;
		if (Source && Character->HitReactMontages.Num() > 1)
		{
			const FVector ToSource = (Source->GetActorLocation() - Character->GetActorLocation()).GetSafeNormal2D();
			Index = FVector::DotProduct(Character->GetActorForwardVector(), ToSource) >= 0.f ? 0 : 1;
		}
		MontageRef = Character->HitReactMontages[Index];
	}

	++Serial;
	UVarrumWeaponComponent* Weapon = GetWeapon();
	UAnimMontage* Montage = Weapon ? Weapon->ResolveMontage(MontageRef) : MontageRef.LoadSynchronous();
	FOnMontageBlendingOutStarted Callback;
	Callback.BindUObject(this, &UVarrumGA_HitReact::OnMontageBlendOut, Serial);
	if (!PlayMontageWithCallback(Montage, Callback))
	{
		ScheduleOrRun(FallbackDuration, FTimerDelegate::CreateUObject(this, &ThisClass::EndSelf, false));
	}
}

void UVarrumGA_HitReact::OnMontageBlendOut(UAnimMontage* Montage, bool bInterrupted, int32 InSerial)
{
	if (InSerial == Serial)
	{
		EndSelf(bInterrupted);
	}
}

void UVarrumGA_HitReact::EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled)
{
	++Serial;
	if (bAddedStaggerTag)
	{
		if (UAbilitySystemComponent* ASC = GetAbilitySystemComponentFromActorInfo())
		{
			ASC->RemoveLooseGameplayTag(VarrumTags::State_Staggered);
		}
		bAddedStaggerTag = false;
	}
	if (bWasCancelled)
	{
		StopAbilityMontage();
	}
	Super::EndAbility(Handle, ActorInfo, ActivationInfo, bReplicateEndAbility, bWasCancelled);
}
