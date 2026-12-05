// Varrum: The Iron Saint - the feedback key (W9).
#include "Debug/VarrumFeedbackSubsystem.h"
#include "Debug/VarrumFeedbackNoteWidget.h"
#include "Core/VarrumGameInstance.h"
#include "Core/VarrumGameSettings.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Core/VarrumCheckpointSubsystem.h"
#include "Core/VarrumSaveGame.h"
#include "Narrative/Quest/VarrumQuestSubsystem.h"
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "TimerManager.h"
#include "UnrealClient.h"
#include "Varrum.h"

namespace VarrumFeedback
{
	static TSharedPtr<FJsonObject> MakeVector(const FVector& V)
	{
		TSharedPtr<FJsonObject> Obj = MakeShared<FJsonObject>();
		Obj->SetNumberField(TEXT("x"), V.X);
		Obj->SetNumberField(TEXT("y"), V.Y);
		Obj->SetNumberField(TEXT("z"), V.Z);
		return Obj;
	}

	static TSharedPtr<FJsonObject> MakeRotator(const FRotator& R)
	{
		TSharedPtr<FJsonObject> Obj = MakeShared<FJsonObject>();
		Obj->SetNumberField(TEXT("pitch"), R.Pitch);
		Obj->SetNumberField(TEXT("yaw"), R.Yaw);
		Obj->SetNumberField(TEXT("roll"), R.Roll);
		return Obj;
	}
}

UVarrumFeedbackSubsystem* UVarrumFeedbackSubsystem::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UVarrumFeedbackSubsystem>() : nullptr;
}

void UVarrumFeedbackSubsystem::Deinitialize()
{
	CloseNoteWidget();
	PendingEntry.Reset();
	Super::Deinitialize();
}

FString UVarrumFeedbackSubsystem::GetFeedbackDirectory()
{
	return FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / UVarrumGameSettings::Get()->FeedbackFolderName);
}

FString UVarrumFeedbackSubsystem::GetFeedbackFilePath()
{
	return GetFeedbackDirectory() / TEXT("feedback.jsonl");
}

