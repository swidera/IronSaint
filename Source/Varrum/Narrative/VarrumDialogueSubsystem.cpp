// Varrum: The Iron Saint - dialogue runtime (W4).
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Narrative/VarrumDialogueWidget.h"
#include "Core/VarrumGameSettings.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "Components/AudioComponent.h"
#include "Engine/DataTable.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "Internationalization/StringTable.h"
#include "Internationalization/StringTableCore.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Sound/SoundBase.h"
#include "Varrum.h"

static TAutoConsoleVariable<int32> CVarVarrumDialogueAutoPlay(
	TEXT("varrum.Dialogue.AutoPlay"),
	0,
	TEXT("1 = unattended dialogue: every line auto-advances quickly and the first choice is picked (automated runs). ")
	TEXT("Also enabled by the -VarrumAutoPlay command-line switch."),
	ECVF_Default);

namespace VarrumDialogue
{
	static const TCHAR* DialogueTablePrefix = TEXT("DT_");
	static const TCHAR* StringTablePrefix = TEXT("ST_");
}

UVarrumDialogueSubsystem* UVarrumDialogueSubsystem::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UVarrumDialogueSubsystem>() : nullptr;
}

void UVarrumDialogueSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Collection.InitializeDependency<UVarrumStoryFlagsSubsystem>();

	bAutoAdvance = UVarrumGameSettings::Get()->bAutoAdvanceByDefault;
	if (FParse::Param(FCommandLine::Get(), TEXT("VarrumAutoPlay")))
	{
		SetAutoPlay(true);
	}
	WorldCleanupHandle = FWorldDelegates::OnWorldCleanup.AddUObject(this, &UVarrumDialogueSubsystem::HandleWorldCleanup);
}

void UVarrumDialogueSubsystem::Deinitialize()
{
	FWorldDelegates::OnWorldCleanup.Remove(WorldCleanupHandle);
	if (bActive)
	{
		FinishConversation(false, /*bCompleted=*/false);
	}
	Super::Deinitialize();
}

// =====================================================================================================================
// Data
// =====================================================================================================================

void UVarrumDialogueSubsystem::RegisterDialogueTable(UDataTable* Table, FSoftObjectPath StringTable)
{
	EnsureTablesLoaded();
	AddTableInternal(Table, StringTable);
}

void UVarrumDialogueSubsystem::EnsureTablesLoaded()
{
	if (bTablesLoaded)
	{
		return;
	}
	bTablesLoaded = true;

	const UVarrumGameSettings* Settings = UVarrumGameSettings::Get();
	for (const FVarrumDialogueTableEntry& Entry : Settings->DialogueTables)
	{
		if (UDataTable* Table = Entry.DialogueTable.LoadSynchronous())
		{
			AddTableInternal(Table, Entry.StringTable);
		}
		else if (!Entry.DialogueTable.IsNull())
		{
			UE_LOG(LogVarrum, Warning, TEXT("Dialogue table not found: %s"), *Entry.DialogueTable.ToString());
		}
	}
	if (Settings->bAutoDiscoverDialogueTables)
	{
		DiscoverTables();
	}

	SpeakerTable = Settings->SpeakerTable.LoadSynchronous();
	if (!SpeakerTable)
	{
		UE_LOG(LogVarrum, Warning, TEXT("Speaker table not found (%s): bubbles will show no names or portraits."), *Settings->SpeakerTable.ToString());
	}
	else if (SpeakerTable->GetRowStruct() != FVarrumSpeakerRow::StaticStruct())
	{
		UE_LOG(LogVarrum, Error, TEXT("Speaker table %s does not use FVarrumSpeakerRow."), *SpeakerTable->GetPathName());
		SpeakerTable = nullptr;
	}
	UE_LOG(LogVarrum, Log, TEXT("Dialogue: %d tables, %d lines registered"), Tables.Num(), LineIndex.Num());
}

