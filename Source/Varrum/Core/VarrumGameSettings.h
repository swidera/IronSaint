// Varrum: The Iron Saint - project settings (Project Settings > Game > Varrum). Stored in Config/DefaultGame.ini.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DeveloperSettings.h"
#include "Engine/EngineTypes.h"
#include "InputCoreTypes.h"
#include "UObject/SoftObjectPtr.h"
#include "Core/VarrumDifficulty.h"
#include "Narrative/VarrumDialogueTypes.h"
#include "VarrumGameSettings.generated.h"

class UDataTable;
class UVarrumDialogueWidget;
class UVarrumDialogueChoiceWidget;
class UVarrumFeedbackNoteWidget;
class UVarrumQuestDataAsset;
class UInputMappingContext;
class UInputAction;

/**
 * All tunables for the core framework and W4 dialogue. Data, not code: change values in the editor or DefaultGame.ini.
 * Section: [/Script/Varrum.VarrumGameSettings]
 */
UCLASS(Config = Game, DefaultConfig, meta = (DisplayName = "Varrum"))
class VARRUM_API UVarrumGameSettings : public UDeveloperSettings
{
	GENERATED_BODY()

public:
	UVarrumGameSettings();

	static const UVarrumGameSettings* Get() { return GetDefault<UVarrumGameSettings>(); }

	virtual FName GetCategoryName() const override { return TEXT("Game"); }

	// ---------------- Difficulty ----------------

	/** Difficulty for a new game until the player picks one. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Difficulty")
	EVarrumDifficulty DefaultDifficulty = EVarrumDifficulty::Normal;

	// ---------------- Dialogue: data ----------------

	/** Explicitly registered dialogue tables. Optional when auto-discovery is on. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Data")
	TArray<FVarrumDialogueTableEntry> DialogueTables;

	/** Also register every DataTable with row struct FVarrumDialogueLine found under DialogueTableFolder. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Data")
	bool bAutoDiscoverDialogueTables = true;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Data", meta = (ContentDir, LongPackageName))
	FDirectoryPath DialogueTableFolder;

	/** Where string tables live. DT_Dialogue_P1 uses ST_Dialogue_P1 from this folder unless the entry names one. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Data", meta = (ContentDir, LongPackageName))
	FDirectoryPath StringTableFolder;

	/** Speaker table (row struct FVarrumSpeakerRow), row name = speaker ID. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Data", meta = (RequiredAssetDataTags = "RowStructure=/Script/Varrum.VarrumSpeakerRow"))
	TSoftObjectPtr<UDataTable> SpeakerTable;

	/** String table holding speaker display names (keys = FVarrumSpeakerRow::DisplayNameKey). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Data", meta = (AllowedClasses = "/Script/Engine.StringTable"))
	FSoftObjectPath SpeakerStringTable;

	// ---------------- Dialogue: presentation ----------------

	/** Bubble widget (a WBP subclass of UVarrumDialogueWidget). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation")
	TSoftClassPtr<UVarrumDialogueWidget> DialogueWidgetClass;

	/** One choice button (a WBP subclass of UVarrumDialogueChoiceWidget). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation")
	TSoftClassPtr<UVarrumDialogueChoiceWidget> ChoiceWidgetClass;

	/**
	 * Line text size in Slate font units at the 1080p reference (UMG DPI scaling handles 720p-4K).
	 * Slate renders fonts at 96 DPI, so 21 units = 28 px em height at 1080p (Hexwick-sized text).
	 */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation", meta = (ClampMin = "10", ClampMax = "64"))
	int32 DialogueFontSize = 21;

	/** Speaker name size, same units. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation", meta = (ClampMin = "10", ClampMax = "64"))
	int32 SpeakerNameFontSize = 18;

	/** Maximum bubble width at the 1080p reference, in slate units. Smaller than Hexwick's; ~3 lines of ~55 characters. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation", meta = (ClampMin = "200"))
	float BubbleMaxWidth = 760.f;

	/** Portrait size in slate units at 1080p. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation", meta = (ClampMin = "32"))
	float PortraitSize = 160.f;

	/**
	 * After the player picks a choice, show the chosen line as a spoken line before following its Next.
	 * Off: the choice text was already read on the button, so go straight to the reply. Turn on once VO exists.
	 */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation")
	bool bShowChosenChoiceAsLine = false;

