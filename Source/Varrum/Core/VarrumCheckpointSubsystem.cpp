// Varrum: The Iron Saint - checkpoint saves.
#include "Core/VarrumCheckpointSubsystem.h"
#include "Core/VarrumSaveGame.h"
#include "Core/VarrumGameInstance.h"
#include "Core/VarrumGameSettings.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Narrative/Quest/VarrumQuestSubsystem.h"
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/EngineVersion.h"
#include "UObject/Package.h"
#include "Varrum.h"

UVarrumCheckpointSubsystem* UVarrumCheckpointSubsystem::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UVarrumCheckpointSubsystem>() : nullptr;
}

void UVarrumCheckpointSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Collection.InitializeDependency<UVarrumStoryFlagsSubsystem>();
	Collection.InitializeDependency<UVarrumQuestSubsystem>();
	if (UVarrumDialogueSubsystem* Dialogue = Collection.InitializeDependency<UVarrumDialogueSubsystem>())
	{
		ConversationEndedHandle = Dialogue->OnConversationEndedNative.AddUObject(this, &UVarrumCheckpointSubsystem::HandleConversationEnded);
	}
}

void UVarrumCheckpointSubsystem::Deinitialize()
{
	if (UVarrumDialogueSubsystem* Dialogue = GetGameInstance()->GetSubsystem<UVarrumDialogueSubsystem>())
	{
		Dialogue->OnConversationEndedNative.Remove(ConversationEndedHandle);
	}
	Super::Deinitialize();
}

FString UVarrumCheckpointSubsystem::GetCleanLevelPackageName(const UWorld* World)
{
	if (!World)
	{
		return FString();
	}
	return UWorld::RemovePIEPrefix(World->GetPackage()->GetName());
}

void UVarrumCheckpointSubsystem::SaveCheckpoint(FName CheckpointId)
{
	UWorld* World = GetGameInstance()->GetWorld();
	APlayerController* PC = World ? UGameplayStatics::GetPlayerController(World, 0) : nullptr;
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		UE_LOG(LogVarrum, Warning, TEXT("Checkpoint %s: no player pawn, not saved"), *CheckpointId.ToString());
		return;
	}
	const UVarrumDialogueSubsystem* Dialogue = GetGameInstance()->GetSubsystem<UVarrumDialogueSubsystem>();
	if (Dialogue && Dialogue->IsConversationActive())
	{
		bHasDeferredSave = true;
		bDeferredHasExplicitTransform = false;
		DeferredCheckpointId = CheckpointId;
		UE_LOG(LogVarrum, Log, TEXT("Checkpoint %s deferred until the conversation ends"), *CheckpointId.ToString());
		return;
	}
	WriteSave(CheckpointId, Pawn->GetActorTransform(), PC->GetControlRotation());
}

void UVarrumCheckpointSubsystem::SaveCheckpointAt(FName CheckpointId, const FTransform& RespawnTransform)
{
	const UVarrumDialogueSubsystem* Dialogue = GetGameInstance()->GetSubsystem<UVarrumDialogueSubsystem>();
	if (Dialogue && Dialogue->IsConversationActive())
	{
		bHasDeferredSave = true;
		bDeferredHasExplicitTransform = true;
		DeferredCheckpointId = CheckpointId;
		DeferredTransform = RespawnTransform;
		UE_LOG(LogVarrum, Log, TEXT("Checkpoint %s deferred until the conversation ends"), *CheckpointId.ToString());
		return;
	}
	WriteSave(CheckpointId, RespawnTransform, RespawnTransform.Rotator());
}

void UVarrumCheckpointSubsystem::HandleConversationEnded()
{
	if (!bHasDeferredSave)
	{
		return;
	}
	bHasDeferredSave = false;
	if (bDeferredHasExplicitTransform)
	{
		SaveCheckpointAt(DeferredCheckpointId, DeferredTransform);
	}
	else
	{
		SaveCheckpoint(DeferredCheckpointId);
	}
}

void UVarrumCheckpointSubsystem::WriteSave(FName CheckpointId, const FTransform& RespawnTransform, const FRotator& ControlRotation)
{
	UGameInstance* GI = GetGameInstance();
	UWorld* World = GI->GetWorld();

	UVarrumSaveGame* Save = Cast<UVarrumSaveGame>(UGameplayStatics::CreateSaveGameObject(UVarrumSaveGame::StaticClass()));
	if (!Save)
	{
		return;
	}
	Save->SaveVersion = EVarrumSaveVersion::Latest;
	Save->BuildVersion = FString::Printf(TEXT("%s %s"), FApp::GetBuildVersion(), *FEngineVersion::Current().ToString());
	Save->SavedAtUtc = FDateTime::UtcNow();
	Save->CheckpointId = CheckpointId;
	Save->LevelPackageName = GetCleanLevelPackageName(World);
	Save->PlayerTransform = RespawnTransform;
	Save->ControlRotation = ControlRotation;
	Save->Difficulty = UVarrumGameInstance::GetVarrumDifficulty(GI);
	if (const UVarrumStoryFlagsSubsystem* Flags = GI->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Save->StoryFlags = Flags->MakeSnapshot();
	}
	if (const UVarrumQuestSubsystem* Quests = GI->GetSubsystem<UVarrumQuestSubsystem>())
	{
		Save->Quests = Quests->MakeSnapshot();
		Quests->GetActiveQuestStep(Save->QuestId, Save->QuestStepId);
	}
	LastSave = Save;

	const FString& Slot = UVarrumGameSettings::Get()->CheckpointSlotName;
	UE_LOG(LogVarrum, Log, TEXT("Checkpoint %s: saving (level %s, quest %s/%s)"), *CheckpointId.ToString(),
		*Save->LevelPackageName, *Save->QuestId.ToString(), *Save->QuestStepId.ToString());

	FAsyncSaveGameToSlotDelegate Done;
	Done.BindUObject(this, &UVarrumCheckpointSubsystem::HandleAsyncSaveFinished, CheckpointId);
	UGameplayStatics::AsyncSaveGameToSlot(Save, Slot, 0, Done);
}

