// Varrum: The Iron Saint - difficulty enum, kept in its own tiny header so any system can include it cheaply.
#pragma once

#include "CoreMinimal.h"
#include "VarrumDifficulty.generated.h"

/**
 * Difficulty modes. Cycle 0 has Story and Normal only; the full game adds more modes later.
 * Append new values at the end only: the value is stored in checkpoint saves.
 * Read it anywhere with UVarrumGameInstance::GetVarrumDifficulty(WorldContext) or IsStoryDifficulty(WorldContext).
 */
UENUM(BlueprintType)
enum class EVarrumDifficulty : uint8
{
	/** Lower pressure. Example: block stamina cost is reduced (combat reads this). */
	Story,
	/** The tuning target. */
	Normal
};
