#include "Combat/Abilities/VarrumGA_MeleeAttack.h"
#include "Characters/VarrumCharacterBase.h"
#include "Combat/VarrumCombatStatics.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumGameplayTags.h"
#include "Combat/VarrumWeaponComponent.h"
#include "AbilitySystemComponent.h"
#include "Animation/AnimMontage.h"

UVarrumGA_MeleeAttack::UVarrumGA_MeleeAttack()
{
	ActivationOwnedTags.AddTag(VarrumTags::State_Attacking);

	ActivationBlockedTags.AddTag(VarrumTags::State_Attacking);
	ActivationBlockedTags.AddTag(VarrumTags::State_HitReact);
	ActivationBlockedTags.AddTag(VarrumTags::State_Staggered);
	ActivationBlockedTags.AddTag(VarrumTags::State_Dodging);
	ActivationBlockedTags.AddTag(VarrumTags::State_Blocking);
	ActivationBlockedTags.AddTag(VarrumTags::State_SwappingWeapon);
	ActivationBlockedTags.AddTag(VarrumTags::State_Casting);
}

UVarrumGA_LightAttack::UVarrumGA_LightAttack()
{
	AttackKind = EVarrumAttackKind::Light;
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_Melee_Light));
}

UVarrumGA_HeavyAttack::UVarrumGA_HeavyAttack()
{
	AttackKind = EVarrumAttackKind::Heavy;
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_Melee_Heavy));
}

FGameplayTag UVarrumGA_MeleeAttack::GetAttackTag() const
{
	if (AttackKind == EVarrumAttackKind::Light)
	{
		return VarrumTags::Ability_Melee_Light;
	}
	return VarrumTags::Ability_Melee_Heavy;
}

void UVarrumGA_MeleeAttack::ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData)
{
	Super::ActivateAbility(Handle, ActorInfo, ActivationInfo, TriggerEventData);

	StepIndex = INDEX_NONE;
	bInputQueued = false;
	bComboOpen = false;

	if (!CommitAbility(Handle, ActorInfo, ActivationInfo) || !AdvanceStep())
	{
		EndSelf(true);
	}
}

bool UVarrumGA_MeleeAttack::AdvanceStep()
{
	UVarrumWeaponComponent* Weapon = GetWeapon();
	const FVarrumWeaponRow* WeaponRow = Weapon ? Weapon->GetEquippedRow() : nullptr;
	const TArray<FName>* Steps = Weapon ? Weapon->GetAttackSteps(AttackKind) : nullptr;
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(GetAvatarActorFromActorInfo());
	const int32 NextIndex = StepIndex + 1;
	if (!WeaponRow || !Steps || !Subsystem || !Steps->IsValidIndex(NextIndex))
	{
		return false;
	}
	const FVarrumAttackStepRow* StepRow = Subsystem->FindAttackStep((*Steps)[NextIndex]);
	if (!StepRow)
	{
		return false;
	}

	// Stamina: an attack needs some stamina left; it may drain to zero.
	const float Cost = AttackKind == EVarrumAttackKind::Light ? WeaponRow->LightStaminaCost : WeaponRow->HeavyStaminaCost;
	if (Cost > 0.f && GetStamina() <= 0.f)
	{
		return false;
	}
	SpendStamina(Cost);

	// New step.
	ClearAbilityTimers();
	Weapon->EndHitWindow();
	StepIndex = NextIndex;
	CurrentStep = *StepRow;
	const int32 Serial = ++StepSerial;
	StepStartTime = GetWorldTime();
	bInputQueued = false;
	bComboOpen = false;

	FaceAssistTarget();
	SetHyperArmor(CurrentStep.bHyperArmor);

	// Attack parameters for the weapon trace.
	const FVarrumCombatTuningRow& Tuning = GetTuning();
	FVarrumAttackParams Params;
	Params.Damage = WeaponRow->BaseDamage * (WeaponRow->DamageIndex / 100.f) * CurrentStep.DamageMultiplier;
	Params.PoiseDamage = CurrentStep.PoiseDamage;
	Params.BlockCostMultiplier = CurrentStep.BlockCostMultiplier;
	Params.AttackTag = GetAttackTag();

	// Counter-finisher hook: after a blocked hit, the next attack is a counter-finisher once the
	// Father's Way capstone (Skill.HaldensStance) is owned.
	UAbilitySystemComponent* ASC = GetAbilitySystemComponentFromActorInfo();
	if (ASC && ASC->HasMatchingGameplayTag(VarrumTags::State_CounterReady) && ASC->HasMatchingGameplayTag(VarrumTags::Skill_HaldensStance))
	{
		Params.bCounterFinisher = true;
		Params.Damage *= Tuning.CounterFinisherDamageMultiplier;
		ASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(VarrumTags::State_CounterReady));
		AActor* Avatar = GetAvatarActorFromActorInfo();
		UVarrumCombatStatics::SendEvent(Avatar, VarrumTags::Event_Combat_CounterFinisher, Avatar, Avatar);
	}
	Weapon->SetAttackParams(Params);

	SendAttackStarted(GetAttackTag());

	// Montage, if W10 has delivered one.
	UAnimMontage* Montage = Weapon->ResolveMontage(CurrentStep.Montage);
	FOnMontageBlendingOutStarted Callback;
	Callback.BindUObject(this, &UVarrumGA_MeleeAttack::OnStepMontageBlendOut, Serial);
	const bool bPlayed = PlayMontageWithCallback(Montage, Callback);
	if (!bPlayed)
	{
		StopAbilityMontage(); // previous step's montage, if any
	}

	const bool bUseFallbackWindow = !bPlayed || CurrentStep.bUseFallbackWindow;
	Weapon->SetAcceptNotifyWindows(!bUseFallbackWindow);
	if (bUseFallbackWindow)
	{
		ScheduleOrRun(CurrentStep.HitWindowStart, FTimerDelegate::CreateUObject(this, &ThisClass::OnHitWindowOpen, Serial));
		ScheduleOrRun(FMath::Max(CurrentStep.HitWindowEnd, CurrentStep.HitWindowStart + KINDA_SMALL_NUMBER),
			FTimerDelegate::CreateUObject(this, &ThisClass::OnHitWindowClose, Serial));
	}
	if (!bPlayed)
	{
		ScheduleOrRun(CurrentStep.StepDuration, FTimerDelegate::CreateUObject(this, &ThisClass::OnStepFinished, Serial));
	}
	if (Steps->IsValidIndex(StepIndex + 1))
	{
		ScheduleOrRun(CurrentStep.ComboOpenTime, FTimerDelegate::CreateUObject(this, &ThisClass::OnComboOpen, Serial));
	}
	return true;
}

