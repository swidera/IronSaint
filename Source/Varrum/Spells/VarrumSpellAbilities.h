// Varrum: The Iron Saint - tier-1 spells (W3). Ability level = spell tier (1-3); tunables in DT_Spells.
#pragma once

#include "CoreMinimal.h"
#include "Combat/Abilities/VarrumGameplayAbility.h"
#include "Spells/VarrumSpellTypes.h"
#include "VarrumSpellAbilities.generated.h"

/**
 * Base spell: reads DT_Spells row <SpellId>_T<level>, costs Focus, has a data cooldown,
 * plays an optional cast montage and lands its effect after CastTime.
 * Spells work with every weapon family (they never read weapon data, except Ember Edge's imbue).
 */
UCLASS(Abstract)
class VARRUM_API UVarrumGA_SpellBase : public UVarrumGameplayAbility
{
	GENERATED_BODY()

public:
	UVarrumGA_SpellBase();

	/** DT_Spells row prefix, e.g. "Stoneskin". */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Spell")
	FName SpellId;

	UFUNCTION(BlueprintPure, Category = "Varrum|Spell")
	float GetCooldownRemaining() const;

	const FVarrumSpellRow* GetSpellRow() const;

protected:
	virtual bool CheckCost(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		FGameplayTagContainer* OptionalRelevantTags = nullptr) const override;
	virtual void ApplyCost(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo) const override;
	virtual bool CheckCooldown(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		FGameplayTagContainer* OptionalRelevantTags = nullptr) const override;
	virtual void ApplyCooldown(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo) const override;

	virtual void ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData) override;
	virtual void EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
		const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled) override;

	/** Applies the spell. Return true to end the ability now, false if the spell ends itself (dash). */
	virtual bool ExecuteSpell(const FVarrumSpellRow& Row) { return true; }

	/** Spell's identity tag (Ability.Spell.*), used as the Favor combo token. */
	FGameplayTag SpellTag;

private:
	void LandSpell();

	FVarrumSpellRow ActiveRow;
	bool bLanded = false;
	mutable double CooldownEndTime = 0.0;
};

/** Earth / Ward: absorbs damage for Duration seconds (absorb pool = Magnitude). */
UCLASS()
class VARRUM_API UVarrumGA_Stoneskin : public UVarrumGA_SpellBase
{
	GENERATED_BODY()
public:
	UVarrumGA_Stoneskin();
protected:
	virtual bool ExecuteSpell(const FVarrumSpellRow& Row) override;
};

/** Water / Lash: hits up to MaxTargets, pulls them in and soaks them (or fires steam on burning targets). */
UCLASS()
class VARRUM_API UVarrumGA_TidalLash : public UVarrumGA_SpellBase
{
	GENERATED_BODY()
public:
	UVarrumGA_TidalLash();
protected:
	virtual bool ExecuteSpell(const FVarrumSpellRow& Row) override;
};

/** Wind / Step: air dash with i-frames through attacks and across gaps. */
UCLASS()
class VARRUM_API UVarrumGA_GaleStep : public UVarrumGA_SpellBase
{
	GENERATED_BODY()
public:
	UVarrumGA_GaleStep();
protected:
	virtual bool ExecuteSpell(const FVarrumSpellRow& Row) override;
	virtual void OnDashFinished() override;
};

/** Fire / Edge: sets the weapon burning for Duration; hits apply Burning (or steam on soaked targets). */
UCLASS()
class VARRUM_API UVarrumGA_EmberEdge : public UVarrumGA_SpellBase
{
	GENERATED_BODY()
public:
	UVarrumGA_EmberEdge();
protected:
	virtual bool ExecuteSpell(const FVarrumSpellRow& Row) override;
};
