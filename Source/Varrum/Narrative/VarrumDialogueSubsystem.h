// Varrum: The Iron Saint - dialogue runtime (W4).
// Starts a conversation by line ID, walks Next / Choices from the registered FVarrumDialogueLine tables,
// honors RequireFlag / SetFlag, plays voice and non-verbal sounds, and broadcasts events for the bubble widget,
// level scripting (camera cues) and the HUD (prompt lines).
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "TimerManager.h"
#include "Narrative/VarrumDialogueTypes.h"
#include "VarrumDialogueSubsystem.generated.h"

class UDataTable;
class UAudioComponent;
class UVarrumDialogueWidget;
class UEnhancedInputComponent;
class UInputMappingContext;
class UInputAction;
class APlayerController;
class UWorld;
struct FInputActionValue;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnVarrumConversationStarted, FName, StartLineId);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnVarrumDialogueLineShown, const FVarrumDisplayedLine&, Line);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnVarrumDialogueChoicesShown, const FVarrumDisplayedLine&, Line, const TArray<FVarrumDialogueChoice>&, Choices);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnVarrumConversationEnded, FName, LastLineId, bool, bSkipped);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FOnVarrumCameraCue, FName, CueName, FName, SceneId, FName, LineId);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnVarrumPromptChanged, FName, LineId, const FText&, Text);
DECLARE_MULTICAST_DELEGATE(FOnVarrumConversationEndedNative);

/** Per-conversation options. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumConversationOptions
{
	GENERATED_BODY()

	/** Block gameplay input (movement, attacks, camera) during the conversation. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	bool bBlockGameplayInput = true;

	/** Create the bubble widget. Off for barks shown by another UI. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	bool bShowWidget = true;

	/** Force auto-advance for this conversation (barks, crowd chants during play). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	bool bForceAutoAdvance = false;
};

UCLASS()
class VARRUM_API UVarrumDialogueSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVarrumDialogueSubsystem* Get(const UObject* WorldContextObject);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	// ---------------- Data ----------------

	/** Adds a dialogue table. StringTableId empty = derive ST_ from the DT_ name by convention. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void RegisterDialogueTable(UDataTable* Table, FSoftObjectPath StringTable);

	/** Line data by ID, or null. Registered tables are loaded on first use. */
	const FVarrumDialogueLine* FindLine(FName LineId) const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	bool GetLine(FName LineId, FVarrumDialogueLine& OutLine) const;

	/** Player-facing text of a line, from its string table. */
	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	FText GetLineText(FName LineId) const;

	/** Builds everything the bubble needs for a line (text, speaker name, portrait, timing). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	FVarrumDisplayedLine BuildDisplayedLine(FName LineId) const;

	/** Checks every registered line: broken Next/Choices links, unknown speakers, missing text. Returns problem count. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	int32 ValidateAllLines(TArray<FString>& OutProblems) const;

	/** All registered line IDs (sorted). */
	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	TArray<FName> GetAllLineIds() const;

	// ---------------- Conversation ----------------

	/** Starts at LineId with default options. False if a conversation is running or the line is unknown. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	bool StartConversation(FName LineId);

	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	bool StartConversationWithOptions(FName LineId, const FVarrumConversationOptions& Options);

	/**
	 * A BARK: a short line during play. Shows the bubble, auto-advances, never blocks gameplay input.
	 * Ignored (returns false) while another conversation runs.
	 */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	bool PlayBark(FName LineId);

	/**
	 * Flag set when a conversation that started at StartLineId finishes (ended or skipped, not aborted):
	 * Q_<StartLineId>_Done, e.g. Q_P1_S02_540_Done. Quest steps use it as a completion flag.
	 */
	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	static FName GetConversationDoneFlag(FName StartLineId);

	/** Advance input: next line (ignored while choices are up or during the short input lock). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void Advance();

	/** Picks a choice by FVarrumDialogueChoice::Index. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void SelectChoice(int32 ChoiceIndex);

	/**
	 * Skips ahead: applies the SetFlags of every line on the Next path without showing them,
	 * and stops at the next choice (the player must still choose) or the end.
	 */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void SkipConversation();

	/** Ends at once (no further flags). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void EndConversation();

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	bool IsConversationActive() const { return bActive; }

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	bool IsWaitingForChoice() const { return bActive && CurrentLine.Choices.Num() > 0; }

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	FVarrumDisplayedLine GetCurrentLine() const { return CurrentLine; }

	/** Optional auto-advance mode (player setting). Voiced lines advance after the voice, others by text length. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void SetAutoAdvance(bool bEnabled);

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	bool IsAutoAdvance() const { return bAutoAdvance; }

	/** Unattended mode for the automated run: every line auto-advances fast and the first choice is picked. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void SetAutoPlay(bool bEnabled);

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	bool IsAutoPlay() const;

	// ---------------- Prompts (TUTORIAL lines) ----------------

	/** Shows a single line as a HUD prompt (not a conversation). Text has {Token}s replaced by input names. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void ShowPrompt(FName LineId);

	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void HidePrompt();

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	FName GetCurrentPrompt() const { return CurrentPromptId; }

	/** Gamepad or keyboard names for {Token}s. The HUD/controller sets this when the last-used device changes. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void SetPreferGamepadGlyphs(bool bGamepad) { bPreferGamepadGlyphs = bGamepad; }

	/** Replaces {Token}s with input names from the settings maps. */
	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	FText FormatInputTokens(const FText& InText) const;

	// ---------------- Events ----------------

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Dialogue")
	FOnVarrumConversationStarted OnConversationStarted;

	/** Every shown line (also lines that carry choices). */
	UPROPERTY(BlueprintAssignable, Category = "Varrum|Dialogue")
	FOnVarrumDialogueLineShown OnLineShown;

	/** After OnLineShown when the line offers choices. */
	UPROPERTY(BlueprintAssignable, Category = "Varrum|Dialogue")
	FOnVarrumDialogueChoicesShown OnChoicesShown;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Dialogue")
	FOnVarrumConversationEnded OnConversationEnded;

	/** Scene camera hook: level scripting or AVarrumSceneDirector cuts cameras by cue name. */
	UPROPERTY(BlueprintAssignable, Category = "Varrum|Dialogue")
	FOnVarrumCameraCue OnCameraCue;

	/** Prompt line shown (LineId set) or hidden (LineId None). */
	UPROPERTY(BlueprintAssignable, Category = "Varrum|Dialogue")
	FOnVarrumPromptChanged OnPromptChanged;

	FOnVarrumConversationEndedNative OnConversationEndedNative;

