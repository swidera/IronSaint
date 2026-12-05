// Varrum: The Iron Saint - checkpoint save data. Versioned: bump CurrentVersion and add a migration step when fields change.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "Core/VarrumDifficulty.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Narrative/Quest/VarrumQuestSubsystem.h"
#include "VarrumSaveGame.generated.h"

/** Save format versions. Add a new entry above Latest for every change. Never reorder. */
namespace EVarrumSaveVersion
{
	enum Type : int32
	{
		Initial = 1,

		// --- add new versions above this line ---
		LatestPlusOne,
		Latest = LatestPlusOne - 1
	};
}

UCLASS()
class VARRUM_API UVarrumSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	/** Format version this object was written with. */
	UPROPERTY(SaveGame)
	int32 SaveVersion = EVarrumSaveVersion::Latest;

	/** Changelist/build string for diagnostics. */
	UPROPERTY(SaveGame)
	FString BuildVersion;

	UPROPERTY(SaveGame)
	FDateTime SavedAtUtc;

	/** Checkpoint that wrote this save (trigger ID or quest step ID). */
	UPROPERTY(SaveGame)
	FName CheckpointId;

	/** Long package name of the level, e.g. /Game/Varrum/Maps/Arena/L_GrandArena. */
	UPROPERTY(SaveGame)
	FString LevelPackageName;

	UPROPERTY(SaveGame)
	FTransform PlayerTransform;

	UPROPERTY(SaveGame)
	FRotator ControlRotation = FRotator::ZeroRotator;

	UPROPERTY(SaveGame)
	EVarrumDifficulty Difficulty = EVarrumDifficulty::Normal;

	UPROPERTY(SaveGame)
	FVarrumStoryFlagsSnapshot StoryFlags;

	UPROPERTY(SaveGame)
	FVarrumQuestSnapshot Quests;

	/** Tracked quest and step at save time (also inside Quests; kept flat for quick reads, e.g. a "continue" screen). */
	UPROPERTY(SaveGame)
	FName QuestId;

	UPROPERTY(SaveGame)
	FName QuestStepId;

	/** Upgrades an older save in place. Returns false if the save cannot be used (e.g. newer than this build). */
	bool MigrateToLatest();
};