void UVarrumDialogueSubsystem::DiscoverTables()
{
	const FString Folder = UVarrumGameSettings::Get()->DialogueTableFolder.Path;
	if (Folder.IsEmpty())
	{
		return;
	}
	IAssetRegistry& AssetRegistry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
#if WITH_EDITOR
	if (AssetRegistry.IsLoadingAssets())
	{
		AssetRegistry.ScanPathsSynchronous({ Folder }, /*bForceRescan=*/false);
	}
#endif
	FARFilter Filter;
	Filter.PackagePaths.Add(FName(*Folder));
	Filter.bRecursivePaths = true;
	Filter.ClassPaths.Add(UDataTable::StaticClass()->GetClassPathName());

	TArray<FAssetData> Assets;
	AssetRegistry.GetAssets(Filter, Assets);
	for (const FAssetData& Asset : Assets)
	{
		UDataTable* Table = Cast<UDataTable>(Asset.GetAsset());
		if (Table && Table->GetRowStruct() == FVarrumDialogueLine::StaticStruct() && !Tables.Contains(Table))
		{
			AddTableInternal(Table, FSoftObjectPath());
		}
	}
}

void UVarrumDialogueSubsystem::AddTableInternal(UDataTable* Table, const FSoftObjectPath& StringTable)
{
	if (!Table)
	{
		return;
	}
	if (Table->GetRowStruct() != FVarrumDialogueLine::StaticStruct())
	{
		UE_LOG(LogVarrum, Error, TEXT("%s is not a FVarrumDialogueLine table; ignored."), *Table->GetPathName());
		return;
	}
	if (Tables.Contains(Table))
	{
		return;
	}

	FSoftObjectPath StringTablePath = StringTable;
	if (StringTablePath.IsNull())
	{
		// Convention: DT_Dialogue_P1 -> <StringTableFolder>/ST_Dialogue_P1.ST_Dialogue_P1
		FString Name = Table->GetName();
		if (Name.StartsWith(VarrumDialogue::DialogueTablePrefix))
		{
			Name = FString(VarrumDialogue::StringTablePrefix) + Name.RightChop(FCString::Strlen(VarrumDialogue::DialogueTablePrefix));
		}
		const FString Folder = UVarrumGameSettings::Get()->StringTableFolder.Path;
		StringTablePath = FSoftObjectPath(FString::Printf(TEXT("%s/%s.%s"), *Folder, *Name, *Name));
	}

	const int32 TableIndex = Tables.Add(Table);
	TableStringIds.Add(FName(*StringTablePath.ToString()));

	int32 Added = 0;
	for (const FName& RowName : Table->GetRowNames())
	{
		if (const int32* Existing = LineIndex.Find(RowName))
		{
			UE_LOG(LogVarrum, Error, TEXT("Dialogue line %s is in both %s and %s; keeping the first."),
				*RowName.ToString(), *Tables[*Existing]->GetName(), *Table->GetName());
			continue;
		}
		LineIndex.Add(RowName, TableIndex);
		++Added;
	}
	UE_LOG(LogVarrum, Log, TEXT("Dialogue table %s: %d lines, text from %s"), *Table->GetName(), Added, *StringTablePath.ToString());
}

int32 UVarrumDialogueSubsystem::FindTableIndex(FName LineId) const
{
	const_cast<UVarrumDialogueSubsystem*>(this)->EnsureTablesLoaded();
	const int32* Found = LineIndex.Find(LineId);
	return Found ? *Found : INDEX_NONE;
}

const FVarrumDialogueLine* UVarrumDialogueSubsystem::FindLine(FName LineId) const
{
	const int32 TableIndex = FindTableIndex(LineId);
	if (!Tables.IsValidIndex(TableIndex) || !Tables[TableIndex])
	{
		return nullptr;
	}
	return Tables[TableIndex]->FindRow<FVarrumDialogueLine>(LineId, TEXT("VarrumDialogue"), /*bWarnIfRowMissing=*/false);
}

bool UVarrumDialogueSubsystem::GetLine(FName LineId, FVarrumDialogueLine& OutLine) const
{
	if (const FVarrumDialogueLine* Line = FindLine(LineId))
	{
		OutLine = *Line;
		return true;
	}
	return false;
}

FName UVarrumDialogueSubsystem::GetStringTableIdForLine(FName LineId) const
{
	const int32 TableIndex = FindTableIndex(LineId);
	return TableStringIds.IsValidIndex(TableIndex) ? TableStringIds[TableIndex] : NAME_None;
}

FText UVarrumDialogueSubsystem::GetLineText(FName LineId) const
{
	const FName TableId = GetStringTableIdForLine(LineId);
	if (TableId.IsNone())
	{
		return FText::GetEmpty();
	}
	return FText::FromStringTable(TableId, LineId.ToString());
}

