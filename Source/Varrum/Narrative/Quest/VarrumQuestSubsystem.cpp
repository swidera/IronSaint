// Varrum: The Iron Saint - quest graph runtime.
#include "Narrative/Quest/VarrumQuestSubsystem.h"
#include "Narrative/Quest/VarrumQuestDataAsset.h"
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Core/VarrumCheckpointSubsystem.h"
#include "Core/VarrumGameSettings.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "Engine/GameInstance.h"
#include "Kismet/GameplayStatics.h"
#include "Varrum.h"

UVarrumQuestSubsystem* UVarrumQuestSubsystem::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UVarrumQuestSubsystem>() : nullptr;
}

void UVarrumQuestSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);

	UVarrumStoryFlagsSubsystem* Flags = Collection.InitializeDependency<UVarrumStoryFlagsSubsystem>();
	if (Flags)
	{
		FlagHandle = Flags->OnFlagChangedNative.AddUObject(this, &UVarrumQuestSubsystem::HandleFlagChanged);
	}

	const UVarrumGameSettings* Settings = UVarrumGameSettings::Get();
	for (const TSoftObjectPtr<UVarrumQuestDataAsset>& QuestRef : Settings->QuestAssets)
	{
		if (UVarrumQuestDataAsset* Quest = QuestRef.LoadSynchronous())
		{
			RegisterQuest(Quest);
		}
		else if (!QuestRef.IsNull())
		{
			UE_LOG(LogVarrum, Warning, TEXT("Quest asset not found: %s"), *QuestRef.ToString());
		}
	}

	if (Settings->bAutoDiscoverQuests && !Settings->QuestFolder.Path.IsEmpty())
	{
		IAssetRegistry& AssetRegistry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
#if WITH_EDITOR
		if (AssetRegistry.IsLoadingAssets())
		{
			AssetRegistry.ScanPathsSynchronous({ Settings->QuestFolder.Path }, /*bForceRescan=*/false);
		}
#endif
		FARFilter Filter;
		Filter.PackagePaths.Add(FName(*Settings->QuestFolder.Path));
		Filter.bRecursivePaths = true;
		Filter.ClassPaths.Add(UVarrumQuestDataAsset::StaticClass()->GetClassPathName());
		Filter.bRecursiveClasses = true;
		TArray<FAssetData> Assets;
		AssetRegistry.GetAssets(Filter, Assets);
		for (const FAssetData& Asset : Assets)
		{
			if (UVarrumQuestDataAsset* Quest = Cast<UVarrumQuestDataAsset>(Asset.GetAsset()))
			{
				if (!QuestsById.Contains(Quest->QuestId))
				{
					RegisterQuest(Quest);
				}
			}
		}
	}
	UE_LOG(LogVarrum, Log, TEXT("Quest graph: %d quests registered"), QuestsById.Num());
}

void UVarrumQuestSubsystem::Deinitialize()
{
	if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Flags->OnFlagChangedNative.Remove(FlagHandle);
	}
	Super::Deinitialize();
}

void UVarrumQuestSubsystem::RegisterQuest(UVarrumQuestDataAsset* Quest)
{
	if (!Quest || Quest->QuestId.IsNone())
	{
		return;
	}
	QuestsById.Add(Quest->QuestId, Quest);
	ProcessGraph(); // it may auto-start right away
}

bool UVarrumQuestSubsystem::StartQuest(FName QuestId)
{
	UVarrumQuestDataAsset* Quest = FindQuest(QuestId);
	if (!Quest)
	{
		UE_LOG(LogVarrum, Warning, TEXT("StartQuest: unknown quest %s"), *QuestId.ToString());
		return false;
	}
	if (States.Contains(QuestId))
	{
		return false; // already started or done
	}
	const bool bWasProcessing = bProcessing;
	bProcessing = true;
	StartQuestInternal(Quest);
	bProcessing = bWasProcessing;
	ProcessGraph();
	return true;
}

void UVarrumQuestSubsystem::ForceCompleteStep(FName QuestId, FName StepId)
{
	UVarrumQuestDataAsset* Quest = FindQuest(QuestId);
	if (!Quest || !IsStepActive(QuestId, StepId))
	{
		return;
	}
	const FVarrumQuestStep* Step = Quest->FindStep(StepId);
	if (Step && !Step->CompletionFlag.IsNone())
	{
		// Setting the flag keeps flags and quest state consistent; the flag handler completes the step.
		if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
		{
			Flags->SetFlag(Step->CompletionFlag);
			return;
		}
	}
	const bool bWasProcessing = bProcessing;
	bProcessing = true;
	CompleteStep(Quest, StepId);
	bProcessing = bWasProcessing;
	ProcessGraph();
}

