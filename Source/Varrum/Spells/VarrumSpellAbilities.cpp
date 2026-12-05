#include "Spells/VarrumSpellAbilities.h"
#include "Characters/VarrumCharacterBase.h"
#include "Combat/VarrumAttributeSet.h"
#include "Combat/VarrumCombatData.h"
#include "Combat/VarrumCombatStatics.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumGameplayTags.h"
#include "Combat/VarrumWeaponComponent.h"
#include "AbilitySystemComponent.h"
#include "Animation/AnimMontage.h"
#include "GameFramework/Character.h"

namespace
{
	FGameplayTag ElementForSchool(EVarrumSpellSchool School)
	{
		switch (School)
		{
		case EVarrumSpellSchool::Earth: return VarrumTags::Element_Earth;
		case EVarrumSpellSchool::Water: return VarrumTags::Element_Water;
		case EVarrumSpellSchool::Wind:  return VarrumTags::Element_Wind;
		default:                        return VarrumTags::Element_Fire;
		}
	}
}

// =====================================================================================
// Base
// =====================================================================================

UVarrumGA_SpellBase::UVarrumGA_SpellBase()
{
	ActivationOwnedTags.AddTag(VarrumTags::State_Casting);

	ActivationBlockedTags.AddTag(VarrumTags::State_Casting);
	ActivationBlockedTags.AddTag(VarrumTags::State_HitReact);
	ActivationBlockedTags.AddTag(VarrumTags::State_Staggered);
	ActivationBlockedTags.AddTag(VarrumTags::State_Dodging);
	ActivationBlockedTags.AddTag(VarrumTags::State_SwappingWeapon);

	// Spells weave into strings: casting cancels attack recovery and block.
	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_Melee);
	CancelAbilitiesWithTag.AddTag(VarrumTags::Ability_Block);
}

const FVarrumSpellRow* UVarrumGA_SpellBase::GetSpellRow() const
{
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(GetAvatarActorFromActorInfo());
	return Subsystem ? Subsystem->FindSpell(SpellId, GetAbilityLevel()) : nullptr;
}

float UVarrumGA_SpellBase::GetCooldownRemaining() const
{
	return FMath::Max(0.f, static_cast<float>(CooldownEndTime - GetWorldTime()));
}

bool UVarrumGA_SpellBase::CheckCost(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	FGameplayTagContainer* OptionalRelevantTags) const
{
	const FVarrumSpellRow* Row = GetSpellRow();
	const UAbilitySystemComponent* ASC = ActorInfo ? ActorInfo->AbilitySystemComponent.Get() : nullptr;
	if (!Row || !ASC)
	{
		return false;
	}
	return ASC->GetNumericAttribute(UVarrumAttributeSet::GetFocusAttribute()) >= Row->FocusCost
		&& Super::CheckCost(Handle, ActorInfo, OptionalRelevantTags);
}

void UVarrumGA_SpellBase::ApplyCost(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo) const
{
	Super::ApplyCost(Handle, ActorInfo, ActivationInfo);
	if (const FVarrumSpellRow* Row = GetSpellRow())
	{
		UVarrumCombatStatics::AddToAttribute(ActorInfo ? ActorInfo->AvatarActor.Get() : nullptr,
			UVarrumAttributeSet::GetFocusAttribute(), -Row->FocusCost);
	}
}

bool UVarrumGA_SpellBase::CheckCooldown(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	FGameplayTagContainer* OptionalRelevantTags) const
{
	return GetWorldTime() >= CooldownEndTime && Super::CheckCooldown(Handle, ActorInfo, OptionalRelevantTags);
}

void UVarrumGA_SpellBase::ApplyCooldown(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo) const
{
	Super::ApplyCooldown(Handle, ActorInfo, ActivationInfo);
	if (const FVarrumSpellRow* Row = GetSpellRow())
	{
		CooldownEndTime = GetWorldTime() + Row->Cooldown;
	}
}

void UVarrumGA_SpellBase::ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData)
{
	Super::ActivateAbility(Handle, ActorInfo, ActivationInfo, TriggerEventData);

	const FVarrumSpellRow* Row = GetSpellRow();
	if (!Row || !CommitAbility(Handle, ActorInfo, ActivationInfo))
	{
		EndSelf(true);
		return;
	}
	ActiveRow = *Row;
	bLanded = false;

	SendAttackStarted(SpellTag);

	if (UVarrumWeaponComponent* Weapon = GetWeapon())
	{
		Weapon->EndHitWindow();
		if (AVarrumCharacterBase* Character = GetVarrumCharacter())
		{
			if (UAnimMontage* Montage = Weapon->ResolveMontage(ActiveRow.CastMontage))
			{
				Character->PlayAnimMontage(Montage);
			}
		}
	}

	ScheduleOrRun(ActiveRow.CastTime, FTimerDelegate::CreateUObject(this, &UVarrumGA_SpellBase::LandSpell));
}

void UVarrumGA_SpellBase::LandSpell()
{
	if (!IsActive() || bLanded)
	{
		return;
	}
	bLanded = true;
	if (ExecuteSpell(ActiveRow))
	{
		EndSelf(false);
	}
}

void UVarrumGA_SpellBase::EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
	const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled)
{
	bLanded = true;
	Super::EndAbility(Handle, ActorInfo, ActivationInfo, bReplicateEndAbility, bWasCancelled);
}

// =====================================================================================
// Stoneskin
// =====================================================================================

UVarrumGA_Stoneskin::UVarrumGA_Stoneskin()
{
	SpellId = TEXT("Stoneskin");
	SpellTag = VarrumTags::Ability_Spell_Stoneskin;
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_Spell_Stoneskin));
}