	/** Prompt tokens such as {Move} or {Light} in TUTORIAL lines resolve to these keys' display names. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation")
	TMap<FString, FKey> InputTokenKeysGamepad;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation")
	TMap<FString, FKey> InputTokenKeysKeyboard;

	/** Volume multiplier for non-verbal sounds. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Presentation", meta = (ClampMin = "0"))
	float NonVerbalVolume = 1.f;

	// ---------------- Dialogue: timing (auto-advance) ----------------

	/** Auto-advance starts enabled for new sessions (the player can toggle it). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Timing")
	bool bAutoAdvanceByDefault = false;

	/** Text-only lines: seconds = Base + Characters * PerCharacter, clamped to [Min, Max]. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Timing", meta = (ClampMin = "0"))
	float TextTimingBaseSeconds = 1.2f;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Timing", meta = (ClampMin = "0"))
	float TextTimingSecondsPerCharacter = 0.045f;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Timing", meta = (ClampMin = "0"))
	float TextTimingMinSeconds = 1.8f;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Timing", meta = (ClampMin = "0"))
	float TextTimingMaxSeconds = 9.f;

	/** Voiced lines: seconds = voice duration + this tail. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Timing", meta = (ClampMin = "0"))
	float VoiceTailSeconds = 0.35f;

	/** Ignore advance presses for this long after a line appears (prevents skipping by a held button). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Timing", meta = (ClampMin = "0"))
	float AdvanceInputLockSeconds = 0.2f;

	/** Seconds per line in unattended autoplay (W9 automated run, cvar varrum.Dialogue.AutoPlay). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Timing", meta = (ClampMin = "0"))
	float AutoPlaySecondsPerLine = 0.25f;

	// ---------------- Dialogue: input ----------------

	/** Block gameplay input (move, attack, camera) while a conversation runs. Per-conversation override exists. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Input")
	bool bBlockGameplayInputDuringDialogue = true;

	/** Optional assets. When unset, the dialogue subsystem builds an input context at runtime from the keys below. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Input")
	TSoftObjectPtr<UInputMappingContext> DialogueMappingContext;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Input")
	TSoftObjectPtr<UInputAction> DialogueAdvanceAction;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Input")
	TSoftObjectPtr<UInputAction> DialogueSkipAction;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Input")
	TArray<FKey> DialogueAdvanceKeys;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Input")
	TArray<FKey> DialogueSkipKeys;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Dialogue|Input")
	int32 DialogueInputPriority = 100;

	// ---------------- Quests ----------------

	/** Quest assets registered explicitly (optional when auto-discovery is on). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Quests")
	TArray<TSoftObjectPtr<UVarrumQuestDataAsset>> QuestAssets;

	/** Also register every UVarrumQuestDataAsset under QuestFolder. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Quests")
	bool bAutoDiscoverQuests = true;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Quests", meta = (ContentDir, LongPackageName))
	FDirectoryPath QuestFolder;

	// ---------------- Checkpoints ----------------

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Checkpoints")
	FString CheckpointSlotName = TEXT("Varrum_Checkpoint");

	// ---------------- Feedback key (W9) ----------------

	/** Keys that open the feedback capture. Enhanced Input context is built at runtime from these unless assets are set. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	TArray<FKey> FeedbackKeys;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	TSoftObjectPtr<UInputMappingContext> FeedbackMappingContext;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	TSoftObjectPtr<UInputAction> FeedbackAction;

	/** Note box widget. When unset, a plain built-in note box is used. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	TSoftClassPtr<UVarrumFeedbackNoteWidget> FeedbackNoteWidgetClass;

	/** Folder under Saved/ for feedback.jsonl and screenshots. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	FString FeedbackFolderName = TEXT("Feedback");

	/** Include the dialogue bubble and HUD in the screenshot. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	bool bFeedbackScreenshotShowsUI = true;

	/** Pause the game while the note is typed. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	bool bPauseWhileTypingFeedback = true;

	/** Feedback key works in shipping builds too (playtest builds are Development; keep true for now). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	bool bFeedbackEnabled = true;
};