bool UVarrumQuestSubsystem::IsQuestActive(FName QuestId) const
{
	const FVarrumQuestSaveState* State = FindState(QuestId);
	return State && !State->bCompleted;
}

bool UVarrumQuestSubsystem::IsQuestCompleted(FName QuestId) const
{
	const FVarrumQuestSaveState* State = FindState(QuestId);
	return State && State->bCompleted;
}

bool UVarrumQuestSubsystem::IsStepActive(FName QuestId, FName StepId) const
{
	const FVarrumQuestSaveState* State = FindState(QuestId);
	return State && State->ActiveSteps.Contains(StepId);
}

TArray<FName> UVarrumQuestSubsystem::GetActiveSteps(FName QuestId) const
{
	const FVarrumQuestSaveState* State = FindState(QuestId);
	return State ? State->ActiveSteps : TArray<FName>();
}

bool UVarrumQuestSubsystem::GetActiveQuestStep(FName& OutQuestId, FName& OutStepId) const
{
	OutQuestId = NAME_None;
	OutStepId = NAME_None;
	const FVarrumQuestSaveState* State = FindState(TrackedQuest);
	if (!State || State->bCompleted)
	{
		return false;
	}
	OutQuestId = TrackedQuest;
	if (State->ActiveSteps.Num() > 0)
	{
		OutStepId = State->ActiveSteps[0];
	}
	return true;
}

FText UVarrumQuestSubsystem::GetStepJournalText(FName QuestId, FName StepId) const
{
	const UVarrumQuestDataAsset* Quest = FindQuest(QuestId);
	const FVarrumQuestStep* Step = Quest ? Quest->FindStep(StepId) : nullptr;
	if (!Step || Step->JournalKey.IsEmpty() || Quest->JournalStringTable.IsNull())
	{
		return FText::GetEmpty();
	}
	return FText::FromStringTable(FName(*Quest->JournalStringTable.ToString()), Step->JournalKey);
}

FText UVarrumQuestSubsystem::GetQuestTitle(FName QuestId) const
{
	const UVarrumQuestDataAsset* Quest = FindQuest(QuestId);
	if (!Quest || Quest->TitleKey.IsEmpty() || Quest->JournalStringTable.IsNull())
	{
		return FText::GetEmpty();
	}
	return FText::FromStringTable(FName(*Quest->JournalStringTable.ToString()), Quest->TitleKey);
}

UVarrumQuestDataAsset* UVarrumQuestSubsystem::FindQuest(FName QuestId) const
{
	const TObjectPtr<UVarrumQuestDataAsset>* Found = QuestsById.Find(QuestId);
	return Found ? Found->Get() : nullptr;
}

FVarrumQuestSnapshot UVarrumQuestSubsystem::MakeSnapshot() const
{
	FVarrumQuestSnapshot Snapshot;
	for (const FName& QuestId : StartOrder)
	{
		if (const FVarrumQuestSaveState* State = FindState(QuestId))
		{
			Snapshot.Quests.Add(*State);
		}
	}
	Snapshot.TrackedQuest = TrackedQuest;
	return Snapshot;
}

void UVarrumQuestSubsystem::RestoreSnapshot(const FVarrumQuestSnapshot& Snapshot)
{
	States.Reset();
	StartOrder.Reset();
	PendingCheckpointId = NAME_None;
	PendingDialogueLines.Reset();
	for (const FVarrumQuestSaveState& State : Snapshot.Quests)
	{
		if (State.QuestId.IsNone())
		{
			continue;
		}
		if (!QuestsById.Contains(State.QuestId))
		{
			UE_LOG(LogVarrum, Warning, TEXT("Restored state for unregistered quest %s (kept)"), *State.QuestId.ToString());
		}
		States.Add(State.QuestId, State);
		StartOrder.Add(State.QuestId);
	}
	TrackedQuest = Snapshot.TrackedQuest;
	if (!IsQuestActive(TrackedQuest))
	{
		RetrackQuest();
	}
	OnQuestStateRestored.Broadcast();
}

void UVarrumQuestSubsystem::ResetAll()
{
	RestoreSnapshot(FVarrumQuestSnapshot());
}

