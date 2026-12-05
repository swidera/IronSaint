// Varrum: The Iron Saint - ability system component with input-tag routing.
#pragma once

#include "CoreMinimal.h"
#include "AbilitySystemComponent.h"
#include "VarrumAbilitySystemComponent.generated.h"

/**
 * Abilities are granted with an InputTag.* in their dynamic spec source tags.
 * Pressing an input activates matching abilities, or forwards the press to an active one
 * (combo chaining); releasing forwards the release (held block).
 */
UCLASS(ClassGroup = (Varrum), meta = (BlueprintSpawnableComponent))
class VARRUM_API UVarrumAbilitySystemComponent : public UAbilitySystemComponent
{
	GENERATED_BODY()

public:
	UVarrumAbilitySystemComponent();

	void AbilityInputTagPressed(const FGameplayTag& InputTag);
	void AbilityInputTagReleased(const FGameplayTag& InputTag);

	/** Grants an ability bound to an input tag. Level = spell tier for spells. */
	FGameplayAbilitySpecHandle GrantAbilityWithInput(TSubclassOf<UGameplayAbility> AbilityClass, int32 Level, const FGameplayTag& InputTag);

	/** Sends a gameplay event to this component's avatar. */
	void SendEventToSelf(const FGameplayTag& EventTag, const FGameplayEventData& Payload);
};