private:
	/** Loads registered/discovered tables on first use (const lookups call this through a const_cast). */
	void EnsureTablesLoaded();
	void DiscoverTables();
	void AddTableInternal(UDataTable* Table, const FSoftObjectPath& StringTable);
	int32 FindTableIndex(FName LineId) const;
	FName GetStringTableIdForLine(FName LineId) const;
	const FVarrumSpeakerRow* FindSpeaker(FName SpeakerId) const;

	/** Shows LineId, or the first line on its Next path whose RequireFlag holds; ends when none. */
	void GoToLine(FName LineId);
	void ShowLine(FName LineId, const FVarrumDialogueLine& Line);
	/** bCompleted: reached the end normally or by skip (sets the done flag); false when aborted. */
	void FinishConversation(bool bSkipped, bool bCompleted = true);
	void ScheduleAutoAdvance();
	void HandleAutoTimer();
	void StopVoice();

	UWorld* GetGameWorld() const;
	APlayerController* GetPlayerController() const;
	void BeginPresentation();
	void EndPresentation();
	void BindDialogueInput(APlayerController* PC);
	void UnbindDialogueInput();
	void HandleAdvanceAction(const FInputActionValue& Value);
	void HandleSkipAction(const FInputActionValue& Value);
	void HandleWorldCleanup(UWorld* World, bool bSessionEnded, bool bCleanupResources);

	// Data, loaded lazily.
	UPROPERTY(Transient)
	TArray<TObjectPtr<UDataTable>> Tables;

	/** String table ID per entry of Tables. */
	TArray<FName> TableStringIds;

	/** Line ID -> index into Tables. */
	TMap<FName, int32> LineIndex;

	bool bTablesLoaded = false;

	UPROPERTY(Transient)
	TObjectPtr<UDataTable> SpeakerTable;

	// Conversation state.
	bool bActive = false;
	bool bSkipping = false;
	FName ConversationStartLine;
	FVarrumConversationOptions ActiveOptions;

	/** UPROPERTY so the loaded portrait stays referenced while shown. */
	UPROPERTY(Transient)
	FVarrumDisplayedLine CurrentLine;

	double LineShownTime = 0.0;
	bool bAutoAdvance = false;
	bool bPreferGamepadGlyphs = true;
	FName CurrentPromptId;
	FTimerHandle AutoTimer;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> VoiceComponent;

	UPROPERTY(Transient)
	TObjectPtr<UVarrumDialogueWidget> Widget;

	UPROPERTY(Transient)
	TObjectPtr<UEnhancedInputComponent> DialogueInputComponent;

	UPROPERTY(Transient)
	TObjectPtr<UInputMappingContext> ActiveMappingContext;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> AdvanceAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> SkipAction;

	TWeakObjectPtr<APlayerController> InputOwner;
	bool bChangedInputMode = false;

	FDelegateHandle WorldCleanupHandle;
};
