// Varrum: The Iron Saint - feedback note box (stub).
#include "Debug/VarrumFeedbackNoteWidget.h"
#include "Debug/VarrumFeedbackSubsystem.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/Button.h"
#include "Components/EditableTextBox.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "InputCoreTypes.h"

void UVarrumFeedbackNoteWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();

	if (WidgetTree && !WidgetTree->RootWidget)
	{
		// Debug-only layout; the literal labels below are developer text, not player-facing.
		UOverlay* Root = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;

		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("Size"));
		Size->SetWidthOverride(900.f);
		if (UOverlaySlot* SizeSlot = Root->AddChildToOverlay(Size))
		{
			SizeSlot->SetHorizontalAlignment(HAlign_Center);
			SizeSlot->SetVerticalAlignment(VAlign_Center);
		}

		UBorder* Panel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Panel"));
		Panel->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, 0.85f));
		Panel->SetPadding(FMargin(24.f));
		Size->AddChild(Panel);

		UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Column"));
		Panel->AddChild(Column);

		UTextBlock* Title = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Title"));
		Title->SetText(FText::AsCultureInvariant(TEXT("FEEDBACK - screenshot taken. Type a note, Enter to save (Esc saves without a note).")));
		Title->SetAutoWrapText(true);
		if (UVerticalBoxSlot* TitleSlot = Column->AddChildToVerticalBox(Title))
		{
			TitleSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 12.f));
		}

		NoteBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass(), TEXT("NoteBox"));
		if (UVerticalBoxSlot* NoteSlot = Column->AddChildToVerticalBox(NoteBox))
		{
			NoteSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 12.f));
		}

		SubmitButton = WidgetTree->ConstructWidget<UButton>(UButton::StaticClass(), TEXT("SubmitButton"));
		UTextBlock* SubmitLabel = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("SubmitLabel"));
		SubmitLabel->SetText(FText::AsCultureInvariant(TEXT("Save")));
		SubmitLabel->SetColorAndOpacity(FSlateColor(FLinearColor(0.03f, 0.03f, 0.03f, 1.f)));
		SubmitButton->AddChild(SubmitLabel);
		if (UVerticalBoxSlot* ButtonSlot = Column->AddChildToVerticalBox(SubmitButton))
		{
			ButtonSlot->SetHorizontalAlignment(HAlign_Right);
		}
	}

	if (NoteBox)
	{
		NoteBox->OnTextCommitted.AddDynamic(this, &UVarrumFeedbackNoteWidget::HandleTextCommitted);
	}
	if (SubmitButton)
	{
		SubmitButton->OnClicked.AddDynamic(this, &UVarrumFeedbackNoteWidget::HandleSubmitClicked);
	}
	SetIsFocusable(true);
}

void UVarrumFeedbackNoteWidget::InitializeForFeedback(UVarrumFeedbackSubsystem* InSubsystem)
{
	Subsystem = InSubsystem;
	bClosed = false;
}

UWidget* UVarrumFeedbackNoteWidget::GetFocusTarget() const
{
	if (NoteBox)
	{
		return NoteBox;
	}
	return const_cast<UVarrumFeedbackNoteWidget*>(this);
}

void UVarrumFeedbackNoteWidget::Submit()
{
	if (bClosed)
	{
		return;
	}
	bClosed = true;
	if (UVarrumFeedbackSubsystem* Feedback = Subsystem.Get())
	{
		Feedback->SubmitNote(NoteBox ? NoteBox->GetText().ToString() : FString());
	}
}

void UVarrumFeedbackNoteWidget::Cancel()
{
	if (bClosed)
	{
		return;
	}
	bClosed = true;
	if (UVarrumFeedbackSubsystem* Feedback = Subsystem.Get())
	{
		Feedback->CancelNote();
	}
}

void UVarrumFeedbackNoteWidget::HandleTextCommitted(const FText& Text, ETextCommit::Type CommitMethod)
{
	if (CommitMethod == ETextCommit::OnEnter)
	{
		Submit();
	}
	else if (CommitMethod == ETextCommit::OnCleared)
	{
		Cancel(); // Escape
	}
}

void UVarrumFeedbackNoteWidget::HandleSubmitClicked()
{
	Submit();
}

FReply UVarrumFeedbackNoteWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (InKeyEvent.GetKey() == EKeys::Escape || InKeyEvent.GetKey() == EKeys::Gamepad_FaceButton_Right)
	{
		Cancel();
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}
