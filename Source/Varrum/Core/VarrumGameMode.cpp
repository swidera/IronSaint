// Varrum: The Iron Saint - base game mode.
#include "Core/VarrumGameMode.h"
#include "Core/VarrumCheckpointSubsystem.h"
#include "Narrative/Quest/VarrumQuestSubsystem.h"
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Debug/VarrumFeedbackSubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Controller.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"
#include "Varrum.h"

AVarrumGameMode::AVarrumGameMode()
{
	// DefaultPawnClass / PlayerControllerClass are set by the Blueprint subclass (BP_VarrumGameMode) owned by the gameplay package.
}

void AVarrumGameMode::RestartPlayer(AController* NewPlayer)
{
	UVarrumCheckpointSubsystem* Checkpoints = UVarrumCheckpointSubsystem::Get(this);
	FTransform SpawnTransform;
	FRotator ControlRotation;
	if (NewPlayer && NewPlayer->IsLocalPlayerController() && Checkpoints
		&& Checkpoints->ConsumePendingSpawn(GetWorld(), SpawnTransform, ControlRotation))
	{
		bSpawnedFromCheckpoint = true;
		UE_LOG(LogVarrum, Log, TEXT("Spawning player at checkpoint %s"), *SpawnTransform.GetLocation().ToString());
		RestartPlayerAtTransform(NewPlayer, SpawnTransform);
		NewPlayer->SetControlRotation(ControlRotation);
		return;
	}
	Super::RestartPlayer(NewPlayer);
}

void AVarrumGameMode::PostLogin(APlayerController* NewPlayer)
{
	Super::PostLogin(NewPlayer);
	if (NewPlayer && NewPlayer->IsLocalController())
	{
		if (UGameInstance* GI = GetGameInstance())
		{
			if (UVarrumFeedbackSubsystem* Feedback = GI->GetSubsystem<UVarrumFeedbackSubsystem>())
			{
				Feedback->BindToPlayer(NewPlayer);
			}
		}
	}
}

void AVarrumGameMode::BeginPlay()
{
	Super::BeginPlay();

	// Next tick: every actor (scene directors, triggers) has run BeginPlay and bound its events,
	// and the player controller and viewport are ready for the bubble.
	GetWorldTimerManager().SetTimerForNextTick(FTimerDelegate::CreateUObject(this, &AVarrumGameMode::StartLevelStory));
}

void AVarrumGameMode::StartLevelStory()
{
	UGameInstance* GI = GetGameInstance();
	if (!GI)
	{
		return;
	}
	if (!QuestToStartOnBeginPlay.IsNone())
	{
		if (UVarrumQuestSubsystem* Quests = GI->GetSubsystem<UVarrumQuestSubsystem>())
		{
			if (!Quests->IsQuestActive(QuestToStartOnBeginPlay) && !Quests->IsQuestCompleted(QuestToStartOnBeginPlay))
			{
				Quests->StartQuest(QuestToStartOnBeginPlay);
			}
		}
	}
	if (!DialogueOnBeginPlay.IsNone() && !bSpawnedFromCheckpoint)
	{
		if (UVarrumDialogueSubsystem* Dialogue = GI->GetSubsystem<UVarrumDialogueSubsystem>())
		{
			if (!Dialogue->IsConversationActive())
			{
				Dialogue->StartConversation(DialogueOnBeginPlay);
			}
		}
	}
}
