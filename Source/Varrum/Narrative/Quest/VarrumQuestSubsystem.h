// Varrum: The Iron Saint - quest graph runtime. Tracks active quests/steps and advances them when story flags are set.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VarrumQuestSubsystem.generated.h"

class UVarrumQuestDataAsset;
struct FVarrumQuestStep;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnVarrumQuestEvent, FName, QuestId);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnVarrumQuestStepEvent, FName, QuestId, FName, StepId);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnVarrumQuestStateRestored);

/** Saved state of one quest. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumQuestSaveState
{
	GENERATED_BODY()

	UPROPERTY(SaveGame, BlueprintReadOnly, Category = "Quest")
	FName QuestId;

	UPROPERTY(SaveGame, BlueprintReadOnly, Category = "Quest")
	TArray<FName> ActiveSteps;

	UPROPERTY(SaveGame, BlueprintReadOnly, Category = "Quest")
	TArray<FName> CompletedSteps;

	UPROPERTY(SaveGame, BlueprintReadOnly, Category = "Quest")
	bool bCompleted = false;
};

/** Saved state of the whole quest graph. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumQuestSnapshot
{
	GENERATED_BODY()

	UPROPERTY(SaveGame, BlueprintReadOnly, Category = "Quest")
	TArray<FVarrumQuestSaveState> Quests;

	UPROPERTY(SaveGame, BlueprintReadOnly, Category = "Quest")
	FName TrackedQuest;
};

UCLASS()
class VARRUM_API UVarrumQuestSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVarrumQuestSubsystem* Get(const UObject* WorldContextObject);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Adds a quest to the graph (quests in project settings are registered automatically). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Quest")
	void RegisterQuest(UVarrumQuestDataAsset* Quest);

	UFUNCTION(BlueprintCallable, Category = "Varrum|Quest")
	bool StartQuest(FName QuestId);

	/** Forces a step to complete (debug, scripted skips). Normally steps complete by their flag. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Quest")
	void ForceCompleteStep(FName QuestId, FName StepId);

	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	bool IsQuestActive(FName QuestId) const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	bool IsQuestCompleted(FName QuestId) const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	bool IsStepActive(FName QuestId, FName StepId) const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	TArray<FName> GetActiveSteps(FName QuestId) const;

	/** The quest shown on the HUD / reported by the feedback key: the most recently started quest still running. */
	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	FName GetTrackedQuest() const { return TrackedQuest; }

	/** Tracked quest and its first active step. Returns false when no quest is running. */
	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	bool GetActiveQuestStep(FName& OutQuestId, FName& OutStepId) const;

	/** Journal line of a step, from the quest's string table. */
	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	FText GetStepJournalText(FName QuestId, FName StepId) const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	FText GetQuestTitle(FName QuestId) const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	UVarrumQuestDataAsset* FindQuest(FName QuestId) const;

	// ---- Persistence ----

	UFUNCTION(BlueprintPure, Category = "Varrum|Quest")
	FVarrumQuestSnapshot MakeSnapshot() const;

	/** Restores state without re-running step side effects (no FlagsOnEnter, dialogue or checkpoint). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Quest")
	void RestoreSnapshot(const FVarrumQuestSnapshot& Snapshot);

	UFUNCTION(BlueprintCallable, Category = "Varrum|Quest")
	void ResetAll();

	FString DescribeState() const;

	// ---- Events ----

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Quest")
	FOnVarrumQuestEvent OnQuestStarted;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Quest")
	FOnVarrumQuestEvent OnQuestCompleted;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Quest")
	FOnVarrumQuestStepEvent OnStepStarted;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Quest")
	FOnVarrumQuestStepEvent OnStepCompleted;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Quest")
	FOnVarrumQuestStateRestored OnQuestStateRestored;

private:
	void HandleFlagChanged(FName Flag, bool bIsSet);

	/** Runs auto-starts and flag completions until nothing changes. Re-entrant safe. */
	void ProcessGraph();
	void StartQuestInternal(UVarrumQuestDataAsset* Quest);
	void EnterStep(UVarrumQuestDataAsset* Quest, const FVarrumQuestStep& Step);
	void CompleteStep(UVarrumQuestDataAsset* Quest, FName StepId);
	void CompleteQuest(UVarrumQuestDataAsset* Quest);
	void RunDeferredActions();
	void RetrackQuest();

	FVarrumQuestSaveState* FindState(FName QuestId);
	const FVarrumQuestSaveState* FindState(FName QuestId) const;

	UPROPERTY()
	TMap<FName, TObjectPtr<UVarrumQuestDataAsset>> QuestsById;

	/** Runtime state for every quest that has started. */
	TMap<FName, FVarrumQuestSaveState> States;

	/** Start order, used to pick the tracked quest. */
	TArray<FName> StartOrder;

	FName TrackedQuest;

	bool bProcessing = false;
	bool bNeedsAnotherPass = false;

	/** Side effects collected while processing, run once the graph is stable. */
	FName PendingCheckpointId;
	TArray<FName> PendingDialogueLines;

	FDelegateHandle FlagHandle;
};