void UVarrumGA_MeleeAttack::FaceAssistTarget() const
{
	AVarrumCharacterBase* Character = GetVarrumCharacter();
	if (!Character)
	{
		return;
	}
	const FVarrumCombatTuningRow& Tuning = GetTuning();

	AActor* Target = Character->GetCombatTarget();
	if (!Target || !UVarrumCombatStatics::IsAlive(Target))
	{
		TArray<AActor*> Candidates;
		UVarrumCombatStatics::FindHostilesInCone(Character, Tuning.AttackAssistRange, Tuning.AttackAssistMaxAngle, Candidates);
		Target = Candidates.Num() > 0 ? Candidates[0] : nullptr;
	}
	if (Target)
	{
		const FVector ToTarget = (Target->GetActorLocation() - Character->GetActorLocation()).GetSafeNormal2D();
		if (!ToTarget.IsNearlyZero())
		{
			Character->SetActorRotation(ToTarget.Rotation());
		}
	}
}

void UVarrumGA_MeleeAttack::SetHyperArmor(bool bEnable)
{
	UAbilitySystemComponent* ASC = GetAbilitySystemComponentFromActorInfo();
	if (!ASC || bEnable == bHyperArmorApplied)
	{
		return;
	}
	if (bEnable)
	{
		ASC->AddLooseGameplayTag(VarrumTags::State_HyperArmor);
	}
	else
	{
		ASC->RemoveLooseGameplayTag(VarrumTags::State_HyperArmor);
	}
	bHyperArmorApplied = bEnable;
}

void UVarrumGA_MeleeAttack::InputPressed(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo)
{
	Super::InputPressed(Handle, ActorInfo, ActivationInfo);
	if (GetWorldTime() - StepStartTime >= CurrentStep.InputBufferStart)
	{
		bInputQueued = true;
		if (bComboOpen)
		{
			TryChain();
		}
	}
}

void UVarrumGA_MeleeAttack::TryChain()
{
	if (!bInputQueued)
	{
		return;
	}
	bInputQueued = false;
	if (!AdvanceStep())
	{
		// No stamina or no more steps: let the current step finish normally.
		bComboOpen = false;
	}
}

void UVarrumGA_MeleeAttack::OnHitWindowOpen(int32 Serial)
{
	if (Serial == StepSerial)
	{
		if (UVarrumWeaponComponent* Weapon = GetWeapon())
		{
			Weapon->BeginHitWindow();
		}
	}
}

void UVarrumGA_MeleeAttack::OnHitWindowClose(int32 Serial)
{
	if (Serial == StepSerial)
	{
		if (UVarrumWeaponComponent* Weapon = GetWeapon())
		{
			Weapon->EndHitWindow();
		}
	}
}

void UVarrumGA_MeleeAttack::OnComboOpen(int32 Serial)
{
	if (Serial != StepSerial)
	{
		return;
	}
	bComboOpen = true;
	TryChain();
}

void UVarrumGA_MeleeAttack::OnStepFinished(int32 Serial)
{
	if (Serial == StepSerial)
	{
		EndSelf(false);
	}
}

void UVarrumGA_MeleeAttack::OnStepMontageBlendOut(UAnimMontage* Montage, bool bInterrupted, int32 Serial)
{
	if (Serial != StepSerial)
	{
		return; // an earlier step's montage being replaced by the next step
	}
	EndSelf(bInterrupted);
}

void UVarrumGA_MeleeAttack::EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled)
{
	++StepSerial;
	if (UVarrumWeaponComponent* Weapon = GetWeapon())
	{
		Weapon->EndHitWindow();
		Weapon->SetAcceptNotifyWindows(true);
	}
	SetHyperArmor(false);
	if (bWasCancelled)
	{
		StopAbilityMontage();
	}
	StepIndex = INDEX_NONE;
	bInputQueued = false;
	bComboOpen = false;
	Super::EndAbility(Handle, ActorInfo, ActivationInfo, bReplicateEndAbility, bWasCancelled);
}
