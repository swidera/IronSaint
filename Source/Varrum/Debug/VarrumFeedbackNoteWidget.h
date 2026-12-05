// Varrum: The Iron Saint - feedback note box (stub). A WBP may subclass it with widgets NoteBox (+ optional SubmitButton);
// used directly, it builds a plain box. Enter or Submit saves; Escape saves with an empty note.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Types/SlateEnums.h"
#include "VarrumFeedbackNoteWidget.generated.h"

class UEditableTextBox;
class UButton;
class UVarrumFeedbackSubsystem;

UCLASS(Blueprintable)
class VARRUM_API UVarrumFeedbackNoteWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void InitializeForFeedback(UVarrumFeedbackSubsystem* InSubsystem);

	/** Widget to focus when the box opens. */
	UWidget* GetFocusTarget() const;

	UFUNCTION(BlueprintCallable, Category = "Varrum|Feedback")
	void Submit();

	UFUNCTION(BlueprintCallable, Category = "Varrum|Feedback")
	void Cancel();

protected:
	virtual void NativeOnInitialized() override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	UFUNCTION()
	void HandleTextCommitted(const FText& Text, ETextCommit::Type CommitMethod);

	UFUNCTION()
	void HandleSubmitClicked();

	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Feedback", meta = (BindWidget))
	TObjectPtr<UEditableTextBox> NoteBox;

	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Feedback", meta = (BindWidgetOptional))
	TObjectPtr<UButton> SubmitButton;

	UPROPERTY(Transient)
	TWeakObjectPtr<UVarrumFeedbackSubsystem> Subsystem;

	bool bClosed = false;
};
