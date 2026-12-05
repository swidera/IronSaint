// Varrum: The Iron Saint - dialogue data types (W4).
// The data format is defined in Design/DialogueFormat.md. Change both together.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "UObject/SoftObjectPtr.h"
#include "VarrumDialogueTypes.generated.h"

class USoundBase;
class UObject;

/** The 12 portrait expressions. CSV column "Emotion". Append only (values are referenced by speaker rows). */
UENUM(BlueprintType)
enum class EVarrumEmotion : uint8
{
	Neutral,
	Happy,
	Laugh,
	Sad,
	Grief,
	Angry,
	Fury,
	Fear,
	Surprise,
	Disgust,
	Determined,
	Tender
};

/** Short non-verbal sound cue played when a line shows. CSV column "NonVerbal"; empty in the CSV means None. Append only. */
UENUM(BlueprintType)
enum class EVarrumNonVerbal : uint8
{
	None,
	Laugh,
	Chuckle,
	Grunt,
	Sigh,
	Gasp,
	Scoff,
	Sob,
	Hmm,
	Pain,
	Shout
};

/** How a speaker's lines are presented (Design/Script/Cast_Cycle0.md). Append only. */
UENUM(BlueprintType)
enum class EVarrumSpeakerStyle : uint8
{
	/** Portrait + name + bubble (default). */
	Bubble,
	/** Large chant banner, no portrait (CROWD). */
	Banner,
	/** Title-card text, no name, no portrait (NARRATOR). */
	TitleCard,
	/** UI control prompt, never voiced; {Move}-style tokens become input glyphs (TUTORIAL). */
	Prompt
};

/**
 * One dialogue line. Row struct of DT_Dialogue_<Quest> DataTables.
 * CSV columns, in order: Name,SceneId,Speaker,Emotion,NonVerbal,AudioAsset,Next,Choices,SetFlag,RequireFlag,Camera,Direction
 * "Name" is the row name = line ID = string table key (e.g. P1_S03_010). The shown text is NOT in this struct:
 * it is looked up in the matching string table (ST_Dialogue_<Quest>) by the line ID.
 */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumDialogueLine : public FTableRowBase
{
	GENERATED_BODY()

	/** e.g. P1_S03. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	FName SceneId;

	/** Speaker ID from the cast list (HALDEN, TEREN, WENNA, SAINT, GALLO, COLLECTOR, GUARD, CROWD, NARRATOR). Row name in the speaker table. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	FName Speaker;

	/** Portrait expression for this line. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	EVarrumEmotion Emotion = EVarrumEmotion::Neutral;

	/** Optional short sound cue. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	EVarrumNonVerbal NonVerbal = EVarrumNonVerbal::None;

	/** Voice-over sound. Empty until VO exists; when set it plays and its duration drives auto-advance timing. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	TSoftObjectPtr<USoundBase> AudioAsset;

	/** Next line ID; None ends the conversation. Ignored when Choices is set. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	FName Next;

	/** Optional '|'-separated line IDs of player choices. Each choice's text is that line's string-table entry. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	FString Choices;

	/** Optional flag(s) set when the line shows (or when the choice is picked). '|' separates several. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	FString SetFlag;

	/** Optional flag(s) required; the line is skipped (follows Next) when not met. '|' = all required, '!FLAG' = must NOT be set. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	FString RequireFlag;

	/** Optional camera cue (Wide, Two, CloseA, CloseB, Hands, Crowd). Broadcast to level scripting / AVarrumSceneDirector. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue")
	FName Camera;

	/** Stage direction for the scene builder. Never shown to the player. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue", meta = (MultiLine = true))
	FString Direction;

	/** Splits Choices into line IDs (trimmed, empties removed). */
	TArray<FName> GetChoiceIds() const;
	/** Splits SetFlag into flag names. */
	TArray<FName> GetSetFlags() const;
	/** True when Choices is non-empty. */
	bool HasChoices() const { return !Choices.TrimStartAndEnd().IsEmpty(); }

	/** Helper: splits a '|'-separated cell into trimmed, non-empty parts. */
	static TArray<FString> SplitCell(const FString& Cell);
};

/**
 * One speaker. Row struct of the speaker DataTable (DT_Speakers). Row name = speaker ID used in the dialogue CSVs.
 */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumSpeakerRow : public FTableRowBase
{
	GENERATED_BODY()

	/** Key in the speaker string table (UVarrumGameSettings::SpeakerStringTable) for the shown name. Empty = no name plate. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speaker")
	FString DisplayNameKey;

	/** Portrait per expression (Texture2D or Material). Missing emotions fall back to Neutral. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speaker", meta = (AllowedClasses = "/Script/Engine.Texture2D,/Script/Engine.MaterialInterface"))
	TMap<EVarrumEmotion, TSoftObjectPtr<UObject>> Portraits;

	/** Short non-verbal sounds for this voice (laugh, sigh, ...). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speaker")
	TMap<EVarrumNonVerbal, TSoftObjectPtr<USoundBase>> NonVerbalSounds;

	/** Accent color of the bubble / name plate. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speaker")
	FLinearColor AccentColor = FLinearColor(0.80f, 0.62f, 0.32f, 1.f);

	/** The player character (Teren; Halden in P1). The widget may place the bubble on the other side. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speaker")
	bool bIsPlayer = false;

	/** Bubble, banner, title card or prompt. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speaker")
	EVarrumSpeakerStyle Style = EVarrumSpeakerStyle::Bubble;
};

/** A registered dialogue table and the string table holding its text. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumDialogueTableEntry
{
	GENERATED_BODY()

	/** DataTable with row struct FVarrumDialogueLine. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue", meta = (RequiredAssetDataTags = "RowStructure=/Script/Varrum.VarrumDialogueLine"))
	TSoftObjectPtr<UDataTable> DialogueTable;

	/** String table with the line text keyed by line ID. Empty = derive by convention (DT_Dialogue_X -> ST_Dialogue_X in the strings folder). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue", meta = (AllowedClasses = "/Script/Engine.StringTable"))
	FSoftObjectPath StringTable;
};

/** A choice as offered to the player. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumDialogueChoice
{
	GENERATED_BODY()

	/** Index to pass to UVarrumDialogueSubsystem::SelectChoice. */
	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	int32 Index = INDEX_NONE;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FName LineId;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FText Text;
};

/** Everything the bubble needs to show one line. Built by the dialogue subsystem. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumDisplayedLine
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FName LineId;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FName SceneId;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FName SpeakerId;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FText SpeakerName;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FText Text;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	EVarrumEmotion Emotion = EVarrumEmotion::Neutral;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	EVarrumNonVerbal NonVerbal = EVarrumNonVerbal::None;

	/** Loaded portrait (Texture2D or Material), may be null. */
	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	TObjectPtr<UObject> Portrait = nullptr;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FLinearColor AccentColor = FLinearColor::White;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	bool bSpeakerIsPlayer = false;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	EVarrumSpeakerStyle Style = EVarrumSpeakerStyle::Bubble;

	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	FName CameraCue;

	/** True when a voice-over asset plays for this line. */
	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	bool bHasVoice = false;

	/** Seconds the line stays up in auto-advance mode (voice duration + tail, or text-length timing). */
	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	float DisplaySeconds = 0.f;

	/** Choices offered after this line (empty if none). */
	UPROPERTY(BlueprintReadOnly, Category = "Dialogue")
	TArray<FVarrumDialogueChoice> Choices;
};
