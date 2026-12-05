// Varrum: The Iron Saint - named story flags and counters.
// Naming (AgentBuildGuide): Q_<id>_<state> for quest state (Q_P1_Complete), CHOICE_<province>_<option> for choices.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VarrumStoryFlagsSubsystem.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnVarrumFlagChanged, FName, Flag, bool, bIsSet);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FOnVarrumCounterChanged, FName, Counter, int32, OldValue, int32, NewValue);
DECLARE_MULTICAST_DELEGATE_TwoParams(FOnVarrumFlagChangedNative, FName /*Flag*/, bool /*bIsSet*/);

/** Serializable copy of every flag and counter. Stored in the checkpoint save. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumStoryFlagsSnapshot
{
	GENERATED_BODY()

	UPROPERTY(SaveGame, BlueprintReadOnly, Category = "Story")
	TArray<FName> Flags;

	UPROPERTY(SaveGame, BlueprintReadOnly, Category = "Story")
	TMap<FName, int32> Counters;
};

/**
 * Game-instance-wide story state: named boolean flags plus named int counters.
 * Everything reads and writes flags here; nothing else stores story state.
 */
UCLASS()
class VARRUM_API UVarrumStoryFlagsSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	/** Convenience accessor from any world context. */
	static UVarrumStoryFlagsSubsystem* Get(const UObject* WorldContextObject);

	// ---- Flags ----

	UFUNCTION(BlueprintCallable, Category = "Varrum|Story")
	void SetFlag(FName Flag);

	UFUNCTION(BlueprintCallable, Category = "Varrum|Story")
	void ClearFlag(FName Flag);

	UFUNCTION(BlueprintCallable, Category = "Varrum|Story")
	void SetFlagValue(FName Flag, bool bValue);

	UFUNCTION(BlueprintPure, Category = "Varrum|Story")
	bool HasFlag(FName Flag) const;

	/**
	 * Evaluates a flag expression used by data: '|'-separated terms, all must hold; a term "!FLAG" requires FLAG to be unset.
	 * Empty expression = true.
	 */
	UFUNCTION(BlueprintPure, Category = "Varrum|Story")
	bool EvaluateRequirement(const FString& Expression) const;

	/** Sets every '|'-separated flag in the expression. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Story")
	void SetFlagsFromString(const FString& Expression);

	UFUNCTION(BlueprintPure, Category = "Varrum|Story")
	TArray<FName> GetAllFlags() const;

	// ---- Counters ----

	UFUNCTION(BlueprintPure, Category = "Varrum|Story")
	int32 GetCounter(FName Counter) const;

	UFUNCTION(BlueprintCallable, Category = "Varrum|Story")
	void SetCounter(FName Counter, int32 Value);

	/** Adds Delta and returns the new value. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Story")
	int32 AddToCounter(FName Counter, int32 Delta = 1);

	UFUNCTION(BlueprintPure, Category = "Varrum|Story")
	TMap<FName, int32> GetAllCounters() const { return Counters; }

	// ---- Persistence ----

	UFUNCTION(BlueprintPure, Category = "Varrum|Story")
	FVarrumStoryFlagsSnapshot MakeSnapshot() const;

	/** Replaces all state. Broadcasts a change for every flag that differs. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Story")
	void RestoreSnapshot(const FVarrumStoryFlagsSnapshot& Snapshot);

	UFUNCTION(BlueprintCallable, Category = "Varrum|Story")
	void ClearAll();

	/** Multi-line dump for logs and feedback reports. */
	FString DescribeState() const;

	// ---- Events ----

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Story")
	FOnVarrumFlagChanged OnFlagChanged;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Story")
	FOnVarrumCounterChanged OnCounterChanged;

	/** Native version of OnFlagChanged (fires first). */
	FOnVarrumFlagChangedNative OnFlagChangedNative;

private:
	void BroadcastFlag(FName Flag, bool bIsSet);

	UPROPERTY()
	TSet<FName> Flags;

	UPROPERTY()
	TMap<FName, int32> Counters;
};
