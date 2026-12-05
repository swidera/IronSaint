#include "Combat/VarrumCombatStatics.h"
#include "Combat/VarrumAttributeSet.h"
#include "Combat/VarrumCombatData.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumGameplayTags.h"
#include "Combat/VarrumWeaponComponent.h"
#include "Characters/VarrumCharacterBase.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "AbilitySystemComponent.h"
#include "GameplayEffect.h"
#include "GenericTeamAgentInterface.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "CollisionQueryParams.h"

namespace
{
	UAbilitySystemComponent* ASCOf(const AActor* Actor)
	{
		return UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(const_cast<AActor*>(Actor));
	}

	bool IsPlayerSide(const AActor* Actor)
	{
		const APawn* Pawn = Cast<APawn>(Actor);
		return Pawn && Pawn->IsPlayerControlled();
	}

	UVarrumCombatData* DataFor(const UObject* WorldContext)
	{
		const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(WorldContext);
		return Subsystem ? Subsystem->GetCombatData() : nullptr;
	}
}

bool UVarrumCombatStatics::IsAlive(const AActor* Actor)
{
	if (!IsValid(Actor))
	{
		return false;
	}
	const UAbilitySystemComponent* ASC = ASCOf(Actor);
	return !ASC || !ASC->HasMatchingGameplayTag(VarrumTags::State_Dead);
}

bool UVarrumCombatStatics::IsHostile(const AActor* A, const AActor* B)
{
	if (!A || !B || A == B)
	{
		return false;
	}
	return FGenericTeamId::GetAttitude(A, B) == ETeamAttitude::Hostile;
}

bool UVarrumCombatStatics::IsInFrontalCone(const AActor* Defender, const FVector& AttackOrigin, float HalfAngleDegrees)
{
	if (!Defender)
	{
		return false;
	}
	const FVector Forward = Defender->GetActorForwardVector().GetSafeNormal2D();
	const FVector ToAttacker = (AttackOrigin - Defender->GetActorLocation()).GetSafeNormal2D();
	if (ToAttacker.IsNearlyZero())
	{
		return true;
	}
	const float CosHalf = FMath::Cos(FMath::DegreesToRadians(FMath::Clamp(HalfAngleDegrees, 0.f, 180.f)));
	return FVector::DotProduct(Forward, ToAttacker) >= CosHalf;
}

void UVarrumCombatStatics::FindHostilesInCone(const AActor* Source, float Range, float HalfAngleDegrees, TArray<AActor*>& OutTargets)
{
	OutTargets.Reset();
	UWorld* World = Source ? Source->GetWorld() : nullptr;
	if (!World || Range <= 0.f)
	{
		return;
	}

	TArray<FOverlapResult> Overlaps;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(VarrumFindHostiles), false, Source);
	World->OverlapMultiByObjectType(Overlaps, Source->GetActorLocation(), FQuat::Identity,
		FCollisionObjectQueryParams(ECC_Pawn), FCollisionShape::MakeSphere(Range), Params);

	const FVector Origin = Source->GetActorLocation();
	const FVector Forward = Source->GetActorForwardVector().GetSafeNormal2D();
	const float CosHalf = FMath::Cos(FMath::DegreesToRadians(FMath::Clamp(HalfAngleDegrees, 0.f, 180.f)));

	for (const FOverlapResult& Overlap : Overlaps)
	{
		AActor* Candidate = Overlap.GetActor();
		if (!Candidate || OutTargets.Contains(Candidate) || !IsAlive(Candidate) || !IsHostile(Source, Candidate))
		{
			continue;
		}
		const FVector ToCandidate = (Candidate->GetActorLocation() - Origin).GetSafeNormal2D();
		if (HalfAngleDegrees < 180.f && FVector::DotProduct(Forward, ToCandidate) < CosHalf)
		{
			continue;
		}
		OutTargets.Add(Candidate);
	}

	OutTargets.Sort([Origin](const AActor& A, const AActor& B)
	{
		return FVector::DistSquared(A.GetActorLocation(), Origin) < FVector::DistSquared(B.GetActorLocation(), Origin);
	});
}

void UVarrumCombatStatics::SendEvent(AActor* Recipient, const FGameplayTag& EventTag, AActor* Instigator, AActor* Target, float Magnitude,
	const FGameplayTagContainer& InstigatorTags)
{
	if (!Recipient)
	{
		return;
	}
	FGameplayEventData Payload;
	Payload.EventTag = EventTag;
	Payload.Instigator = Instigator;
	Payload.Target = Target;
	Payload.EventMagnitude = Magnitude;
	Payload.InstigatorTags = InstigatorTags;
	UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Recipient, EventTag, Payload);
}

