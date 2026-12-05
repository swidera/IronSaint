#include "Combat/VarrumAbilitySystemComponent.h"
#include "Abilities/GameplayAbility.h"

UVarrumAbilitySystemComponent::UVarrumAbilitySystemComponent()
{
	SetIsReplicatedByDefault(false); // single-player
}

void UVarrumAbilitySystemComponent::AbilityInputTagPressed(const FGameplayTag& InputTag)
{
	if (!InputTag.IsValid())
	{
		return;
	}

	TArray<FGameplayAbilitySpecHandle> ToActivate;
	for (FGameplayAbilitySpec& Spec : ActivatableAbilities.Items)
	{
		if (!Spec.Ability || !Spec.GetDynamicSpecSourceTags().HasTagExact(InputTag))
		{
			continue;
		}
		Spec.InputPressed = true;
		if (Spec.IsActive())
		{
			// Forwards to UGameplayAbility::InputPressed on the instance (combo chaining).
			AbilitySpecInputPressed(Spec);
		}
		else
		{
			ToActivate.Add(Spec.Handle);
		}
	}

	for (const FGameplayAbilitySpecHandle& Handle : ToActivate)
	{
		TryActivateAbility(Handle);
	}
}

void UVarrumAbilitySystemComponent::AbilityInputTagReleased(const FGameplayTag& InputTag)
{
	if (!InputTag.IsValid())
	{
		return;
	}

	for (FGameplayAbilitySpec& Spec : ActivatableAbilities.Items)
	{
		if (!Spec.Ability || !Spec.GetDynamicSpecSourceTags().HasTagExact(InputTag))
		{
			continue;
		}
		Spec.InputPressed = false;
		if (Spec.IsActive())
		{
			// Forwards to UGameplayAbility::InputReleased on the instance (held block ends).
			AbilitySpecInputReleased(Spec);
		}
	}
}

FGameplayAbilitySpecHandle UVarrumAbilitySystemComponent::GrantAbilityWithInput(TSubclassOf<UGameplayAbility> AbilityClass, int32 Level, const FGameplayTag& InputTag)
{
	if (!AbilityClass)
	{
		return FGameplayAbilitySpecHandle();
	}
	FGameplayAbilitySpec Spec(AbilityClass, FMath::Max(1, Level), INDEX_NONE, GetOwner());
	if (InputTag.IsValid())
	{
		Spec.GetDynamicSpecSourceTags().AddTag(InputTag);
	}
	return GiveAbility(Spec);
}

void UVarrumAbilitySystemComponent::SendEventToSelf(const FGameplayTag& EventTag, const FGameplayEventData& Payload)
{
	FGameplayEventData Copy = Payload;
	Copy.EventTag = EventTag;
	HandleGameplayEvent(EventTag, &Copy);
}
