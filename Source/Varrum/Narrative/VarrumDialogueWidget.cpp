// Varrum: The Iron Saint - dialogue bubble base class (W4).
#include "Narrative/VarrumDialogueWidget.h"
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Core/VarrumGameSettings.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/Button.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/PanelWidget.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Fonts/SlateFontInfo.h"

namespace VarrumDialogueWidget
{
	static void SetFontSize(UTextBlock* Text, int32 Size)
	{
		if (!Text)
		{
			return;
		}
		FSlateFontInfo Font = Text->GetFont();
		Font.Size = Size;
		Text->SetFont(Font);
	}
}

// =====================================================================================================================
// UVarrumDialogueWidget
// =====================================================================================================================

void UVarrumDialogueWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		BuildFallbackTree();
	}
	ApplySizes();
	if (LineText)
	{
		LineText->SetAutoWrapText(true);
	}
}

void UVarrumDialogueWidget::BuildFallbackTree()
{
	// Plain debug layout used only until WBP_DialogueBubble exists. No player-facing literals here.
	UOverlay* Root = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass(), TEXT("Root"));
	WidgetTree->RootWidget = Root;

	BubbleSizeBox = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("BubbleSizeBox"));
	if (UOverlaySlot* BubbleSlot = Root->AddChildToOverlay(BubbleSizeBox))
	{
		BubbleSlot->SetHorizontalAlignment(HAlign_Center);
		BubbleSlot->SetVerticalAlignment(VAlign_Bottom);
		BubbleSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 64.f));
	}

	UBorder* Bubble = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Bubble"));
	Bubble->SetBrushColor(FLinearColor(0.02f, 0.02f, 0.02f, 0.85f));
	Bubble->SetPadding(FMargin(20.f, 14.f));
	BubbleSizeBox->AddChild(Bubble);

	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("Row"));
	Bubble->AddChild(Row);

	PortraitSizeBox = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("PortraitSizeBox"));
	if (UHorizontalBoxSlot* PortraitSlot = Row->AddChildToHorizontalBox(PortraitSizeBox))
	{
		PortraitSlot->SetVerticalAlignment(VAlign_Top);
		PortraitSlot->SetPadding(FMargin(0.f, 0.f, 16.f, 0.f));
	}
	PortraitImage = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("PortraitImage"));
	PortraitSizeBox->AddChild(PortraitImage);

	UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Column"));
	if (UHorizontalBoxSlot* ColumnSlot = Row->AddChildToHorizontalBox(Column))
	{
		ColumnSlot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
	}

	SpeakerName = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("SpeakerName"));
	if (UVerticalBoxSlot* NameSlot = Column->AddChildToVerticalBox(SpeakerName))
	{
		NameSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 6.f));
	}
	LineText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("LineText"));
	Column->AddChildToVerticalBox(LineText);

	UVerticalBox* Choices = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("ChoicesBox"));
	if (UVerticalBoxSlot* ChoicesSlot = Column->AddChildToVerticalBox(Choices))
	{
		ChoicesSlot->SetPadding(FMargin(0.f, 10.f, 0.f, 0.f));
	}
	ChoicesBox = Choices;
}

void UVarrumDialogueWidget::ApplySizes()
{
	const UVarrumGameSettings* Settings = UVarrumGameSettings::Get();
	VarrumDialogueWidget::SetFontSize(LineText, Settings->DialogueFontSize);
	VarrumDialogueWidget::SetFontSize(SpeakerName, Settings->SpeakerNameFontSize);
	if (BubbleSizeBox)
	{
		BubbleSizeBox->SetMaxDesiredWidth(Settings->BubbleMaxWidth);
	}
	if (PortraitSizeBox)
	{
		PortraitSizeBox->SetWidthOverride(Settings->PortraitSize);
		PortraitSizeBox->SetHeightOverride(Settings->PortraitSize);
	}
}

void UVarrumDialogueWidget::InitializeForDialogue(UVarrumDialogueSubsystem* InSubsystem)
{
	Subsystem = InSubsystem;
}