float UVarrumCombatStatics::GetAttribute(const AActor* Actor, const FGameplayAttribute& Attribute)
{
	const UAbilitySystemComponent* ASC = ASCOf(Actor);
	return ASC ? ASC->GetNumericAttribute(Attribute) : 0.f;
}

void UVarrumCombatStatics::AddToAttribute(AActor* Actor, const FGameplayAttribute& Attribute, float Delta)
{
	UAbilitySystemComponent* ASC = ASCOf(Actor);
	if (!ASC || FMath::IsNearlyZero(Delta))
	{
		return;
	}
	ASC->SetNumericAttributeBase(Attribute, ASC->GetNumericAttributeBase(Attribute) + Delta);

	if (Delta < 0.f && Attribute == UVarrumAttributeSet::GetStaminaAttribute())
	{
		if (AVarrumCharacterBase* Character = Cast<AVarrumCharacterBase>(Actor))
		{
			Character->NotifyStaminaSpent();
		}
	}
}

float UVarrumCombatStatics::ApplyDamage(AActor* Instigator, AActor* Target, float Damage, float PoiseDamage, FGameplayTagContainer DamageTags)
{
	UAbilitySystemComponent* TargetASC = ASCOf(Target);
	const UVarrumCombatData* Data = DataFor(Target);
	if (!TargetASC || !Data || !Data->DamageEffect || !IsAlive(Target))
	{
		return 0.f;
	}

	const FVarrumDifficultyRow& Difficulty = UVarrumCombatSubsystem::DifficultyRow(Target);
	float FinalDamage = Damage;
	if (IsPlayerSide(Target))
	{
		FinalDamage *= Difficulty.DamageTakenMultiplier;
	}
	if (IsPlayerSide(Instigator))
	{
		FinalDamage *= Difficulty.DamageDealtMultiplier;
	}

	UAbilitySystemComponent* SourceASC = ASCOf(Instigator);
	UAbilitySystemComponent* SpecASC = SourceASC ? SourceASC : TargetASC;
	FGameplayEffectContextHandle Context = SpecASC->MakeEffectContext();
	FGameplayEffectSpecHandle SpecHandle = SpecASC->MakeOutgoingSpec(Data->DamageEffect, 1.f, Context);
	if (!SpecHandle.IsValid())
	{
		return 0.f;
	}
	SpecHandle.Data->SetSetByCallerMagnitude(VarrumTags::Data_Damage, FinalDamage);
	SpecHandle.Data->SetSetByCallerMagnitude(VarrumTags::Data_PoiseDamage, PoiseDamage);
	SpecHandle.Data->AppendDynamicAssetTags(DamageTags);

	if (SourceASC)
	{
		SourceASC->ApplyGameplayEffectSpecToTarget(*SpecHandle.Data.Get(), TargetASC);
	}
	else
	{
		TargetASC->ApplyGameplayEffectSpecToSelf(*SpecHandle.Data.Get());
	}
	return FinalDamage;
}

void UVarrumCombatStatics::ApplyTimedEffect(AActor* Instigator, AActor* Target, TSubclassOf<UGameplayEffect> EffectClass, float Duration,
	float DamagePerTick, const FGameplayTag& GrantedTag)
{
	UAbilitySystemComponent* TargetASC = ASCOf(Target);
	if (!TargetASC || !EffectClass || Duration <= 0.f)
	{
		return;
	}
	if (GrantedTag.IsValid())
	{
		// Refresh instead of stacking.
		TargetASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(GrantedTag));
	}

	UAbilitySystemComponent* SourceASC = ASCOf(Instigator);
	UAbilitySystemComponent* SpecASC = SourceASC ? SourceASC : TargetASC;
	FGameplayEffectSpecHandle SpecHandle = SpecASC->MakeOutgoingSpec(EffectClass, 1.f, SpecASC->MakeEffectContext());
	if (!SpecHandle.IsValid())
	{
		return;
	}
	SpecHandle.Data->SetSetByCallerMagnitude(VarrumTags::Data_Duration, Duration);
	SpecHandle.Data->SetSetByCallerMagnitude(VarrumTags::Data_Damage, DamagePerTick);
	SpecHandle.Data->SetSetByCallerMagnitude(VarrumTags::Data_PoiseDamage, 0.f);
	// Periodic ticks (Burning) carry Damage.Status so they do not cause flinches.
	SpecHandle.Data->AppendDynamicAssetTags(FGameplayTagContainer(VarrumTags::Damage_Status));
	SpecASC->ApplyGameplayEffectSpecToTarget(*SpecHandle.Data.Get(), TargetASC);
}