const FVarrumSpeakerRow* UVarrumDialogueSubsystem::FindSpeaker(FName SpeakerId) const
{
	const_cast<UVarrumDialogueSubsystem*>(this)->EnsureTablesLoaded();
	if (!SpeakerTable || SpeakerId.IsNone())
	{
		return nullptr;
	}
	return SpeakerTable->FindRow<FVarrumSpeakerRow>(SpeakerId, TEXT("VarrumSpeaker"), /*bWarnIfRowMissing=*/false);
}

FVarrumDisplayedLine UVarrumDialogueSubsystem::BuildDisplayedLine(FName LineId) const
{
	const UVarrumGameSettings* Settings = UVarrumGameSettings::Get();
	FVarrumDisplayedLine Out;
	const FVarrumDialogueLine* Line = FindLine(LineId);
	if (!Line)
	{
		return Out;
	}

	Out.LineId = LineId;
	Out.SceneId = Line->SceneId;
	Out.SpeakerId = Line->Speaker;
	Out.Emotion = Line->Emotion;
	Out.NonVerbal = Line->NonVerbal;
	Out.CameraCue = Line->Camera;
	Out.Text = GetLineText(LineId);

	if (const FVarrumSpeakerRow* Speaker = FindSpeaker(Line->Speaker))
	{
		if (!Speaker->DisplayNameKey.IsEmpty() && !Settings->SpeakerStringTable.IsNull())
		{
			Out.SpeakerName = FText::FromStringTable(FName(*Settings->SpeakerStringTable.ToString()), Speaker->DisplayNameKey);
		}
		Out.AccentColor = Speaker->AccentColor;
		Out.bSpeakerIsPlayer = Speaker->bIsPlayer;
		Out.Style = Speaker->Style;

		const TSoftObjectPtr<UObject>* PortraitRef = Speaker->Portraits.Find(Line->Emotion);
		if (!PortraitRef || PortraitRef->IsNull())
		{
			PortraitRef = Speaker->Portraits.Find(EVarrumEmotion::Neutral);
		}
		if (PortraitRef && !PortraitRef->IsNull())
		{
			Out.Portrait = PortraitRef->LoadSynchronous();
		}
	}

	if (Out.Style == EVarrumSpeakerStyle::Prompt)
	{
		Out.Text = FormatInputTokens(Out.Text);
	}

	// Choices (filtered by their RequireFlag).
	if (Line->HasChoices())
	{
		const UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>();
		for (const FName& ChoiceId : Line->GetChoiceIds())
		{
			const FVarrumDialogueLine* ChoiceLine = FindLine(ChoiceId);
			if (!ChoiceLine)
			{
				UE_LOG(LogVarrum, Warning, TEXT("Line %s: choice %s does not exist"), *LineId.ToString(), *ChoiceId.ToString());
				continue;
			}
			if (Flags && !Flags->EvaluateRequirement(ChoiceLine->RequireFlag))
			{
				continue;
			}
			FVarrumDialogueChoice& Choice = Out.Choices.AddDefaulted_GetRef();
			Choice.Index = Out.Choices.Num() - 1;
			Choice.LineId = ChoiceId;
			Choice.Text = GetLineText(ChoiceId);
		}
	}

	// Timing: voice duration when VO exists, otherwise text length.
	float VoiceSeconds = 0.f;
	if (!Line->AudioAsset.IsNull())
	{
		if (const USoundBase* Voice = Line->AudioAsset.LoadSynchronous())
		{
			const float Duration = Voice->GetDuration();
			if (Duration > 0.f && Duration < 3600.f)
			{
				VoiceSeconds = Duration;
				Out.bHasVoice = true;
			}
		}
	}
	if (Out.bHasVoice)
	{
		Out.DisplaySeconds = VoiceSeconds + Settings->VoiceTailSeconds;
	}
	else
	{
		const int32 Characters = Out.Text.ToString().Len();
		Out.DisplaySeconds = FMath::Clamp(Settings->TextTimingBaseSeconds + Characters * Settings->TextTimingSecondsPerCharacter,
			Settings->TextTimingMinSeconds, Settings->TextTimingMaxSeconds);
	}
	return Out;
}

TArray<FName> UVarrumDialogueSubsystem::GetAllLineIds() const
{
	const_cast<UVarrumDialogueSubsystem*>(this)->EnsureTablesLoaded();
	TArray<FName> Ids;
	LineIndex.GetKeys(Ids);
	Ids.Sort(FNameLexicalLess());
	return Ids;
}

