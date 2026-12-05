// Varrum: The Iron Saint - limits how many enemies commit attacks on one target at once.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VarrumAttackTokenSubsystem.generated.h"

/**
 * AI (W2) calls RequestAttackToken before committing an attack and ReleaseAttackToken when the
 * attack ends (or is interrupted). The cap comes from DT_Difficulty.MaxAttackTokens (2 on Normal).
 * Tokens auto-expire after DT_CombatTuning.AttackTokenTimeout and are freed on death.
 */
UCLASS()
class VARRUM_API UVarrumAttackTokenSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	static UVarrumAttackTokenSubsystem* Get(const UObject* WorldContextObject);

	/** True if Attacker holds (or now receives) a token against Target. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|AI")
	bool RequestAttackToken(AActor* Attacker, AActor* Target);

	/** Releases every token Attacker holds. Safe to call when it holds none. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|AI")
	void ReleaseAttackToken(AActor* Attacker);

	UFUNCTION(BlueprintPure, Category = "Varrum|AI")
	bool HasAttackToken(const AActor* Attacker, const AActor* Target) const;

	UFUNCTION(BlueprintPure, Category = "Varrum|AI")
	int32 GetMaxTokens() const;

	UFUNCTION(BlueprintPure, Category = "Varrum|AI")
	int32 GetActiveTokenCount(const AActor* Target) const;

private:
	struct FTokenHolder
	{
		TWeakObjectPtr<AActor> Attacker;
		double GrantedTime = 0.0;
	};

	void Prune(TArray<FTokenHolder>& Holders) const;

	TMap<TWeakObjectPtr<AActor>, TArray<FTokenHolder>> TokensByTarget;
};
