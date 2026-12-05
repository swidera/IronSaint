#include "Combat/VarrumGameplayEffects.h"
#include "Combat/VarrumAttributeSet.h"
#include "Combat/VarrumGameplayTags.h"
#include "GameplayEffectComponents/TargetTagsGameplayEffectComponent.h"

namespace
{
	FGameplayModifierInfo MakeSetByCallerMod(const FGameplayAttribute& Attribute, const FGameplayTag& DataTag)
	{
		FGameplayModifierInfo Mod;
		Mod.Attribute = Attribute;
		// ModifierOp defaults to additive.
		FSetByCallerFloat SetByCaller;
		SetByCaller.DataTag = DataTag;
		Mod.ModifierMagnitude = FGameplayEffectModifierMagnitude(SetByCaller);
		return Mod;
	}
}

UVarrumGE_Damage::UVarrumGE_Damage()
{
	DurationPolicy = EGameplayEffectDurationType::Instant;
	// Order matters: poise first, so the Damage callback already knows whether poise broke.
	Modifiers.Add(MakeSetByCallerMod(UVarrumAttributeSet::GetPoiseDamageAttribute(), VarrumTags::Data_PoiseDamage));
	Modifiers.Add(MakeSetByCallerMod(UVarrumAttributeSet::GetDamageAttribute(), VarrumTags::Data_Damage));
}

UVarrumGE_TimedTag::UVarrumGE_TimedTag()
{
	DurationPolicy = EGameplayEffectDurationType::HasDuration;
	FSetByCallerFloat SetByCaller;
	SetByCaller.DataTag = VarrumTags::Data_Duration;
	DurationMagnitude = FGameplayEffectModifierMagnitude(SetByCaller);
}

void UVarrumGE_TimedTag::GrantTargetTag(const FGameplayTag& Tag)
{
	// UE 5.3+: granted tags live in a GE component rather than InheritableOwnedTagsContainer.
	UTargetTagsGameplayEffectComponent* TagsComponent =
		CreateDefaultSubobject<UTargetTagsGameplayEffectComponent>(TEXT("TargetTags"));
	FInheritedTagContainer TagChanges;
	TagChanges.AddTag(Tag);
	TagsComponent->SetAndApplyTargetTagChanges(TagChanges);
	GEComponents.Add(TagsComponent);
}

UVarrumGE_Soaked::UVarrumGE_Soaked()
{
	GrantTargetTag(VarrumTags::Status_Soaked);
}

UVarrumGE_Burning::UVarrumGE_Burning()
{
	GrantTargetTag(VarrumTags::Status_Burning);
	// Tick interval is structural (1 s); damage per tick is SetByCaller from DT_Spells.StatusDamagePerTick.
	Period = FScalableFloat(1.f);
	bExecutePeriodicEffectOnApplication = false;
	Modifiers.Add(MakeSetByCallerMod(UVarrumAttributeSet::GetDamageAttribute(), VarrumTags::Data_Damage));
}

UVarrumGE_Stoneskin::UVarrumGE_Stoneskin()
{
	GrantTargetTag(VarrumTags::State_Stoneskin);
}

UVarrumGE_EmberEdge::UVarrumGE_EmberEdge()
{
	GrantTargetTag(VarrumTags::State_EmberEdge);
}

UVarrumGE_CounterReady::UVarrumGE_CounterReady()
{
	GrantTargetTag(VarrumTags::State_CounterReady);
}