void UVarrumCheckpointSubsystem::HandleAsyncSaveFinished(const FString& SlotName, const int32 UserIndex, bool bSuccess, FName CheckpointId)
{
	if (!bSuccess)
	{
		UE_LOG(LogVarrum, Error, TEXT("Checkpoint %s: save to slot %s FAILED"), *CheckpointId.ToString(), *SlotName);
	}
	OnCheckpointSaved.Broadcast(CheckpointId, bSuccess);
}

bool UVarrumCheckpointSubsystem::HasCheckpoint() const
{
	return UGameplayStatics::DoesSaveGameExist(UVarrumGameSettings::Get()->CheckpointSlotName, 0);
}

bool UVarrumCheckpointSubsystem::LoadLastCheckpoint()
{
	const FString& Slot = UVarrumGameSettings::Get()->CheckpointSlotName;
	if (!UGameplayStatics::DoesSaveGameExist(Slot, 0))
	{
		return false;
	}
	UVarrumSaveGame* Save = Cast<UVarrumSaveGame>(UGameplayStatics::LoadGameFromSlot(Slot, 0));
	if (!Save)
	{
		UE_LOG(LogVarrum, Warning, TEXT("Checkpoint slot %s is not a Varrum save"), *Slot);
		return false;
	}
	if (!Save->MigrateToLatest())
	{
		return false;
	}
	LastSave = Save;

	UGameInstance* GI = GetGameInstance();
	if (UVarrumGameInstance* VarrumGI = Cast<UVarrumGameInstance>(GI))
	{
		VarrumGI->SetDifficulty(Save->Difficulty);
	}
	if (UVarrumDialogueSubsystem* Dialogue = GI->GetSubsystem<UVarrumDialogueSubsystem>())
	{
		Dialogue->EndConversation();
	}
	// Quests first (no side effects on restore), then flags, so flag broadcasts see the restored quest state.
	if (UVarrumQuestSubsystem* Quests = GI->GetSubsystem<UVarrumQuestSubsystem>())
	{
		Quests->RestoreSnapshot(Save->Quests);
	}
	if (UVarrumStoryFlagsSubsystem* Flags = GI->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Flags->RestoreSnapshot(Save->StoryFlags);
	}

	bHasPendingSpawn = true;
	PendingSpawnLevel = Save->LevelPackageName;
	PendingSpawnTransform = Save->PlayerTransform;
	PendingSpawnControlRotation = Save->ControlRotation;
	bHasDeferredSave = false;

	UE_LOG(LogVarrum, Log, TEXT("Checkpoint %s loaded; opening %s"), *Save->CheckpointId.ToString(), *Save->LevelPackageName);
	OnCheckpointLoaded.Broadcast(Save->CheckpointId);

	if (!Save->LevelPackageName.IsEmpty())
	{
		UGameplayStatics::OpenLevel(GI, FName(*Save->LevelPackageName));
	}
	return true;
}

void UVarrumCheckpointSubsystem::StartNewGame()
{
	const FString& Slot = UVarrumGameSettings::Get()->CheckpointSlotName;
	if (UGameplayStatics::DoesSaveGameExist(Slot, 0))
	{
		UGameplayStatics::DeleteGameInSlot(Slot, 0);
	}
	LastSave = nullptr;
	bHasPendingSpawn = false;
	bHasDeferredSave = false;
	if (UVarrumGameInstance* VarrumGI = Cast<UVarrumGameInstance>(GetGameInstance()))
	{
		VarrumGI->ResetRunState();
	}
}

bool UVarrumCheckpointSubsystem::ConsumePendingSpawn(const UWorld* World, FTransform& OutTransform, FRotator& OutControlRotation)
{
	if (!bHasPendingSpawn || GetCleanLevelPackageName(World) != PendingSpawnLevel)
	{
		return false;
	}
	bHasPendingSpawn = false;
	OutTransform = PendingSpawnTransform;
	OutControlRotation = PendingSpawnControlRotation;
	return true;
}