FString UVarrumQuestSubsystem::DescribeState() const
{
	FString Out = FString::Printf(TEXT("Tracked quest: %s"), *TrackedQuest.ToString());
	for (const FName& QuestId : StartOrder)
	{
		if (const FVarrumQuestSaveState* State = FindState(QuestId))
		{
			TArray<FString> Active;
			for (const FName& S : State->ActiveSteps) { Active.Add(S.ToString()); }
			Out += FString::Printf(TEXT("\n  %s %s active=[%s] done=%d"), *QuestId.ToString(),
				State->bCompleted ? TEXT("COMPLETE") : TEXT("running"), *FString::Join(Active, TEXT(",")), State->CompletedSteps.Num());
		}
	}
	return Out;
}

void UVarrumQuestSubsystem::HandleFlagChanged(FName Flag, bool bIsSet)
{
	if (bIsSet)
	{
		ProcessGraph();
	}
}

void UVarrumQuestSubsystem::ProcessGraph()
{
	if (bProcessing)
	{
		bNeedsAnotherPass = true;
		return;
	}

	const UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>();
	if (!Flags)
	{
		return;
	}

	bProcessing = true;
	int32 Guard = 0;
	do
	{
		bNeedsAnotherPass = false;

		// Auto-starts.
		for (const TPair<FName, TObjectPtr<UVarrumQuestDataAsset>>& Pair : QuestsById)
		{
			UVarrumQuestDataAsset* Quest = Pair.Value;
			if (Quest && !States.Contains(Pair.Key) && !Quest->AutoStartRequirement.IsEmpty()
				&& Flags->EvaluateRequirement(Quest->AutoStartRequirement))
			{
				StartQuestInternal(Quest);
				bNeedsAnotherPass = true;
			}
		}

		// Completions by flag. Copy the keys: completing may change the map's contents.
		TArray<FName> QuestIds;
		States.GetKeys(QuestIds);
		for (const FName& QuestId : QuestIds)
		{
			UVarrumQuestDataAsset* Quest = FindQuest(QuestId);
			const FVarrumQuestSaveState* State = FindState(QuestId);
			if (!Quest || !State || State->bCompleted)
			{
				continue;
			}
			const TArray<FName> ActiveCopy = State->ActiveSteps;
			for (const FName& StepId : ActiveCopy)
			{
				const FVarrumQuestStep* Step = Quest->FindStep(StepId);
				if (Step && !Step->CompletionFlag.IsNone() && Flags->HasFlag(Step->CompletionFlag))
				{
					CompleteStep(Quest, StepId);
					bNeedsAnotherPass = true;
				}
			}
		}
	}
	while (bNeedsAnotherPass && ++Guard < 256);

	if (Guard >= 256)
	{
		UE_LOG(LogVarrum, Error, TEXT("Quest graph did not settle after 256 passes; check for flag loops."));
	}
	bProcessing = false;

	RunDeferredActions();
}

void UVarrumQuestSubsystem::StartQuestInternal(UVarrumQuestDataAsset* Quest)
{
	FVarrumQuestSaveState& State = States.Add(Quest->QuestId);
	State.QuestId = Quest->QuestId;
	StartOrder.AddUnique(Quest->QuestId);
	TrackedQuest = Quest->QuestId;

	UE_LOG(LogVarrum, Log, TEXT("Quest started: %s"), *Quest->QuestId.ToString());

	if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Flags->SetFlag(Quest->GetStartedFlag());
	}
	OnQuestStarted.Broadcast(Quest->QuestId);

	for (const FName& StepId : Quest->GetStartStepIds())
	{
		if (const FVarrumQuestStep* Step = Quest->FindStep(StepId))
		{
			EnterStep(Quest, *Step);
		}
	}
	const FVarrumQuestSaveState* After = FindState(Quest->QuestId);
	if (After && After->ActiveSteps.Num() == 0 && !After->bCompleted)
	{
		CompleteQuest(Quest); // a quest with no enterable steps completes at once
	}
}

void UVarrumQuestSubsystem::EnterStep(UVarrumQuestDataAsset* Quest, const FVarrumQuestStep& Step)
{
	FVarrumQuestSaveState* State = FindState(Quest->QuestId);
	if (!State || State->ActiveSteps.Contains(Step.StepId))
	{
		return;
	}
	State->ActiveSteps.Add(Step.StepId);
	UE_LOG(LogVarrum, Log, TEXT("Quest %s: step started %s"), *Quest->QuestId.ToString(), *Step.StepId.ToString());

	if (!Step.FlagsOnEnter.IsEmpty())
	{
		if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
		{
			Flags->SetFlagsFromString(Step.FlagsOnEnter);
		}
	}
	if (Step.bCheckpointOnEnter)
	{
		PendingCheckpointId = Step.StepId;
	}
	if (!Step.StartDialogueLine.IsNone())
	{
		PendingDialogueLines.Add(Step.StartDialogueLine);
	}
	OnStepStarted.Broadcast(Quest->QuestId, Step.StepId);
	bNeedsAnotherPass = true; // its completion flag may already be set
}