int32 UVarrumDialogueSubsystem::ValidateAllLines(TArray<FString>& OutProblems) const
{
	OutProblems.Reset();
	for (const FName& LineId : GetAllLineIds())
	{
		const FVarrumDialogueLine* Line = FindLine(LineId);
		if (!Line)
		{
			continue;
		}
		if (!Line->Next.IsNone() && !FindLine(Line->Next))
		{
			OutProblems.Add(FString::Printf(TEXT("%s: Next %s does not exist"), *LineId.ToString(), *Line->Next.ToString()));
		}
		for (const FName& ChoiceId : Line->GetChoiceIds())
		{
			if (!FindLine(ChoiceId))
			{
				OutProblems.Add(FString::Printf(TEXT("%s: choice %s does not exist"), *LineId.ToString(), *ChoiceId.ToString()));
			}
		}
		if (SpeakerTable && !FindSpeaker(Line->Speaker))
		{
			OutProblems.Add(FString::Printf(TEXT("%s: speaker %s is not in the speaker table"), *LineId.ToString(), *Line->Speaker.ToString()));
		}
		const FName TableId = GetStringTableIdForLine(LineId);
		const UStringTable* StringTableAsset = Cast<UStringTable>(FSoftObjectPath(TableId.ToString()).TryLoad());
		FString Source;
		if (!StringTableAsset)
		{
			OutProblems.Add(FString::Printf(TEXT("%s: string table %s not found"), *LineId.ToString(), *TableId.ToString()));
		}
		else if (!StringTableAsset->GetStringTable()->GetSourceString(FTextKey(LineId.ToString()), Source) || Source.IsEmpty())
		{
			OutProblems.Add(FString::Printf(TEXT("%s: no text in %s"), *LineId.ToString(), *TableId.ToString()));
		}
	}
	for (const FString& Problem : OutProblems)
	{
		UE_LOG(LogVarrum, Warning, TEXT("Dialogue check: %s"), *Problem);
	}
	UE_LOG(LogVarrum, Log, TEXT("Dialogue check: %d lines, %d problems"), LineIndex.Num(), OutProblems.Num());
	return OutProblems.Num();
}

// =====================================================================================================================
// Conversation
// =====================================================================================================================

bool UVarrumDialogueSubsystem::StartConversation(FName LineId)
{
	FVarrumConversationOptions Options;
	Options.bBlockGameplayInput = UVarrumGameSettings::Get()->bBlockGameplayInputDuringDialogue;
	return StartConversationWithOptions(LineId, Options);
}

bool UVarrumDialogueSubsystem::StartConversationWithOptions(FName LineId, const FVarrumConversationOptions& Options)
{
	if (bActive)
	{
		UE_LOG(LogVarrum, Warning, TEXT("StartConversation(%s) ignored: %s is still running"), *LineId.ToString(), *CurrentLine.LineId.ToString());
		return false;
	}
	if (!FindLine(LineId))
	{
		UE_LOG(LogVarrum, Warning, TEXT("StartConversation: unknown line %s"), *LineId.ToString());
		return false;
	}

	bActive = true;
	bSkipping = false;
	ConversationStartLine = LineId;
	ActiveOptions = Options;
	CurrentLine = FVarrumDisplayedLine();
	UE_LOG(LogVarrum, Log, TEXT("Conversation started at %s"), *LineId.ToString());

	BeginPresentation();
	OnConversationStarted.Broadcast(LineId);
	GoToLine(LineId);
	return true;
}

bool UVarrumDialogueSubsystem::PlayBark(FName LineId)
{
	FVarrumConversationOptions Options;
	Options.bBlockGameplayInput = false;
	Options.bShowWidget = true;
	Options.bForceAutoAdvance = true;
	return StartConversationWithOptions(LineId, Options);
}

FName UVarrumDialogueSubsystem::GetConversationDoneFlag(FName StartLineId)
{
	return StartLineId.IsNone() ? NAME_None : FName(*FString::Printf(TEXT("Q_%s_Done"), *StartLineId.ToString()));
}