bool UVarrumGA_Stoneskin::ExecuteSpell(const FVarrumSpellRow& Row)
{
	AActor* Avatar = GetAvatarActorFromActorInfo();
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(Avatar);
	const UVarrumCombatData* Data = Subsystem ? Subsystem->GetCombatData() : nullptr;
	UAbilitySystemComponent* ASC = GetAbilitySystemComponentFromActorInfo();
	if (!Data || !ASC)
	{
		return true;
	}
	UVarrumCombatStatics::ApplyTimedEffect(Avatar, Avatar, Data->StoneskinEffect, Row.Duration, 0.f, VarrumTags::State_Stoneskin);
	// Set after the effect: re-casting refreshes the tag (which zeroes the pool on removal) and then refills it.
	ASC->SetNumericAttributeBase(UVarrumAttributeSet::GetAbsorbShieldAttribute(), Row.Magnitude);
	return true;
}

// =====================================================================================
// Tidal Lash
// =====================================================================================

UVarrumGA_TidalLash::UVarrumGA_TidalLash()
{
	SpellId = TEXT("TidalLash");
	SpellTag = VarrumTags::Ability_Spell_TidalLash;
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_Spell_TidalLash));
}

bool UVarrumGA_TidalLash::ExecuteSpell(const FVarrumSpellRow& Row)
{
	AVarrumCharacterBase* Caster = GetVarrumCharacter();
	if (!Caster)
	{
		return true;
	}

	TArray<AActor*> Targets;
	AActor* Locked = Caster->GetCombatTarget();
	if (Locked && UVarrumCombatStatics::IsAlive(Locked) && UVarrumCombatStatics::IsHostile(Caster, Locked)
		&& FVector::Dist(Locked->GetActorLocation(), Caster->GetActorLocation()) <= Row.Range)
	{
		Targets.Add(Locked);
	}
	TArray<AActor*> InCone;
	UVarrumCombatStatics::FindHostilesInCone(Caster, Row.Range, Row.TargetConeHalfAngle, InCone);
	for (AActor* Candidate : InCone)
	{
		if (Targets.Num() >= FMath::Max(1, Row.MaxTargets))
		{
			break;
		}
		Targets.AddUnique(Candidate);
	}

	FGameplayTagContainer DamageTags(VarrumTags::Damage_Spell);
	DamageTags.AddTag(VarrumTags::Element_Water);

	for (AActor* Target : Targets)
	{
		UVarrumCombatStatics::ApplyDamage(Caster, Target, Row.Magnitude, 0.f, DamageTags);
		UVarrumCombatStatics::ApplyElement(Caster, Target, ElementForSchool(Row.School), Row.StatusDuration, Row.StatusDamagePerTick);

		if (ACharacter* TargetCharacter = Cast<ACharacter>(Target))
		{
			const FVector Pull = (Caster->GetActorLocation() - Target->GetActorLocation()).GetSafeNormal2D() * Row.PullStrength
				+ FVector::UpVector * Row.PullUpward;
			TargetCharacter->LaunchCharacter(Pull, true, true);
		}
	}
	return true;
}

// =====================================================================================
// Gale Step
// =====================================================================================

UVarrumGA_GaleStep::UVarrumGA_GaleStep()
{
	SpellId = TEXT("GaleStep");
	SpellTag = VarrumTags::Ability_Spell_GaleStep;
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_Spell_GaleStep));
	// I-frames for the whole dash: attacks passing through count as dodge-through for Favor.
	ActivationOwnedTags.AddTag(VarrumTags::State_Invulnerable);
	ActivationOwnedTags.AddTag(VarrumTags::State_Dodging);
}

bool UVarrumGA_GaleStep::ExecuteSpell(const FVarrumSpellRow& Row)
{
	const FVector Direction = GetInputDirectionOrForward(/*bBackstepIfNoInput*/ false);
	if (AVarrumCharacterBase* Character = GetVarrumCharacter())
	{
		if (!Character->GetCombatTarget())
		{
			Character->SetActorRotation(Direction.Rotation());
		}
	}
	// Air dash: no gravity, so it carries across gaps.
	return !StartDash(Direction, Row.DashDistance, Row.DashDuration, /*bEnableGravity*/ false);
}

void UVarrumGA_GaleStep::OnDashFinished()
{
	EndSelf(false);
}

// =====================================================================================
// Ember Edge
// =====================================================================================

UVarrumGA_EmberEdge::UVarrumGA_EmberEdge()
{
	SpellId = TEXT("EmberEdge");
	SpellTag = VarrumTags::Ability_Spell_EmberEdge;
	SetAssetTags(FGameplayTagContainer(VarrumTags::Ability_Spell_EmberEdge));
}

bool UVarrumGA_EmberEdge::ExecuteSpell(const FVarrumSpellRow& Row)
{
	AVarrumCharacterBase* Character = GetVarrumCharacter();
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(Character);
	const UVarrumCombatData* Data = Subsystem ? Subsystem->GetCombatData() : nullptr;
	if (!Character || !Data)
	{
		return true;
	}
	UVarrumCombatStatics::ApplyTimedEffect(Character, Character, Data->EmberEdgeEffect, Row.Duration, 0.f, VarrumTags::State_EmberEdge);

	FVarrumWeaponImbue Imbue;
	Imbue.Element = ElementForSchool(Row.School);
	Imbue.StatusDuration = Row.StatusDuration;
	Imbue.DamagePerTick = Row.StatusDamagePerTick;
	Character->SetWeaponImbue(Imbue);
	return true;
}