void UVarrumDialogueWidget::ShowLine(const FVarrumDisplayedLine& Line)
{
	const bool bBubbleStyle = Line.Style == EVarrumSpeakerStyle::Bubble;

	if (PortraitImage)
	{
		if (Line.Portrait && bBubbleStyle)
		{
			PortraitImage->SetBrushResourceObject(Line.Portrait);
			PortraitImage->SetVisibility(ESlateVisibility::HitTestInvisible);
		}
		else
		{
			PortraitImage->SetVisibility(ESlateVisibility::Collapsed);
		}
	}
	if (PortraitSizeBox)
	{
		PortraitSizeBox->SetVisibility(Line.Portrait && bBubbleStyle ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	}
	if (SpeakerName)
	{
		SpeakerName->SetText(Line.SpeakerName);
		const bool bShowName = bBubbleStyle && !Line.SpeakerName.IsEmpty();
		SpeakerName->SetVisibility(bShowName ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		if (!AccentBorder)
		{
			SpeakerName->SetColorAndOpacity(FSlateColor(Line.AccentColor));
		}
	}
	if (AccentBorder)
	{
		AccentBorder->SetBrushColor(Line.AccentColor);
	}
	if (LineText)
	{
		LineText->SetText(Line.Text);
	}

	RebuildChoices(Line.Choices);

	OnLineShown(Line);
	if (Line.Choices.Num() > 0)
	{
		OnChoicesShown(Line.Choices);
	}
}

void UVarrumDialogueWidget::RebuildChoices(const TArray<FVarrumDialogueChoice>& Choices)
{
	ChoiceWidgets.Reset();
	if (!ChoicesBox)
	{
		return;
	}
	ChoicesBox->ClearChildren();
	ChoicesBox->SetVisibility(Choices.Num() > 0 ? ESlateVisibility::SelfHitTestInvisible : ESlateVisibility::Collapsed);
	if (Choices.Num() == 0)
	{
		return;
	}

	TSubclassOf<UVarrumDialogueChoiceWidget> ChoiceClass = ChoiceWidgetClassOverride;
	if (!ChoiceClass)
	{
		ChoiceClass = UVarrumGameSettings::Get()->ChoiceWidgetClass.LoadSynchronous();
	}
	if (!ChoiceClass)
	{
		ChoiceClass = UVarrumDialogueChoiceWidget::StaticClass();
	}

	const int32 FontSize = UVarrumGameSettings::Get()->DialogueFontSize;
	for (const FVarrumDialogueChoice& Choice : Choices)
	{
		UVarrumDialogueChoiceWidget* ChoiceWidget = CreateWidget<UVarrumDialogueChoiceWidget>(GetOwningPlayer(), ChoiceClass);
		if (!ChoiceWidget)
		{
			continue;
		}
		ChoiceWidget->SetupChoice(this, Choice, FontSize);
		ChoicesBox->AddChild(ChoiceWidget);
		ChoiceWidgets.Add(ChoiceWidget);
	}
}

bool UVarrumDialogueWidget::TryConsumeAdvance_Implementation()
{
	return false;
}

UWidget* UVarrumDialogueWidget::GetChoiceFocusTarget() const
{
	if (ChoiceWidgets.Num() > 0 && ChoiceWidgets[0])
	{
		if (UButton* Button = ChoiceWidgets[0]->GetButton())
		{
			return Button;
		}
		return ChoiceWidgets[0];
	}
	return nullptr;
}

void UVarrumDialogueWidget::SelectChoice(int32 ChoiceIndex)
{
	if (UVarrumDialogueSubsystem* Dialogue = Subsystem.Get())
	{
		Dialogue->SelectChoice(ChoiceIndex);
	}
}

void UVarrumDialogueWidget::RequestAdvance()
{
	if (UVarrumDialogueSubsystem* Dialogue = Subsystem.Get())
	{
		Dialogue->Advance();
	}
}

// =====================================================================================================================
// UVarrumDialogueChoiceWidget
// =====================================================================================================================

void UVarrumDialogueChoiceWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		// Plain debug layout until WBP_DialogueChoice exists.
		ChoiceButton = WidgetTree->ConstructWidget<UButton>(UButton::StaticClass(), TEXT("ChoiceButton"));
		WidgetTree->RootWidget = ChoiceButton;
		ChoiceText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("ChoiceText"));
		ChoiceText->SetColorAndOpacity(FSlateColor(FLinearColor(0.03f, 0.03f, 0.03f, 1.f)));
		ChoiceButton->AddChild(ChoiceText);
	}
	if (ChoiceButton)
	{
		ChoiceButton->OnClicked.AddDynamic(this, &UVarrumDialogueChoiceWidget::HandleClicked);
	}
	if (ChoiceText)
	{
		ChoiceText->SetAutoWrapText(true);
	}
}

void UVarrumDialogueChoiceWidget::SetupChoice(UVarrumDialogueWidget* InOwner, const FVarrumDialogueChoice& InChoice, int32 FontSize)
{
	Owner = InOwner;
	Choice = InChoice;
	if (ChoiceText)
	{
		ChoiceText->SetText(InChoice.Text);
		VarrumDialogueWidget::SetFontSize(ChoiceText, FontSize);
	}
	OnChoiceSetup(InChoice);
}

void UVarrumDialogueChoiceWidget::HandleClicked()
{
	if (UVarrumDialogueWidget* OwnerWidget = Owner.Get())
	{
		OwnerWidget->SelectChoice(Choice.Index);
	}
}
