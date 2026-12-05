// Varrum: The Iron Saint - shared combat resolution (hit, block, dodge-through, damage, elements).
#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "GameplayTagContainer.h"
#include "AttributeSet.h"
#include "Templates/SubclassOf.h"
#include "Combat/VarrumCombatTypes.h"
#include "VarrumCombatStatics.generated.h"

class AVarrumCharacterBase;
class UGameplayEffect;
class UAbilitySystemComponent;

UCLASS()
class VARRUM_API UVarrumCombatStatics : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Resolves one weapon contact. Order: dead -> i-frames (dodge-through, +Favor event)
	 * -> held block in the frontal cone (stamina drain, CounterReady, or guard break) -> damage.
	 * Also handles Ember Edge burning, Focus regain on hit, and attacker/victim events.
	 */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Combat")
	static EVarrumHitResult ResolveMeleeHit(AActor* Attacker, AActor* Target, const FHitResult& Hit, const FVarrumAttackParams& Params);

	/** Applies the data asset's damage effect with difficulty multipliers. Returns the damage sent. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Combat")
	static float ApplyDamage(AActor* Instigator, AActor* Target, float Damage, float PoiseDamage, FGameplayTagContainer DamageTags);

	/** Applies an element to a target: Fire -> Burning, Water -> Soaked, or fires a combo if one matches. Returns true if a combo fired. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Combat")
	static bool ApplyElement(AActor* Instigator, AActor* Target, FGameplayTag Element, float StatusDuration, float DamagePerTick);

	/** Applies a timed-tag effect (Data.Duration) with optional Data.Damage (periodic). Replaces an existing instance. */
	static void ApplyTimedEffect(AActor* Instigator, AActor* Target, TSubclassOf<UGameplayEffect> EffectClass, float Duration, float DamagePerTick, const FGameplayTag& GrantedTag);

	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	static bool IsInFrontalCone(const AActor* Defender, const FVector& AttackOrigin, float HalfAngleDegrees);

	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	static bool IsHostile(const AActor* A, const AActor* B);

	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	static bool IsAlive(const AActor* Actor);

	/** Living hostile characters within Range and HalfAngle of Source's facing, nearest first. */
	static void FindHostilesInCone(const AActor* Source, float Range, float HalfAngleDegrees, TArray<AActor*>& OutTargets);

	static void SendEvent(AActor* Recipient, const FGameplayTag& EventTag, AActor* Instigator, AActor* Target, float Magnitude = 0.f,
		const FGameplayTagContainer& InstigatorTags = FGameplayTagContainer());

	/** Adds Delta to an attribute's base value (clamped by the attribute set). */
	static void AddToAttribute(AActor* Actor, const FGameplayAttribute& Attribute, float Delta);
	static float GetAttribute(const AActor* Actor, const FGameplayAttribute& Attribute);

private:
	static void TriggerSteamBurst(AActor* Instigator, AActor* Target);
};
