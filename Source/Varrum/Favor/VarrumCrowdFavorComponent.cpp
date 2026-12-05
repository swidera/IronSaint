#include "Favor/VarrumCrowdFavorComponent.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumGameplayTags.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystemGlobals.h"
#include "Abilities/GameplayAbilityTypes.h"
#include "Engine/World.h"

UVarrumCrowdFavorComponent::UVarrumCrowdFavorComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = true;
}

const UVarrumFavorTuning* UVarrumCrowdFavorComponent::GetTuning() const
{
	if (TuningOverride)
	{
		return TuningOverride;
	}
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(this);
	if (const UVarrumFavorTuning* FromData = Subsystem ? Subsystem->GetFavorTuning() : nullptr)
	{
		return FromData;
	}
	// No asset yet: class defaults carry the plan's numbers.
	return GetDefault<UVarrumFavorTuning>();
}

double UVarrumCrowdFavorComponent::Now() const
{
	const UWorld* World = GetWorld();
	return World ? World->GetTimeSeconds() : 0.0;
}

void UVarrumCrowdFavorComponent::BeginPlay()
{
	Super::BeginPlay();

	if (UAbilitySystemComponent* ASC = UAbilitySystemGlobals::GetAbilitySystemComponentFromActor(GetOwner()))
	{
		EventFilter.Reset();
		EventFilter.AddTag(VarrumTags::Event_Combat_AttackStarted);
		EventFilter.AddTag(VarrumTags::Event_Combat_MeleeHit);
		EventFilter.AddTag(VarrumTags::Event_Combat_HitTaken);
		EventFilter.AddTag(VarrumTags::Event_Combat_Kill);
		EventFilter.AddTag(VarrumTags::Event_Favor_NewCombo);
		EventFilter.AddTag(VarrumTags::Event_Favor_DodgeThrough);
		EventFilter.AddTag(VarrumTags::Event_Favor_ElementalCombo);
		EventFilter.AddTag(VarrumTags::Event_Favor_EnvironmentalKill);
		EventFilter.AddTag(VarrumTags::Event_Favor_ClutchKill);
		EventHandle = ASC->AddGameplayEventTagContainerDelegate(EventFilter,
			FGameplayEventTagMulticastDelegate::FDelegate::CreateUObject(this, &UVarrumCrowdFavorComponent::HandleGameplayEvent));
		BoundASC = ASC;
	}

	ResetForFight();
}

void UVarrumCrowdFavorComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UAbilitySystemComponent* ASC = BoundASC.Get())
	{
		ASC->RemoveGameplayEventTagContainerDelegate(EventFilter, EventHandle);
	}
	BoundASC.Reset();
	Super::EndPlay(EndPlayReason);
}

void UVarrumCrowdFavorComponent::ResetForFight()
{
	const UVarrumFavorTuning* Tuning = GetTuning();
	CurrentString.Reset();
	LastStringKey.Reset();
	RepeatCount = 0;
	PenaltyEndTime = 0.0;
	bClutchArmed = false;
	LastAttackTime = Now();
	const float Old = Favor;
	Favor = FMath::Clamp(Tuning->StartFavor, 0.f, Tuning->MaxFavor);
	OnFavorChanged.Broadcast(Favor, Favor - Old);
	UpdateIntensity(/*bForceBroadcast*/ true);
}

float UVarrumCrowdFavorComponent::GetFavorNormalized() const
{
	const float Max = GetTuning()->MaxFavor;
	return Max > 0.f ? Favor / Max : 0.f;
}

bool UVarrumCrowdFavorComponent::IsRepetitionPenaltyActive() const
{
	return Now() < PenaltyEndTime;
}

FName UVarrumCrowdFavorComponent::GetCrowdCueName() const
{
	const UVarrumFavorTuning* Tuning = GetTuning();
	switch (Intensity)
	{
	case EVarrumCrowdIntensity::High: return Tuning->CrowdCueHigh;
	case EVarrumCrowdIntensity::Mid:  return Tuning->CrowdCueMid;
	default:                          return Tuning->CrowdCueLow;
	}
}

float UVarrumCrowdFavorComponent::AddFavor(FGameplayTag Source, float BaseAmount)
{
	if (BaseAmount <= 0.f)
	{
		return 0.f;
	}
	const UVarrumFavorTuning* Tuning = GetTuning();
	const float Amount = BaseAmount * (IsRepetitionPenaltyActive() ? Tuning->RepetitionGainMultiplier : 1.f);
	const float Before = Favor;
	SetFavor(Favor + Amount);
	const float Added = Favor - Before;
	OnFavorGained.Broadcast(Source, Added);
	return Added;
}

bool UVarrumCrowdFavorComponent::SpendFavor(float Amount)
{
	if (Amount <= 0.f || Favor < Amount)
	{
		return false;
	}
	SetFavor(Favor - Amount);
	return true;
}

void UVarrumCrowdFavorComponent::SetFavor(float NewFavor)
{
	const UVarrumFavorTuning* Tuning = GetTuning();
	const float Old = Favor;
	Favor = FMath::Clamp(NewFavor, 0.f, Tuning->MaxFavor);
	if (FMath::IsNearlyEqual(Old, Favor))
	{
		return;
	}
	OnFavorChanged.Broadcast(Favor, Favor - Old);

	const float Thresholds[] = { Tuning->ExecutionThreshold, Tuning->GearThrowThreshold, Tuning->ShardChargeThreshold };
	for (const float Threshold : Thresholds)
	{
		if (Old < Threshold && Favor >= Threshold)
		{
			OnThresholdReached.Broadcast(Threshold);
		}
		else if (Old >= Threshold && Favor < Threshold)
		{
			OnThresholdLost.Broadcast(Threshold);
		}
	}
	UpdateIntensity(false);
}

