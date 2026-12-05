// Varrum: The Iron Saint - base game mode for every Varrum level.
// Spawns the player at a loaded checkpoint and hooks the feedback key for every local player.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "VarrumGameMode.generated.h"

UCLASS()
class VARRUM_API AVarrumGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AVarrumGameMode();

	virtual void RestartPlayer(AController* NewPlayer) override;
	virtual void PostLogin(APlayerController* NewPlayer) override;

	/** Quest started automatically when this level begins and no quest is running (e.g. P1 in the Grand Arena). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Varrum")
	FName QuestToStartOnBeginPlay;

	/** Dialogue line started when the level begins (opening scene). Skipped when loading a checkpoint. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Varrum")
	FName DialogueOnBeginPlay;

protected:
	virtual void BeginPlay() override;

private:
	void StartLevelStory();

	bool bSpawnedFromCheckpoint = false;
};