bool UVarrumCombatStatics::ApplyElement(AActor* Instigator, AActor* Target, FGameplayTag Element, float StatusDuration, float DamagePerTick)
{
	UAbilitySystemComponent* TargetASC = ASCOf(Target);
	const UVarrumCombatData* Data = DataFor(Target);
	if (!TargetASC || !Data || !IsAlive(Target))
	{
		return false;
	}

	if (Element == VarrumTags::Element_Fire)
	{
		if (TargetASC->HasMatchingGameplayTag(VarrumTags::Status_Soaked))
		{
			TriggerSteamBurst(Instigator, Target);
			return true;
		}
		ApplyTimedEffect(Instigator, Target, Data->BurningEffect, StatusDuration, DamagePerTick, VarrumTags::Status_Burning);
	}
	else if (Element == VarrumTags::Element_Water)
	{
		if (TargetASC->HasMatchingGameplayTag(VarrumTags::Status_Burning))
		{
			TriggerSteamBurst(Instigator, Target);
			return true;
		}
		ApplyTimedEffect(Instigator, Target, Data->SoakedEffect, StatusDuration, 0.f, VarrumTags::Status_Soaked);
	}
	// Earth and Wind combos (Soaked+Earth, Wind+Fire, Wind+Water) arrive with their tier-1 lines in later cycles.
	return false;
}

void UVarrumCombatStatics::TriggerSteamBurst(AActor* Instigator, AActor* Target)
{
	UAbilitySystemComponent* TargetASC = ASCOf(Target);
	UWorld* World = Target ? Target->GetWorld() : nullptr;
	if (!TargetASC || !World)
	{
		return;
	}
	const FVarrumCombatTuningRow& Tuning = UVarrumCombatSubsystem::Tuning(Target);

	FGameplayTagContainer Statuses;
	Statuses.AddTag(VarrumTags::Status_Soaked);
	Statuses.AddTag(VarrumTags::Status_Burning);
	TargetASC->RemoveActiveEffectsWithGrantedTags(Statuses);

	FGameplayTagContainer DamageTags;
	DamageTags.AddTag(VarrumTags::Damage_Combo);
	DamageTags.AddTag(VarrumTags::Combo_SteamBurst);

	// Burst hits the target plus every hostile (to the instigator) within the radius.
	TArray<AActor*> Victims;
	Victims.Add(Target);
	TArray<FOverlapResult> Overlaps;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(VarrumSteamBurst), false, Instigator);
	World->OverlapMultiByObjectType(Overlaps, Target->GetActorLocation(), FQuat::Identity,
		FCollisionObjectQueryParams(ECC_Pawn), FCollisionShape::MakeSphere(Tuning.SteamBurstRadius), Params);
	for (const FOverlapResult& Overlap : Overlaps)
	{
		AActor* Other = Overlap.GetActor();
		if (Other && !Victims.Contains(Other) && IsAlive(Other) && (!Instigator || IsHostile(Instigator, Other)))
		{
			Victims.Add(Other);
		}
	}
	for (AActor* Victim : Victims)
	{
		ApplyDamage(Instigator, Victim, Tuning.SteamBurstDamage, 0.f, DamageTags);
	}

	FGameplayTagContainer ComboTags(VarrumTags::Combo_SteamBurst);
	if (Instigator)
	{
		SendEvent(Instigator, VarrumTags::Event_Favor_ElementalCombo, Instigator, Target, 0.f, ComboTags);
		SendEvent(Instigator, VarrumTags::Event_Combat_ElementalCombo, Instigator, Target, 0.f, ComboTags);
	}
	SendEvent(Target, VarrumTags::Event_Combat_ElementalCombo, Instigator, Target, 0.f, ComboTags);
}

