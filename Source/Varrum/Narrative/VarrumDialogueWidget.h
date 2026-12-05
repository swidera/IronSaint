// Varrum: The Iron Saint - dialogue bubble base class (W4).
// WBP_DialogueBubble subclasses this and must contain widgets named PortraitImage, SpeakerName, LineText, ChoicesBox.
// Hexwick-style: portrait + name + one to three short lines; bubble smaller than Hexwick's, text the same size.
// Sizes come from UVarrumGameSettings (1080p reference; UMG DPI scaling covers 720p-4K).
// If this C++ class is used directly (no WBP yet), it builds a plain fallback layout so the build still works.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Narrative/VarrumDialogueTypes.h"
#include "VarrumDialogueWidget.generated.h"

class UImage;
class UTextBlock;
class UPanelWidget;
class USizeBox;
class UBorder;
class UButton;
class UVarrumDialogueSubsystem;
class UVarrumDialogueChoiceWidget;

UCLASS(Blueprintable)
class VARRUM_API UVarrumDialogueWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Called by the dialogue subsystem right after creation. */
	void InitializeForDialogue(UVarrumDialogueSubsystem* InSubsystem);

	/** Shows a line: portrait for the emotion, speaker name, text, accent color and choices. */
	virtual void ShowLine(const FVarrumDisplayedLine& Line);

	/**
	 * Advance was pressed. Return true to consume it (e.g. finish a text reveal) instead of moving to the next line.
	 * Default: false.
	 */
	UFUNCTION(BlueprintNativeEvent, Category = "Varrum|Dialogue")
	bool TryConsumeAdvance();

	/** Widget that gets keyboard/gamepad focus when choices appear (first choice button). */
	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	UWidget* GetChoiceFocusTarget() const;

	/** For choice buttons and Blueprint: pick a choice. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void SelectChoice(int32 ChoiceIndex);

	/** For a clickable bubble or on-screen button. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Dialogue")
	void RequestAdvance();

	/** Blueprint hooks for animation and style (banner for CROWD, title card for NARRATOR, ...). */
	UFUNCTION(BlueprintImplementableEvent, Category = "Varrum|Dialogue")
	void OnLineShown(const FVarrumDisplayedLine& Line);

	UFUNCTION(BlueprintImplementableEvent, Category = "Varrum|Dialogue")
	void OnChoicesShown(const TArray<FVarrumDialogueChoice>& Choices);

	UFUNCTION(BlueprintImplementableEvent, Category = "Varrum|Dialogue")
	void OnDialogueClosing();

protected:
	virtual void NativeOnInitialized() override;

	/** Builds a plain layout when no designer tree exists (C++ class used directly). */
	void BuildFallbackTree();
	void ApplySizes();
	void RebuildChoices(const TArray<FVarrumDialogueChoice>& Choices);

	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidget))
	TObjectPtr<UImage> PortraitImage;

	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidget))
	TObjectPtr<UTextBlock> SpeakerName;

	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidget))
	TObjectPtr<UTextBlock> LineText;

	/** Choice buttons are added here (a vertical box). */
	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidget))
	TObjectPtr<UPanelWidget> ChoicesBox;

	/** Optional: limits bubble width (BubbleMaxWidth). */
	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidgetOptional))
	TObjectPtr<USizeBox> BubbleSizeBox;

	/** Optional: sized to PortraitSize. */
	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidgetOptional))
	TObjectPtr<USizeBox> PortraitSizeBox;

	/** Optional: tinted with the speaker's accent color (name plate or bubble rim). */
	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidgetOptional))
	TObjectPtr<UBorder> AccentBorder;

	/** Choice button class; empty = UVarrumGameSettings::ChoiceWidgetClass. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Varrum|Dialogue")
	TSubclassOf<UVarrumDialogueChoiceWidget> ChoiceWidgetClassOverride;

	UPROPERTY(Transient)
	TWeakObjectPtr<UVarrumDialogueSubsystem> Subsystem;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UVarrumDialogueChoiceWidget>> ChoiceWidgets;
};

/** One choice button. WBP_DialogueChoice subclasses this with widgets named ChoiceButton and ChoiceText. */
UCLASS(Blueprintable)
class VARRUM_API UVarrumDialogueChoiceWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetupChoice(UVarrumDialogueWidget* InOwner, const FVarrumDialogueChoice& InChoice, int32 FontSize);

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	FVarrumDialogueChoice GetChoice() const { return Choice; }

	UFUNCTION(BlueprintPure, Category = "Varrum|Dialogue")
	UButton* GetButton() const { return ChoiceButton; }

	UFUNCTION(BlueprintImplementableEvent, Category = "Varrum|Dialogue")
	void OnChoiceSetup(const FVarrumDialogueChoice& InChoice);

protected:
	virtual void NativeOnInitialized() override;

	UFUNCTION()
	void HandleClicked();

	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidget))
	TObjectPtr<UButton> ChoiceButton;

	UPROPERTY(BlueprintReadOnly, Category = "Varrum|Dialogue", meta = (BindWidget))
	TObjectPtr<UTextBlock> ChoiceText;

	UPROPERTY(Transient)
	TWeakObjectPtr<UVarrumDialogueWidget> Owner;

	UPROPERTY(Transient)
	FVarrumDialogueChoice Choice;
};
