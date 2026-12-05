// Varrum: The Iron Saint - one quest on the quest graph (data asset DA_Quest_<id>).
// Minimal for Cycle 0 (P1, M1) and shaped to grow into the full game's single quest graph:
// steps link by ID, quests link to quests by flags, every step has a journal line and a completion flag.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "VarrumQuestDataAsset.generated.h"

/** One step (node) of a quest. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumQuestStep
{
	GENERATED_BODY()

	/** Unique inside the quest, e.g. P1_010_ReachArena. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FName StepId;

	/** Key of the journal line in the quest's string table. Every step has one. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FString JournalKey;

	/** The step completes when this flag is set (by dialogue SetFlag, a trigger, a fight, ...). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FName CompletionFlag;

	/**
	 * Steps that become active when this one completes. A next step whose EntryRequirement fails is not entered,
	 * which is how choices branch. Empty, or nothing enterable, ends the quest when no other step is active.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	TArray<FName> NextSteps;

	/** Optional flag expression ('|' = all, '!' = not) that must hold to enter this step. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FString EntryRequirement;

	/** Optional flag(s) set when the step becomes active ('|'-separated). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FString FlagsOnEnter;

	/** Autosave a checkpoint when this step becomes active (checkpoints are the only saves). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	bool bCheckpointOnEnter = false;

	/** Optional dialogue line to start when the step becomes active (e.g. P1_S03_010). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FName StartDialogueLine;
};

/** A quest: an ID, a start rule, and a small graph of steps. */
UCLASS(BlueprintType)
class VARRUM_API UVarrumQuestDataAsset : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	/** Content ID from the plan: P1, M1-M37, S1-S28, A0-A13. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FName QuestId;

	/** Key of the quest title in the string table. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FString TitleKey;

	/** String table with TitleKey and every step's JournalKey (e.g. ST_Quests). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest", meta = (AllowedClasses = "/Script/Engine.StringTable"))
	FSoftObjectPath JournalStringTable;

	/** The quest starts by itself when this flag expression becomes true (e.g. Q_P1_Complete for M1). Empty = start manually. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	FString AutoStartRequirement;

	/** Steps active when the quest starts. Empty = the first step in Steps. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest")
	TArray<FName> StartSteps;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Quest", meta = (TitleProperty = "StepId"))
	TArray<FVarrumQuestStep> Steps;

	/** Flag set when the quest starts. Default Q_<QuestId>_Started. */
	FName GetStartedFlag() const;
	/** Flag set when the quest completes. Default Q_<QuestId>_Complete. */
	FName GetCompleteFlag() const;

	const FVarrumQuestStep* FindStep(FName StepId) const;
	TArray<FName> GetStartStepIds() const;

	virtual FPrimaryAssetId GetPrimaryAssetId() const override;

#if WITH_EDITOR
	virtual EDataValidationResult IsDataValid(class FDataValidationContext& Context) const override;
#endif
};