void UVarrumCrowdFavorComponent::UpdateIntensity(bool bForceBroadcast)
{
	const UVarrumFavorTuning* Tuning = GetTuning();
	EVarrumCrowdIntensity NewIntensity = EVarrumCrowdIntensity::Low;
	if (Favor >= Tuning->HighIntensityFavor)
	{
		NewIntensity = EVarrumCrowdIntensity::High;
	}
	else if (Favor >= Tuning->MidIntensityFavor)
	{
		NewIntensity = EVarrumCrowdIntensity::Mid;
	}
	if (bForceBroadcast || NewIntensity != Intensity)
	{
		Intensity = NewIntensity;
		OnCrowdIntensityChanged.Broadcast(Intensity, GetCrowdCueName());
	}
}

void UVarrumCrowdFavorComponent::HandleGameplayEvent(FGameplayTag EventTag, const FGameplayEventData* Payload)
{
	const UVarrumFavorTuning* Tuning = GetTuning();

	if (EventTag == VarrumTags::Event_Combat_AttackStarted)
	{
		LastAttackTime = Now();
		if (Payload && Payload->InstigatorTags.Num() > 0)
		{
			RecordAttackToken(Payload->InstigatorTags.First());
		}
	}
	else if (EventTag == VarrumTags::Event_Combat_MeleeHit)
	{
		LastAttackTime = Now();
	}
	else if (EventTag == VarrumTags::Event_Favor_NewCombo)
	{
		AddFavor(EventTag, Tuning->NewComboGain);
	}
	else if (EventTag == VarrumTags::Event_Favor_DodgeThrough)
	{
		AddFavor(EventTag, Tuning->DodgeThroughGain);
	}
	else if (EventTag == VarrumTags::Event_Favor_ElementalCombo)
	{
		AddFavor(EventTag, Tuning->ElementalComboGain);
	}
	else if (EventTag == VarrumTags::Event_Favor_EnvironmentalKill)
	{
		AddFavor(EventTag, Tuning->EnvironmentalKillGain);
	}
	else if (EventTag == VarrumTags::Event_Favor_ClutchKill)
	{
		AddFavor(EventTag, Tuning->ClutchKillGain);
	}
	else if (EventTag == VarrumTags::Event_Combat_HitTaken)
	{
		if (Payload && Payload->EventMagnitude > 0.f && Payload->EventMagnitude <= Tuning->ClutchHealthFraction)
		{
			bClutchArmed = true;
			ClutchArmedTime = Now();
		}
	}
	else if (EventTag == VarrumTags::Event_Combat_Kill)
	{
		if (Payload && Payload->InstigatorTags.HasTag(VarrumTags::Damage_Environmental))
		{
			AddFavor(VarrumTags::Event_Favor_EnvironmentalKill, Tuning->EnvironmentalKillGain);
		}
		const bool bClutchValid = bClutchArmed
			&& (Tuning->ClutchArmedDuration <= 0.f || Now() - ClutchArmedTime <= Tuning->ClutchArmedDuration);
		if (bClutchValid)
		{
			AddFavor(VarrumTags::Event_Favor_ClutchKill, Tuning->ClutchKillGain);
		}
		bClutchArmed = false;
	}
}

void UVarrumCrowdFavorComponent::RecordAttackToken(const FGameplayTag& Token)
{
	const UVarrumFavorTuning* Tuning = GetTuning();
	if (CurrentString.Num() > 0 && Now() - LastStringInputTime > Tuning->StringBreakTime)
	{
		FinishString();
	}
	CurrentString.Add(Token.GetTagName());
	LastStringInputTime = Now();
}

void UVarrumCrowdFavorComponent::FinishString()
{
	const UVarrumFavorTuning* Tuning = GetTuning();
	if (CurrentString.Num() >= Tuning->MinStringLength)
	{
		FString Key;
		for (const FName& Token : CurrentString)
		{
			Key += Token.ToString();
			Key += TEXT("|");
		}

		const bool bSameAsLast = Key == LastStringKey;
		RepeatCount = bSameAsLast ? RepeatCount + 1 : 1;
		if (RepeatCount >= Tuning->RepetitionCount)
		{
			PenaltyEndTime = Now() + Tuning->RepetitionPenaltyDuration;
		}
		if (!bSameAsLast)
		{
			AddFavor(VarrumTags::Event_Favor_NewCombo, Tuning->NewComboGain);
		}
		LastStringKey = Key;
	}
	CurrentString.Reset();
}

void UVarrumCrowdFavorComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	const UVarrumFavorTuning* Tuning = GetTuning();
	const double Time = Now();

	if (CurrentString.Num() > 0 && Time - LastStringInputTime > Tuning->StringBreakTime)
	{
		FinishString();
	}

	if (Time - LastAttackTime > Tuning->DecayDelay && Favor > 0.f)
	{
		const float DecayMultiplier = UVarrumCombatSubsystem::DifficultyRow(this).FavorDecayMultiplier; // Story = 0
		if (DecayMultiplier > 0.f)
		{
			SetFavor(Favor - Tuning->DecayPerSecond * DecayMultiplier * DeltaTime);
		}
	}
}
