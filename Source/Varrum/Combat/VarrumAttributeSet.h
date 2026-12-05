// Varrum: The Iron Saint - core attributes for every combatant.
#pragma once

#include "CoreMinimal.h"
#include "AttributeSet.h"
#include "AbilitySystemComponent.h"
#include "VarrumAttributeSet.generated.h"

#define VARRUM_ATTRIBUTE_ACCESSORS(ClassName, PropertyName) \
	GAMEPLAYATTRIBUTE_PROPERTY_GETTER(ClassName, PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_GETTER(PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_SETTER(PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_INITTER(PropertyName)

/**
 * Single-player game: attributes are not replicated.
 * Damage and PoiseDamage are meta attributes: written by UVarrumGE_Damage, converted into
 * Health / Poise loss in PostGameplayEffectExecute, then reset to 0.
 */
UCLASS()
class VARRUM_API UVarrumAttributeSet : public UAttributeSet
{
	GENERATED_BODY()

public:
	UVarrumAttributeSet();

	virtual void PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue) override;
	virtual void PreAttributeBaseChange(const FGameplayAttribute& Attribute, float& NewValue) const override;
	virtual void PostGameplayEffectExecute(const FGameplayEffectModCallbackData& Data) override;

	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData Health;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, Health)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData MaxHealth;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, MaxHealth)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData Stamina;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, Stamina)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData MaxStamina;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, MaxStamina)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData Focus;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, Focus)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData MaxFocus;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, MaxFocus)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData Poise;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, Poise)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData MaxPoise;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, MaxPoise)

	/** Stoneskin absorb pool; consumed before Health while State.Stoneskin is active. */
	UPROPERTY(BlueprintReadOnly, Category = "Attributes") FGameplayAttributeData AbsorbShield;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, AbsorbShield)

	/** Meta attribute: incoming damage. */
	UPROPERTY(BlueprintReadOnly, Category = "Meta") FGameplayAttributeData Damage;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, Damage)

	/** Meta attribute: incoming poise damage. */
	UPROPERTY(BlueprintReadOnly, Category = "Meta") FGameplayAttributeData PoiseDamage;
	VARRUM_ATTRIBUTE_ACCESSORS(UVarrumAttributeSet, PoiseDamage)

private:
	void ClampToMax(const FGameplayAttribute& Attribute, float& NewValue) const;
};