void UVarrumQuestSubsystem::CompleteStep(UVarrumQuestDataAsset* Quest, FName StepId)
{
	FVarrumQuestSaveState* State = FindState(Quest->QuestId);
	if (!State || State->ActiveSteps.Remove(StepId) == 0)
	{
		return;
	}
	State->CompletedSteps.AddUnique(StepId);
	UE_LOG(LogVarrum, Log, TEXT("Quest %s: step complete %s"), *Quest->QuestId.ToString(), *StepId.ToString());
	OnStepCompleted.Broadcast(Quest->QuestId, StepId);

	const UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>();
	if (const FVarrumQuestStep* Step = Quest->FindStep(StepId))
	{
		for (const FName& NextId : Step->NextSteps)
		{
			const FVarrumQuestStep* Next = Quest->FindStep(NextId);
			if (!Next)
			{
				UE_LOG(LogVarrum, Warning, TEXT("Quest %s: step %s links to missing step %s"), *Quest->QuestId.ToString(), *StepId.ToString(), *NextId.ToString());
				continue;
			}
			if (Flags && !Flags->EvaluateRequirement(Next->EntryRequirement))
			{
				continue;
			}
			EnterStep(Quest, *Next);
		}
	}

	State = FindState(Quest->QuestId); // EnterStep may not reallocate, but stay safe
	if (State && State->ActiveSteps.Num() == 0)
	{
		CompleteQuest(Quest);
	}
}

void UVarrumQuestSubsystem::CompleteQuest(UVarrumQuestDataAsset* Quest)
{
	FVarrumQuestSaveState* State = FindState(Quest->QuestId);
	if (!State || State->bCompleted)
	{
		return;
	}
	State->bCompleted = true;
	UE_LOG(LogVarrum, Log, TEXT("Quest complete: %s"), *Quest->QuestId.ToString());
	if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Flags->SetFlag(Quest->GetCompleteFlag());
	}
	OnQuestCompleted.Broadcast(Quest->QuestId);
	if (TrackedQuest == Quest->QuestId)
	{
		RetrackQuest();
	}
}

void UVarrumQuestSubsystem::RunDeferredActions()
{
	const TArray<FName> Lines = MoveTemp(PendingDialogueLines);
	PendingDialogueLines.Reset();
	const FName CheckpointId = PendingCheckpointId;
	PendingCheckpointId = NAME_None;

	if (!CheckpointId.IsNone())
	{
		if (UVarrumCheckpointSubsystem* Checkpoints = GetGameInstance()->GetSubsystem<UVarrumCheckpointSubsystem>())
		{
			Checkpoints->SaveCheckpoint(CheckpointId);
		}
	}
	if (Lines.Num() > 0)
	{
		if (UVarrumDialogueSubsystem* Dialogue = GetGameInstance()->GetSubsystem<UVarrumDialogueSubsystem>())
		{
			// One conversation at a time: the first one wins; others are logged.
			if (!Dialogue->StartConversation(Lines[0]))
			{
				UE_LOG(LogVarrum, Warning, TEXT("Quest step dialogue %s did not start"), *Lines[0].ToString());
			}
			for (int32 i = 1; i < Lines.Num(); ++i)
			{
				UE_LOG(LogVarrum, Warning, TEXT("Quest step dialogue %s skipped: another conversation started in the same update"), *Lines[i].ToString());
			}
		}
	}
}

void UVarrumQuestSubsystem::RetrackQuest()
{
	TrackedQuest = NAME_None;
	for (int32 i = StartOrder.Num() - 1; i >= 0; --i)
	{
		if (IsQuestActive(StartOrder[i]))
		{
			TrackedQuest = StartOrder[i];
			return;
		}
	}
}

FVarrumQuestSaveState* UVarrumQuestSubsystem::FindState(FName QuestId)
{
	return States.Find(QuestId);
}

const FVarrumQuestSaveState* UVarrumQuestSubsystem::FindState(FName QuestId) const
{
	return States.Find(QuestId);
}