void UVarrumDialogueSubsystem::GoToLine(FName LineId)
{
	if (UWorld* World = GetGameWorld())
	{
		World->GetTimerManager().ClearTimer(AutoTimer);
	}
	StopVoice();

	UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>();
	int32 Guard = 0;
	while (bActive && !LineId.IsNone() && Guard++ < 1024)
	{
		const FVarrumDialogueLine* Line = FindLine(LineId);
		if (!Line)
		{
			UE_LOG(LogVarrum, Warning, TEXT("Dialogue: line %s does not exist; ending conversation"), *LineId.ToString());
			break;
		}
		if (Flags && !Flags->EvaluateRequirement(Line->RequireFlag))
		{
			LineId = Line->Next; // RequireFlag not met: skip this line
			continue;
		}
		if (bSkipping && !Line->HasChoices())
		{
			if (Flags)
			{
				Flags->SetFlagsFromString(Line->SetFlag);
			}
			if (!Line->Camera.IsNone())
			{
				OnCameraCue.Broadcast(Line->Camera, Line->SceneId, LineId);
			}
			LineId = Line->Next;
			continue;
		}
		ShowLine(LineId, *Line);
		return;
	}
	if (Guard >= 1024)
	{
		UE_LOG(LogVarrum, Error, TEXT("Dialogue: Next loop detected near %s"), *LineId.ToString());
	}
	FinishConversation(bSkipping);
}

void UVarrumDialogueSubsystem::ShowLine(FName LineId, const FVarrumDialogueLine& Line)
{
	bSkipping = false;
	CurrentLine = BuildDisplayedLine(LineId);

	UWorld* World = GetGameWorld();
	LineShownTime = World ? World->GetRealTimeSeconds() : 0.0;

	// Voice-over.
	if (CurrentLine.bHasVoice && World)
	{
		if (USoundBase* Voice = Line.AudioAsset.Get())
		{
			VoiceComponent = UGameplayStatics::SpawnSound2D(World, Voice);
		}
	}
	// Short non-verbal sound from the speaker's set.
	if (Line.NonVerbal != EVarrumNonVerbal::None && World)
	{
		if (const FVarrumSpeakerRow* Speaker = FindSpeaker(Line.Speaker))
		{
			if (const TSoftObjectPtr<USoundBase>* SoundRef = Speaker->NonVerbalSounds.Find(Line.NonVerbal))
			{
				if (USoundBase* Sound = SoundRef->LoadSynchronous())
				{
					UGameplayStatics::PlaySound2D(World, Sound, UVarrumGameSettings::Get()->NonVerbalVolume);
				}
			}
		}
	}
	// Scene camera.
	if (!Line.Camera.IsNone())
	{
		OnCameraCue.Broadcast(Line.Camera, Line.SceneId, LineId);
	}

	if (Widget)
	{
		Widget->ShowLine(CurrentLine);
	}
	OnLineShown.Broadcast(CurrentLine);

	if (CurrentLine.Choices.Num() > 0)
	{
		if (APlayerController* PC = InputOwner.Get())
		{
			if (Widget)
			{
				FInputModeGameAndUI Mode;
				if (UWidget* Focus = Widget->GetChoiceFocusTarget())
				{
					Mode.SetWidgetToFocus(Focus->TakeWidget());
				}
				Mode.SetHideCursorDuringCapture(false);
				PC->SetInputMode(Mode);
				PC->SetShowMouseCursor(true);
				bChangedInputMode = true;
			}
		}
		OnChoicesShown.Broadcast(CurrentLine, CurrentLine.Choices);
	}

	// Set flags after the line is on screen, so listeners see the line first.
	if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Flags->SetFlagsFromString(Line.SetFlag);
	}

	if (bActive && CurrentLine.LineId == LineId)
	{
		ScheduleAutoAdvance();
	}
}

void UVarrumDialogueSubsystem::Advance()
{
	if (!bActive || IsWaitingForChoice())
	{
		return;
	}
	const UWorld* World = GetGameWorld();
	if (World && World->GetRealTimeSeconds() - LineShownTime < UVarrumGameSettings::Get()->AdvanceInputLockSeconds)
	{
		return;
	}
	if (Widget && Widget->TryConsumeAdvance())
	{
		return; // e.g. the widget finished a text reveal instead
	}
	const FVarrumDialogueLine* Line = FindLine(CurrentLine.LineId);
	GoToLine(Line ? Line->Next : NAME_None);
}

