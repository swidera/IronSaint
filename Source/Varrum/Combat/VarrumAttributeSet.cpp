#include "Combat/VarrumAttributeSet.h"
#include "Combat/VarrumGameplayTags.h"
#include "Characters/VarrumCharacterBase.h"
#include "GameplayEffectExtension.h"

UVarrumAttributeSet::UVarrumAttributeSet()
{
	// Real values come from DT_CharacterStats via AVarrumCharacterBase::InitializeAttributesFromData.
	InitHealth(1.f);
	InitMaxHealth(1.f);
	InitStamina(0.f);
	InitMaxStamina(1.f);
	InitFocus(0.f);
	InitMaxFocus(1.f);
	InitPoise(0.f);
	InitMaxPoise(1.f);
	InitAbsorbShield(0.f);
	InitDamage(0.f);
	InitPoiseDamage(0.f);
}

void UVarrumAttributeSet::ClampToMax(const FGameplayAttribute& Attribute, float& NewValue) const
{
	if (Attribute == GetHealthAttribute())
	{
		NewValue = FMath::Clamp(NewValue, 0.f, GetMaxHealth());
	}
	else if (Attribute == GetStaminaAttribute())
	{
		NewValue = FMath::Clamp(NewValue, 0.f, GetMaxStamina());
	}
	else if (Attribute == GetFocusAttribute())
	{
		NewValue = FMath::Clamp(NewValue, 0.f, GetMaxFocus());
	}
	else if (Attribute == GetPoiseAttribute())
	{
		NewValue = FMath::Clamp(NewValue, 0.f, GetMaxPoise());
	}
	else if (Attribute == GetAbsorbShieldAttribute())
	{
		NewValue = FMath::Max(NewValue, 0.f);
	}
}

void UVarrumAttributeSet::PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue)
{
	Super::PreAttributeChange(Attribute, NewValue);
	ClampToMax(Attribute, NewValue);
}

void UVarrumAttributeSet::PreAttributeBaseChange(const FGameplayAttribute& Attribute, float& NewValue) const
{
	Super::PreAttributeBaseChange(Attribute, NewValue);
	ClampToMax(Attribute, NewValue);
}

void UVarrumAttributeSet::PostGameplayEffectExecute(const FGameplayEffectModCallbackData& Data)
{
	Super::PostGameplayEffectExecute(Data);

	AVarrumCharacterBase* OwnerCharacter = Cast<AVarrumCharacterBase>(GetOwningActor());
	UAbilitySystemComponent* ASC = GetOwningAbilitySystemComponent();
	const bool bDead = ASC && ASC->HasMatchingGameplayTag(VarrumTags::State_Dead);

	// PoiseDamage is listed before Damage in UVarrumGE_Damage, so it executes first.
	if (Data.EvaluatedData.Attribute == GetPoiseDamageAttribute())
	{
		const float Incoming = GetPoiseDamage();
		SetPoiseDamage(0.f);
		if (!bDead && Incoming > 0.f)
		{
			const float NewPoise = GetPoise() - Incoming;
			if (NewPoise <= 0.f)
			{
				SetPoise(GetMaxPoise());
				if (OwnerCharacter)
				{
					OwnerCharacter->NotifyPoiseBroken();
				}
			}
			else
			{
				SetPoise(NewPoise);
			}
			if (OwnerCharacter)
			{
				OwnerCharacter->NotifyPoiseDamaged();
			}
		}
		return;
	}

	if (Data.EvaluatedData.Attribute == GetDamageAttribute())
	{
		float Incoming = GetDamage();
		SetDamage(0.f);
		if (bDead || Incoming <= 0.f)
		{
			return;
		}

		// Stoneskin absorb.
		if (GetAbsorbShield() > 0.f && ASC && ASC->HasMatchingGameplayTag(VarrumTags::State_Stoneskin))
		{
			const float Absorbed = FMath::Min(GetAbsorbShield(), Incoming);
			SetAbsorbShield(GetAbsorbShield() - Absorbed);
			Incoming -= Absorbed;
		}

		if (Incoming > 0.f)
		{
			SetHealth(FMath::Clamp(GetHealth() - Incoming, 0.f, GetMaxHealth()));
		}

		if (OwnerCharacter)
		{
			FGameplayTagContainer AssetTags;
			Data.EffectSpec.GetAllAssetTags(AssetTags);
			const FGameplayEffectContextHandle& Context = Data.EffectSpec.GetEffectContext();
			OwnerCharacter->HandleDamageTaken(Incoming, Context.GetOriginalInstigator(), AssetTags);
		}
	}
}