EVarrumHitResult UVarrumCombatStatics::ResolveMeleeHit(AActor* Attacker, AActor* Target, const FHitResult& Hit, const FVarrumAttackParams& Params)
{
	if (!Attacker || !Target || Attacker == Target || !IsAlive(Target))
	{
		return EVarrumHitResult::None;
	}
	UAbilitySystemComponent* TargetASC = ASCOf(Target);
	if (!TargetASC)
	{
		return EVarrumHitResult::None;
	}

	const FVarrumCombatTuningRow& Tuning = UVarrumCombatSubsystem::Tuning(Attacker);
	const FVarrumDifficultyRow& Difficulty = UVarrumCombatSubsystem::DifficultyRow(Attacker);

	// 1) I-frames: the attack passes through.
	if (TargetASC->HasMatchingGameplayTag(VarrumTags::State_Invulnerable))
	{
		SendEvent(Target, VarrumTags::Event_Combat_DodgeThrough, Attacker, Target);
		SendEvent(Target, VarrumTags::Event_Favor_DodgeThrough, Attacker, Target);
		return EVarrumHitResult::Dodged;
	}

	// 2) Held block, frontal only. No timing involved.
	bool bGuardBroken = false;
	if (!Params.bUnblockable
		&& TargetASC->HasMatchingGameplayTag(VarrumTags::State_Blocking)
		&& IsInFrontalCone(Target, Attacker->GetActorLocation(), Tuning.BlockConeHalfAngle))
	{
		float Cost = Tuning.BlockStaminaCost * Params.BlockCostMultiplier;
		if (IsPlayerSide(Target))
		{
			Cost *= Difficulty.BlockStaminaCostMultiplier;
		}
		if (const AVarrumCharacterBase* TargetCharacter = Cast<AVarrumCharacterBase>(Target))
		{
			if (const UVarrumWeaponComponent* Weapon = TargetCharacter->GetWeaponComponent())
			{
				if (const FVarrumWeaponRow* Row = Weapon->GetEquippedRow())
				{
					Cost *= Row->BlockCostMultiplier;
				}
			}
		}

		const float Stamina = GetAttribute(Target, UVarrumAttributeSet::GetStaminaAttribute());
		if (Stamina >= Cost)
		{
			AddToAttribute(Target, UVarrumAttributeSet::GetStaminaAttribute(), -Cost);
			if (const UVarrumCombatData* Data = DataFor(Target))
			{
				// Counter-finisher hook (Halden's Stance consumes this later).
				ApplyTimedEffect(Target, Target, Data->CounterReadyEffect, Tuning.CounterReadyDuration, 0.f, VarrumTags::State_CounterReady);
			}
			SendEvent(Target, VarrumTags::Event_Combat_Blocked, Attacker, Target, Cost);
			return EVarrumHitResult::Blocked;
		}

		// Not enough stamina: guard breaks, reduced damage goes through.
		AddToAttribute(Target, UVarrumAttributeSet::GetStaminaAttribute(), -Stamina);
		SendEvent(Target, VarrumTags::Event_Combat_GuardBreak, Attacker, Target);
		bGuardBroken = true;
	}

	// 3) Damage.
	FGameplayTagContainer DamageTags(VarrumTags::Damage_Melee);
	if (Params.bCounterFinisher)
	{
		DamageTags.AddTag(VarrumTags::Damage_CounterFinisher);
	}
	const float DamageScale = bGuardBroken ? Tuning.GuardBreakDamageMultiplier : 1.f;
	const float Dealt = ApplyDamage(Attacker, Target, Params.Damage * DamageScale, Params.PoiseDamage, DamageTags);

	// 4) Weapon imbue (Ember Edge) -> Burning, or Soaked+Fire steam burst.
	const UAbilitySystemComponent* AttackerASC = ASCOf(Attacker);
	if (AttackerASC && AttackerASC->HasMatchingGameplayTag(VarrumTags::State_EmberEdge))
	{
		if (const AVarrumCharacterBase* AttackerCharacter = Cast<AVarrumCharacterBase>(Attacker))
		{
			const FVarrumWeaponImbue& Imbue = AttackerCharacter->GetWeaponImbue();
			if (Imbue.Element.IsValid())
			{
				ApplyElement(Attacker, Target, Imbue.Element, Imbue.StatusDuration, Imbue.DamagePerTick);
			}
		}
	}

	// 5) Focus regains on melee hits.
	AddToAttribute(Attacker, UVarrumAttributeSet::GetFocusAttribute(), Tuning.FocusPerMeleeHit);

	FGameplayTagContainer AttackTags;
	if (Params.AttackTag.IsValid())
	{
		AttackTags.AddTag(Params.AttackTag);
	}
	SendEvent(Attacker, VarrumTags::Event_Combat_MeleeHit, Attacker, Target, Dealt, AttackTags);

	return bGuardBroken ? EVarrumHitResult::GuardBroken : EVarrumHitResult::Hit;
}