void UVarrumDialogueSubsystem::SelectChoice(int32 ChoiceIndex)
{
	if (!IsWaitingForChoice() || !CurrentLine.Choices.IsValidIndex(ChoiceIndex))
	{
		return;
	}
	const FName ChoiceId = CurrentLine.Choices[ChoiceIndex].LineId;
	UE_LOG(LogVarrum, Log, TEXT("Dialogue: chose %s"), *ChoiceId.ToString());

	if (bChangedInputMode)
	{
		if (APlayerController* PC = InputOwner.Get())
		{
			PC->SetInputMode(FInputModeGameOnly());
			PC->SetShowMouseCursor(false);
		}
		bChangedInputMode = false;
	}

	const FVarrumDialogueLine* ChoiceLine = FindLine(ChoiceId);
	if (!ChoiceLine)
	{
		FinishConversation(false);
		return;
	}
	if (UVarrumGameSettings::Get()->bShowChosenChoiceAsLine)
	{
		StopVoice();
		ShowLine(ChoiceId, *ChoiceLine); // shows it and sets its flags
		return;
	}
	if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Flags->SetFlagsFromString(ChoiceLine->SetFlag);
	}
	if (!ChoiceLine->Camera.IsNone())
	{
		OnCameraCue.Broadcast(ChoiceLine->Camera, ChoiceLine->SceneId, ChoiceId);
	}
	GoToLine(ChoiceLine->Next);
}

void UVarrumDialogueSubsystem::SkipConversation()
{
	if (!bActive || IsWaitingForChoice())
	{
		return;
	}
	const FVarrumDialogueLine* Line = FindLine(CurrentLine.LineId);
	bSkipping = true;
	GoToLine(Line ? Line->Next : NAME_None);
}

void UVarrumDialogueSubsystem::EndConversation()
{
	FinishConversation(false, /*bCompleted=*/false);
}

void UVarrumDialogueSubsystem::FinishConversation(bool bSkipped, bool bCompleted)
{
	if (!bActive)
	{
		return;
	}
	const FName LastLine = CurrentLine.LineId;
	const FName StartLine = ConversationStartLine;
	ConversationStartLine = NAME_None;
	bActive = false;
	bSkipping = false;
	if (UWorld* World = GetGameWorld())
	{
		World->GetTimerManager().ClearTimer(AutoTimer);
	}
	StopVoice();
	EndPresentation();
	CurrentLine = FVarrumDisplayedLine();

	UE_LOG(LogVarrum, Log, TEXT("Conversation ended after %s%s"), *LastLine.ToString(), bSkipped ? TEXT(" (skipped)") : TEXT(""));
	OnConversationEnded.Broadcast(LastLine, bSkipped);
	OnConversationEndedNative.Broadcast();

	// Done flag last: a quest step waiting on it may start the next conversation right away,
	// and listeners must have seen this one end first.
	if (bCompleted)
	{
		if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
		{
			Flags->SetFlag(GetConversationDoneFlag(StartLine));
		}
	}
}

void UVarrumDialogueSubsystem::SetAutoAdvance(bool bEnabled)
{
	bAutoAdvance = bEnabled;
	if (bActive)
	{
		ScheduleAutoAdvance();
	}
}

void UVarrumDialogueSubsystem::SetAutoPlay(bool bEnabled)
{
	CVarVarrumDialogueAutoPlay->Set(bEnabled ? 1 : 0, ECVF_SetByCode);
	if (bActive)
	{
		ScheduleAutoAdvance();
	}
}

bool UVarrumDialogueSubsystem::IsAutoPlay() const
{
	return CVarVarrumDialogueAutoPlay.GetValueOnGameThread() != 0;
}

void UVarrumDialogueSubsystem::ScheduleAutoAdvance()
{
	UWorld* World = GetGameWorld();
	if (!World || !bActive)
	{
		return;
	}
	FTimerManager& Timers = World->GetTimerManager();
	Timers.ClearTimer(AutoTimer);

	float Delay = -1.f;
	if (IsAutoPlay())
	{
		Delay = UVarrumGameSettings::Get()->AutoPlaySecondsPerLine;
	}
	else if ((bAutoAdvance || ActiveOptions.bForceAutoAdvance) && CurrentLine.Choices.Num() == 0)
	{
		Delay = CurrentLine.DisplaySeconds;
	}
	if (Delay >= 0.f)
	{
		Timers.SetTimer(AutoTimer, FTimerDelegate::CreateUObject(this, &UVarrumDialogueSubsystem::HandleAutoTimer), FMath::Max(Delay, 0.01f), false);
	}
}

void UVarrumDialogueSubsystem::HandleAutoTimer()
{
	if (!bActive)
	{
		return;
	}
	if (IsWaitingForChoice())
	{
		if (IsAutoPlay())
		{
			SelectChoice(0);
		}
		return;
	}
	const FVarrumDialogueLine* Line = FindLine(CurrentLine.LineId);
	GoToLine(Line ? Line->Next : NAME_None);
}

