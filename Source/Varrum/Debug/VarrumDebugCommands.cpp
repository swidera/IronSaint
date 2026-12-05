// Varrum: The Iron Saint - console commands for testing, automation (W9) and agents.
//   Varrum.Feedback <note>          screenshot + feedback entry without the note box
//   Varrum.Flags                    list flags and counters
//   Varrum.Flag.Set <F> / Varrum.Flag.Clear <F>
//   Varrum.Quest                    quest state;   Varrum.Quest.Start <Id>
//   Varrum.Dialogue.Start <LineId>  Varrum.Dialogue.Skip   Varrum.Dialogue.Validate
//   Varrum.Dialogue.Auto <0|1>      auto-advance mode (player option)
//   Varrum.Checkpoint.Save <Id>     Varrum.Checkpoint.Load   Varrum.NewGame
//   Varrum.Difficulty <Story|Normal>
#include "CoreMinimal.h"
#include "HAL/IConsoleManager.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "Core/VarrumGameInstance.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Core/VarrumCheckpointSubsystem.h"
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Narrative/Quest/VarrumQuestSubsystem.h"
#include "Debug/VarrumFeedbackSubsystem.h"
#include "Varrum.h"

namespace VarrumDebug
{
	template <typename T>
	static T* GetSub(UWorld* World)
	{
		UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
		return GI ? GI->GetSubsystem<T>() : nullptr;
	}

	static FName ArgName(const TArray<FString>& Args, int32 Index = 0)
	{
		return Args.IsValidIndex(Index) ? FName(*Args[Index]) : NAME_None;
	}

	static void LogLines(const FString& Text)
	{
		TArray<FString> Lines;
		Text.ParseIntoArrayLines(Lines);
		for (const FString& L : Lines)
		{
			UE_LOG(LogVarrum, Display, TEXT("%s"), *L);
		}
	}
}

static FAutoConsoleCommandWithWorldAndArgs GVarrumFeedbackCmd(
	TEXT("Varrum.Feedback"), TEXT("Varrum.Feedback <note>: capture a feedback entry with this note."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumFeedbackSubsystem* Feedback = VarrumDebug::GetSub<UVarrumFeedbackSubsystem>(World))
		{
			Feedback->CaptureWithNote(FString::Join(Args, TEXT(" ")));
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumFlagsCmd(
	TEXT("Varrum.Flags"), TEXT("List story flags and counters."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumStoryFlagsSubsystem* Flags = VarrumDebug::GetSub<UVarrumStoryFlagsSubsystem>(World))
		{
			VarrumDebug::LogLines(Flags->DescribeState());
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumFlagSetCmd(
	TEXT("Varrum.Flag.Set"), TEXT("Varrum.Flag.Set <Flag>"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumStoryFlagsSubsystem* Flags = VarrumDebug::GetSub<UVarrumStoryFlagsSubsystem>(World))
		{
			Flags->SetFlag(VarrumDebug::ArgName(Args));
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumFlagClearCmd(
	TEXT("Varrum.Flag.Clear"), TEXT("Varrum.Flag.Clear <Flag>"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumStoryFlagsSubsystem* Flags = VarrumDebug::GetSub<UVarrumStoryFlagsSubsystem>(World))
		{
			Flags->ClearFlag(VarrumDebug::ArgName(Args));
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumQuestCmd(
	TEXT("Varrum.Quest"), TEXT("Show quest state."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumQuestSubsystem* Quests = VarrumDebug::GetSub<UVarrumQuestSubsystem>(World))
		{
			VarrumDebug::LogLines(Quests->DescribeState());
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumQuestStartCmd(
	TEXT("Varrum.Quest.Start"), TEXT("Varrum.Quest.Start <QuestId>"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumQuestSubsystem* Quests = VarrumDebug::GetSub<UVarrumQuestSubsystem>(World))
		{
			Quests->StartQuest(VarrumDebug::ArgName(Args));
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumDialogueStartCmd(
	TEXT("Varrum.Dialogue.Start"), TEXT("Varrum.Dialogue.Start <LineId>"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumDialogueSubsystem* Dialogue = VarrumDebug::GetSub<UVarrumDialogueSubsystem>(World))
		{
			Dialogue->StartConversation(VarrumDebug::ArgName(Args));
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumDialogueSkipCmd(
	TEXT("Varrum.Dialogue.Skip"), TEXT("Skip to the next choice or the end of the conversation."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumDialogueSubsystem* Dialogue = VarrumDebug::GetSub<UVarrumDialogueSubsystem>(World))
		{
			Dialogue->SkipConversation();
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumDialogueValidateCmd(
	TEXT("Varrum.Dialogue.Validate"), TEXT("Check all dialogue lines: links, speakers, string-table text."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumDialogueSubsystem* Dialogue = VarrumDebug::GetSub<UVarrumDialogueSubsystem>(World))
		{
			TArray<FString> Problems;
			Dialogue->ValidateAllLines(Problems);
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumDialogueAutoCmd(
	TEXT("Varrum.Dialogue.Auto"), TEXT("Varrum.Dialogue.Auto <0|1>: auto-advance mode."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumDialogueSubsystem* Dialogue = VarrumDebug::GetSub<UVarrumDialogueSubsystem>(World))
		{
			Dialogue->SetAutoAdvance(Args.Num() == 0 || Args[0] != TEXT("0"));
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumCheckpointSaveCmd(
	TEXT("Varrum.Checkpoint.Save"), TEXT("Varrum.Checkpoint.Save <Id>: autosave here (testing only)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumCheckpointSubsystem* Checkpoints = VarrumDebug::GetSub<UVarrumCheckpointSubsystem>(World))
		{
			const FName Id = VarrumDebug::ArgName(Args);
			Checkpoints->SaveCheckpoint(Id.IsNone() ? FName(TEXT("CP_Debug")) : Id);
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumCheckpointLoadCmd(
	TEXT("Varrum.Checkpoint.Load"), TEXT("Load the last checkpoint."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumCheckpointSubsystem* Checkpoints = VarrumDebug::GetSub<UVarrumCheckpointSubsystem>(World))
		{
			Checkpoints->LoadLastCheckpoint();
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumNewGameCmd(
	TEXT("Varrum.NewGame"), TEXT("Delete the checkpoint and clear flags and quests."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UVarrumCheckpointSubsystem* Checkpoints = VarrumDebug::GetSub<UVarrumCheckpointSubsystem>(World))
		{
			Checkpoints->StartNewGame();
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GVarrumDifficultyCmd(
	TEXT("Varrum.Difficulty"), TEXT("Varrum.Difficulty <Story|Normal>"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UVarrumGameInstance* GI = World ? Cast<UVarrumGameInstance>(World->GetGameInstance()) : nullptr;
		if (!GI)
		{
			UE_LOG(LogVarrum, Warning, TEXT("Varrum.Difficulty: game instance is not UVarrumGameInstance (check DefaultEngine.ini)"));
			return;
		}
		if (Args.Num() > 0)
		{
			const int64 Value = StaticEnum<EVarrumDifficulty>()->GetValueByNameString(Args[0]);
			if (Value != INDEX_NONE)
			{
				GI->SetDifficulty(static_cast<EVarrumDifficulty>(Value));
			}
		}
		UE_LOG(LogVarrum, Display, TEXT("Difficulty: %s"), *StaticEnum<EVarrumDifficulty>()->GetNameStringByValue(static_cast<int64>(GI->GetDifficulty())));
	}));
