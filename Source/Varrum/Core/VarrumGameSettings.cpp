// Varrum: The Iron Saint - project settings.
#include "Core/VarrumGameSettings.h"
#include "Narrative/VarrumDialogueWidget.h"
#include "Engine/DataTable.h"

UVarrumGameSettings::UVarrumGameSettings()
{
	// Folder defaults follow the plan's naming rules (/Content/Varrum/Data/...). Override in DefaultGame.ini.
	DialogueTableFolder.Path = TEXT("/Game/Varrum/Data/Dialogue");
	StringTableFolder.Path = TEXT("/Game/Varrum/Data/Strings");
	QuestFolder.Path = TEXT("/Game/Varrum/Data/Quests");
	SpeakerTable = TSoftObjectPtr<UDataTable>(FSoftObjectPath(TEXT("/Game/Varrum/Data/Dialogue/DT_Speakers.DT_Speakers")));
	SpeakerStringTable = FSoftObjectPath(TEXT("/Game/Varrum/Data/Strings/ST_Speakers.ST_Speakers"));
	DialogueWidgetClass = TSoftClassPtr<UVarrumDialogueWidget>(FSoftObjectPath(TEXT("/Game/Varrum/UI/Dialogue/WBP_DialogueBubble.WBP_DialogueBubble_C")));
	ChoiceWidgetClass = TSoftClassPtr<UVarrumDialogueChoiceWidget>(FSoftObjectPath(TEXT("/Game/Varrum/UI/Dialogue/WBP_DialogueChoice.WBP_DialogueChoice_C")));

	// Gamepad first, keyboard and mouse also work.
	DialogueAdvanceKeys = { EKeys::Gamepad_FaceButton_Bottom, EKeys::SpaceBar, EKeys::Enter, EKeys::LeftMouseButton };
	DialogueSkipKeys = { EKeys::Gamepad_Special_Right, EKeys::Tab };

	// F9 (F8 is taken by PIE eject). Gamepad: View/Back button.
	FeedbackKeys = { EKeys::F9, EKeys::Gamepad_Special_Left };
}