void UVarrumDialogueSubsystem::StopVoice()
{
	if (VoiceComponent)
	{
		if (IsValid(VoiceComponent))
		{
			VoiceComponent->Stop();
		}
		VoiceComponent = nullptr;
	}
}

// =====================================================================================================================
// Prompts
// =====================================================================================================================

void UVarrumDialogueSubsystem::ShowPrompt(FName LineId)
{
	const FVarrumDialogueLine* Line = FindLine(LineId);
	if (!Line)
	{
		UE_LOG(LogVarrum, Warning, TEXT("ShowPrompt: unknown line %s"), *LineId.ToString());
		return;
	}
	CurrentPromptId = LineId;
	OnPromptChanged.Broadcast(LineId, FormatInputTokens(GetLineText(LineId)));
	if (UVarrumStoryFlagsSubsystem* Flags = GetGameInstance()->GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Flags->SetFlagsFromString(Line->SetFlag);
	}
}

void UVarrumDialogueSubsystem::HidePrompt()
{
	if (CurrentPromptId.IsNone())
	{
		return;
	}
	CurrentPromptId = NAME_None;
	OnPromptChanged.Broadcast(NAME_None, FText::GetEmpty());
}

FText UVarrumDialogueSubsystem::FormatInputTokens(const FText& InText) const
{
	TArray<FString> Tokens;
	FText::GetFormatPatternParameters(FTextFormat(InText), Tokens);
	if (Tokens.Num() == 0)
	{
		return InText;
	}
	const UVarrumGameSettings* Settings = UVarrumGameSettings::Get();
	const TMap<FString, FKey>& Preferred = bPreferGamepadGlyphs ? Settings->InputTokenKeysGamepad : Settings->InputTokenKeysKeyboard;
	const TMap<FString, FKey>& Other = bPreferGamepadGlyphs ? Settings->InputTokenKeysKeyboard : Settings->InputTokenKeysGamepad;

	FFormatNamedArguments Args;
	for (const FString& Token : Tokens)
	{
		const FKey* Key = Preferred.Find(Token);
		if (!Key)
		{
			Key = Other.Find(Token);
		}
		// Fallback (debug only, until the input glyph map is filled): the token name itself.
		Args.Add(Token, Key ? Key->GetDisplayName() : FText::AsCultureInvariant(Token));
	}
	return FText::Format(FTextFormat(InText), Args);
}

// =====================================================================================================================
// Presentation and input
// =====================================================================================================================

UWorld* UVarrumDialogueSubsystem::GetGameWorld() const
{
	return GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
}

APlayerController* UVarrumDialogueSubsystem::GetPlayerController() const
{
	UWorld* World = GetGameWorld();
	return World ? GetGameInstance()->GetFirstLocalPlayerController(World) : nullptr;
}

void UVarrumDialogueSubsystem::BeginPresentation()
{
	APlayerController* PC = GetPlayerController();
	if (!PC)
	{
		UE_LOG(LogVarrum, Warning, TEXT("Dialogue: no local player controller; running without widget or input"));
		return;
	}
	InputOwner = PC;

	if (ActiveOptions.bShowWidget)
	{
		const UVarrumGameSettings* Settings = UVarrumGameSettings::Get();
		TSubclassOf<UVarrumDialogueWidget> WidgetClass = Settings->DialogueWidgetClass.LoadSynchronous();
		if (!WidgetClass)
		{
			UE_LOG(LogVarrum, Warning, TEXT("Dialogue widget class %s not found; using the plain built-in bubble"), *Settings->DialogueWidgetClass.ToString());
			WidgetClass = UVarrumDialogueWidget::StaticClass();
		}
		Widget = CreateWidget<UVarrumDialogueWidget>(PC, WidgetClass);
		if (Widget)
		{
			Widget->InitializeForDialogue(this);
			Widget->AddToViewport(50);
		}
	}

	BindDialogueInput(PC);
}

void UVarrumDialogueSubsystem::EndPresentation()
{
	if (Widget)
	{
		Widget->OnDialogueClosing();
		Widget->RemoveFromParent();
		Widget = nullptr;
	}
	if (bChangedInputMode)
	{
		if (APlayerController* PC = InputOwner.Get())
		{
			PC->SetInputMode(FInputModeGameOnly());
			PC->SetShowMouseCursor(false);
		}
		bChangedInputMode = false;
	}
	UnbindDialogueInput();
	InputOwner = nullptr;
}

