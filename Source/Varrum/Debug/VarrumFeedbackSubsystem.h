// Varrum: The Iron Saint - the feedback key (W9). Stays in every build.
// One press: screenshot + player position + level + active quest step + dialogue line + flags + a typed note,
// appended as one JSON object per line to Saved/Feedback/feedback.jsonl, next to the screenshot.
// Agents read that file directly. Console: "Varrum.Feedback <note>" captures without the note box.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Dom/JsonObject.h"
#include "VarrumFeedbackSubsystem.generated.h"

class APlayerController;
class UEnhancedInputComponent;
class UInputMappingContext;
class UInputAction;
class UVarrumFeedbackNoteWidget;
struct FInputActionValue;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnVarrumFeedbackSaved, const FString&, ScreenshotFile, const FString&, Note);

UCLASS()
class VARRUM_API UVarrumFeedbackSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVarrumFeedbackSubsystem* Get(const UObject* WorldContextObject);

	virtual void Deinitialize() override;

	/** Hooks the feedback key for this local player (AVarrumGameMode calls this on login). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Feedback")
	void BindToPlayer(APlayerController* PlayerController);

	/** Same as pressing the feedback key: screenshot now, then ask for a note. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Feedback")
	void BeginCapture();

	/** Screenshot + entry with the given note, no note box (console / automation). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Feedback")
	void CaptureWithNote(const FString& Note);

	/** Called by the note widget. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Feedback")
	void SubmitNote(const FString& Note);

	/** Called by the note widget (Escape): the entry is still written, with an empty note, so nothing is lost. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Feedback")
	void CancelNote();

	UFUNCTION(BlueprintPure, Category = "Varrum|Feedback")
	bool IsCapturing() const { return PendingEntry.IsValid(); }

	/** Absolute path of feedback.jsonl. */
	UFUNCTION(BlueprintPure, Category = "Varrum|Feedback")
	static FString GetFeedbackFilePath();

	UFUNCTION(BlueprintPure, Category = "Varrum|Feedback")
	static FString GetFeedbackDirectory();

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Feedback")
	FOnVarrumFeedbackSaved OnFeedbackSaved;

private:
	/** Takes the screenshot and gathers game state into PendingEntry. */
	bool StartEntry();
	void OpenNoteWidget();
	void CloseNoteWidget();
	void WriteEntry(const FString& Note);
	void HandleFeedbackAction(const FInputActionValue& Value);

	TSharedPtr<FJsonObject> PendingEntry;
	FString PendingScreenshotFile;
	int32 EntriesThisSession = 0;
	bool bPausedGame = false;

	UPROPERTY(Transient)
	TObjectPtr<UVarrumFeedbackNoteWidget> NoteWidget;

	UPROPERTY(Transient)
	TObjectPtr<UInputMappingContext> MappingContext;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> FeedbackAction;

	UPROPERTY(Transient)
	TObjectPtr<UEnhancedInputComponent> InputComponent;

	TWeakObjectPtr<APlayerController> BoundPlayer;
};