void UVarrumFeedbackSubsystem::BindToPlayer(APlayerController* PlayerController)
{
	const UVarrumGameSettings* Settings = UVarrumGameSettings::Get();
	if (!PlayerController || !Settings->bFeedbackEnabled || BoundPlayer.Get() == PlayerController)
	{
		return;
	}
	BoundPlayer = PlayerController;

	if (!MappingContext)
	{
		MappingContext = Settings->FeedbackMappingContext.LoadSynchronous();
		FeedbackAction = Settings->FeedbackAction.LoadSynchronous();
		if (!MappingContext || !FeedbackAction)
		{
			MappingContext = NewObject<UInputMappingContext>(this, TEXT("IMC_Feedback_Runtime"));
			FeedbackAction = NewObject<UInputAction>(this, TEXT("IA_Feedback_Runtime"));
			for (const FKey& Key : Settings->FeedbackKeys)
			{
				MappingContext->MapKey(FeedbackAction, Key);
			}
		}
	}

	if (ULocalPlayer* LocalPlayer = PlayerController->GetLocalPlayer())
	{
		if (UEnhancedInputLocalPlayerSubsystem* EnhancedInput = LocalPlayer->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
		{
			EnhancedInput->AddMappingContext(MappingContext, 1000);
		}
	}

	// Highest priority and non-blocking, so the key works during dialogue and never steals gameplay input.
	InputComponent = NewObject<UEnhancedInputComponent>(PlayerController, TEXT("VarrumFeedbackInput"));
	InputComponent->Priority = 1000;
	InputComponent->bBlockInput = false;
	InputComponent->BindAction(FeedbackAction, ETriggerEvent::Started, this, &UVarrumFeedbackSubsystem::HandleFeedbackAction);
	PlayerController->PushInputComponent(InputComponent);

	UE_LOG(LogVarrum, Log, TEXT("Feedback key bound. Entries go to %s"), *GetFeedbackFilePath());
}

void UVarrumFeedbackSubsystem::HandleFeedbackAction(const FInputActionValue& Value)
{
	BeginCapture();
}

void UVarrumFeedbackSubsystem::BeginCapture()
{
	if (IsCapturing() || !StartEntry())
	{
		return;
	}
	// Open the note box a moment later so it is not in the screenshot.
	UWorld* World = GetGameInstance()->GetWorld();
	if (World)
	{
		FTimerHandle Handle;
		World->GetTimerManager().SetTimer(Handle, FTimerDelegate::CreateUObject(this, &UVarrumFeedbackSubsystem::OpenNoteWidget), 0.15f, false);
	}
	else
	{
		WriteEntry(FString());
	}
}

void UVarrumFeedbackSubsystem::CaptureWithNote(const FString& Note)
{
	if (IsCapturing() || !StartEntry())
	{
		return;
	}
	WriteEntry(Note);
}

bool UVarrumFeedbackSubsystem::StartEntry()
{
	UGameInstance* GI = GetGameInstance();
	UWorld* World = GI ? GI->GetWorld() : nullptr;
	if (!World)
	{
		return false;
	}

	const FString Dir = GetFeedbackDirectory();
	IFileManager::Get().MakeDirectory(*Dir, /*Tree=*/true);

	const FDateTime Now = FDateTime::Now();
	++EntriesThisSession;
	PendingScreenshotFile = FString::Printf(TEXT("%s_%03d.png"), *Now.ToString(TEXT("%Y%m%d_%H%M%S")), EntriesThisSession);
	FScreenshotRequest::RequestScreenshot(Dir / PendingScreenshotFile, UVarrumGameSettings::Get()->bFeedbackScreenshotShowsUI, /*bAddFilenameSuffix=*/false);

	TSharedPtr<FJsonObject> Entry = MakeShared<FJsonObject>();
	Entry->SetStringField(TEXT("time_utc"), FDateTime::UtcNow().ToIso8601());
	Entry->SetStringField(TEXT("time_local"), Now.ToString(TEXT("%Y-%m-%d %H:%M:%S")));
	Entry->SetStringField(TEXT("build"), FString::Printf(TEXT("%s %s"), FApp::GetBuildVersion(), LexToString(FApp::GetBuildConfiguration())));
	Entry->SetStringField(TEXT("level"), UVarrumCheckpointSubsystem::GetCleanLevelPackageName(World));
	Entry->SetNumberField(TEXT("level_time_seconds"), World->GetTimeSeconds());
	Entry->SetStringField(TEXT("screenshot"), PendingScreenshotFile);
	Entry->SetStringField(TEXT("difficulty"), StaticEnum<EVarrumDifficulty>()->GetNameStringByValue(static_cast<int64>(UVarrumGameInstance::GetVarrumDifficulty(GI))));

	APlayerController* PC = GI->GetFirstLocalPlayerController(World);
	if (const APawn* Pawn = PC ? PC->GetPawn() : nullptr)
	{
		Entry->SetObjectField(TEXT("location"), VarrumFeedback::MakeVector(Pawn->GetActorLocation()));
		Entry->SetObjectField(TEXT("rotation"), VarrumFeedback::MakeRotator(Pawn->GetActorRotation()));
		Entry->SetStringField(TEXT("pawn"), Pawn->GetClass()->GetName());
	}
	if (PC && PC->PlayerCameraManager)
	{
		Entry->SetObjectField(TEXT("camera_location"), VarrumFeedback::MakeVector(PC->PlayerCameraManager->GetCameraLocation()));
		Entry->SetObjectField(TEXT("camera_rotation"), VarrumFeedback::MakeRotator(PC->PlayerCameraManager->GetCameraRotation()));
	}

	if (const UVarrumQuestSubsystem* Quests = GI->GetSubsystem<UVarrumQuestSubsystem>())
	{
		FName QuestId, StepId;
		Quests->GetActiveQuestStep(QuestId, StepId);
		Entry->SetStringField(TEXT("quest"), QuestId.IsNone() ? FString() : QuestId.ToString());
		Entry->SetStringField(TEXT("quest_step"), StepId.IsNone() ? FString() : StepId.ToString());
		Entry->SetStringField(TEXT("quest_journal"), Quests->GetStepJournalText(QuestId, StepId).ToString());
	}
	if (const UVarrumDialogueSubsystem* Dialogue = GI->GetSubsystem<UVarrumDialogueSubsystem>())
	{
		const FVarrumDisplayedLine Line = Dialogue->GetCurrentLine();
		Entry->SetStringField(TEXT("dialogue_line"), Dialogue->IsConversationActive() ? Line.LineId.ToString() : FString());
		Entry->SetStringField(TEXT("dialogue_text"), Dialogue->IsConversationActive() ? Line.Text.ToString() : FString());
	}
	if (const UVarrumCheckpointSubsystem* Checkpoints = GI->GetSubsystem<UVarrumCheckpointSubsystem>())
	{
		if (const UVarrumSaveGame* Save = Checkpoints->GetLastSave())
		{
			Entry->SetStringField(TEXT("last_checkpoint"), Save->CheckpointId.ToString());
		}
	}
	if (const UVarrumStoryFlagsSubsystem* Flags = GI->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		TArray<TSharedPtr<FJsonValue>> FlagValues;
		for (const FName& Flag : Flags->GetAllFlags())
		{
			FlagValues.Add(MakeShared<FJsonValueString>(Flag.ToString()));
		}
		Entry->SetArrayField(TEXT("flags"), FlagValues);

		TSharedPtr<FJsonObject> Counters = MakeShared<FJsonObject>();
		for (const TPair<FName, int32>& Pair : Flags->GetAllCounters())
		{
			Counters->SetNumberField(Pair.Key.ToString(), Pair.Value);
		}
		Entry->SetObjectField(TEXT("counters"), Counters);
	}

	PendingEntry = Entry;
	UE_LOG(LogVarrum, Log, TEXT("Feedback: screenshot %s requested"), *PendingScreenshotFile);
	return true;
}

void UVarrumFeedbackSubsystem::OpenNoteWidget()
{
	if (!PendingEntry.IsValid())
	{
		return;
	}
	UGameInstance* GI = GetGameInstance();
	UWorld* World = GI->GetWorld();
	APlayerController* PC = World ? GI->GetFirstLocalPlayerController(World) : nullptr;
	if (!PC)
	{
		WriteEntry(FString());
		return;
	}

	TSubclassOf<UVarrumFeedbackNoteWidget> WidgetClass = UVarrumGameSettings::Get()->FeedbackNoteWidgetClass.LoadSynchronous();
	if (!WidgetClass)
	{
		WidgetClass = UVarrumFeedbackNoteWidget::StaticClass();
	}
	NoteWidget = CreateWidget<UVarrumFeedbackNoteWidget>(PC, WidgetClass);
	if (!NoteWidget)
	{
		WriteEntry(FString());
		return;
	}
	NoteWidget->InitializeForFeedback(this);
	NoteWidget->AddToViewport(1000);

	FInputModeUIOnly Mode;
	if (UWidget* Focus = NoteWidget->GetFocusTarget())
	{
		Mode.SetWidgetToFocus(Focus->TakeWidget());
	}
	PC->SetInputMode(Mode);
	PC->SetShowMouseCursor(true);

	if (UVarrumGameSettings::Get()->bPauseWhileTypingFeedback && !UGameplayStatics::IsGamePaused(World))
	{
		bPausedGame = UGameplayStatics::SetGamePaused(World, true);
	}
}

void UVarrumFeedbackSubsystem::CloseNoteWidget()
{
	if (!NoteWidget)
	{
		return;
	}
	NoteWidget->RemoveFromParent();
	NoteWidget = nullptr;

	UGameInstance* GI = GetGameInstance();
	UWorld* World = GI ? GI->GetWorld() : nullptr;
	if (bPausedGame && World)
	{
		UGameplayStatics::SetGamePaused(World, false);
	}
	bPausedGame = false;

	if (APlayerController* PC = World ? GI->GetFirstLocalPlayerController(World) : nullptr)
	{
		// Give input back the way the dialogue expects it (choices need UI focus and a cursor).
		const UVarrumDialogueSubsystem* Dialogue = GI->GetSubsystem<UVarrumDialogueSubsystem>();
		if (Dialogue && Dialogue->IsWaitingForChoice())
		{
			PC->SetInputMode(FInputModeGameAndUI());
			PC->SetShowMouseCursor(true);
		}
		else
		{
			PC->SetInputMode(FInputModeGameOnly());
			PC->SetShowMouseCursor(false);
		}
	}
}

void UVarrumFeedbackSubsystem::SubmitNote(const FString& Note)
{
	CloseNoteWidget();
	WriteEntry(Note);
}

void UVarrumFeedbackSubsystem::CancelNote()
{
	CloseNoteWidget();
	WriteEntry(FString());
}

void UVarrumFeedbackSubsystem::WriteEntry(const FString& Note)
{
	if (!PendingEntry.IsValid())
	{
		return;
	}
	TSharedPtr<FJsonObject> Entry = PendingEntry;
	PendingEntry.Reset();
	Entry->SetStringField(TEXT("note"), Note);

	FString Line;
	const TSharedRef<TJsonWriter<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>> Writer = TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Line);
	if (!FJsonSerializer::Serialize(Entry.ToSharedRef(), Writer))
	{
		UE_LOG(LogVarrum, Error, TEXT("Feedback: could not serialize entry"));
		return;
	}
	Line += TEXT("\n"); // JSON Lines: one object per line

	const FString Path = GetFeedbackFilePath();
	const bool bOk = FFileHelper::SaveStringToFile(Line, *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
	if (bOk)
	{
		UE_LOG(LogVarrum, Log, TEXT("Feedback saved to %s (%s)"), *Path, *PendingScreenshotFile);
		OnFeedbackSaved.Broadcast(PendingScreenshotFile, Note);
	}
	else
	{
		UE_LOG(LogVarrum, Error, TEXT("Feedback: could not write %s"), *Path);
	}
}