void UVarrumDialogueSubsystem::BindDialogueInput(APlayerController* PC)
{
	const UVarrumGameSettings* Settings = UVarrumGameSettings::Get();

	// Use the configured assets, or build a context at runtime from the configured keys.
	if (!ActiveMappingContext)
	{
		ActiveMappingContext = Settings->DialogueMappingContext.LoadSynchronous();
		AdvanceAction = Settings->DialogueAdvanceAction.LoadSynchronous();
		SkipAction = Settings->DialogueSkipAction.LoadSynchronous();
		if (!ActiveMappingContext || !AdvanceAction)
		{
			ActiveMappingContext = NewObject<UInputMappingContext>(this, TEXT("IMC_Dialogue_Runtime"));
			AdvanceAction = NewObject<UInputAction>(this, TEXT("IA_DialogueAdvance_Runtime"));
			SkipAction = NewObject<UInputAction>(this, TEXT("IA_DialogueSkip_Runtime"));
			for (const FKey& Key : Settings->DialogueAdvanceKeys)
			{
				ActiveMappingContext->MapKey(AdvanceAction, Key);
			}
			for (const FKey& Key : Settings->DialogueSkipKeys)
			{
				ActiveMappingContext->MapKey(SkipAction, Key);
			}
		}
	}

	if (ULocalPlayer* LocalPlayer = PC->GetLocalPlayer())
	{
		if (UEnhancedInputLocalPlayerSubsystem* EnhancedInput = LocalPlayer->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
		{
			EnhancedInput->AddMappingContext(ActiveMappingContext, Settings->DialogueInputPriority);
		}
	}

	DialogueInputComponent = NewObject<UEnhancedInputComponent>(PC, TEXT("VarrumDialogueInput"));
	DialogueInputComponent->Priority = Settings->DialogueInputPriority;
	// Blocks gameplay bindings below it on the input stack (movement, attacks, camera, pause).
	DialogueInputComponent->bBlockInput = ActiveOptions.bBlockGameplayInput;
	if (AdvanceAction)
	{
		DialogueInputComponent->BindAction(AdvanceAction, ETriggerEvent::Started, this, &UVarrumDialogueSubsystem::HandleAdvanceAction);
	}
	if (SkipAction)
	{
		DialogueInputComponent->BindAction(SkipAction, ETriggerEvent::Started, this, &UVarrumDialogueSubsystem::HandleSkipAction);
	}
	PC->PushInputComponent(DialogueInputComponent);

	if (ActiveOptions.bBlockGameplayInput)
	{
		PC->SetIgnoreMoveInput(true);
		PC->SetIgnoreLookInput(true);
	}
}

void UVarrumDialogueSubsystem::UnbindDialogueInput()
{
	APlayerController* PC = InputOwner.Get();
	if (PC)
	{
		if (DialogueInputComponent)
		{
			PC->PopInputComponent(DialogueInputComponent);
		}
		if (ActiveMappingContext)
		{
			if (ULocalPlayer* LocalPlayer = PC->GetLocalPlayer())
			{
				if (UEnhancedInputLocalPlayerSubsystem* EnhancedInput = LocalPlayer->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
				{
					EnhancedInput->RemoveMappingContext(ActiveMappingContext);
				}
			}
		}
		if (ActiveOptions.bBlockGameplayInput && DialogueInputComponent)
		{
			PC->SetIgnoreMoveInput(false);
			PC->SetIgnoreLookInput(false);
		}
	}
	if (DialogueInputComponent)
	{
		DialogueInputComponent->ClearActionBindings();
		DialogueInputComponent = nullptr;
	}
}

void UVarrumDialogueSubsystem::HandleAdvanceAction(const FInputActionValue& Value)
{
	Advance();
}

void UVarrumDialogueSubsystem::HandleSkipAction(const FInputActionValue& Value)
{
	SkipConversation();
}

void UVarrumDialogueSubsystem::HandleWorldCleanup(UWorld* World, bool bSessionEnded, bool bCleanupResources)
{
	if (bActive && World && World == GetGameWorld())
	{
		FinishConversation(false, /*bCompleted=*/false);
	}
	if (World && World == GetGameWorld())
	{
		HidePrompt();
	}
}
