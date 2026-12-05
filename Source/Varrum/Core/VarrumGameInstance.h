// Varrum: The Iron Saint - game instance. Owns session-wide settings such as difficulty.
// Set in Config/DefaultEngine.ini: [/Script/EngineSettings.GameMapsSettings] GameInstanceClass=/Script/Varrum.VarrumGameInstance
#pragma once

#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "Core/VarrumDifficulty.h"
#include "VarrumGameInstance.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnVarrumDifficultyChanged, EVarrumDifficulty, NewDifficulty);

UCLASS()
class VARRUM_API UVarrumGameInstance : public UGameInstance
{
	GENERATED_BODY()

public:
	virtual void Init() override;

	UFUNCTION(BlueprintPure, Category = "Varrum|Difficulty")
	EVarrumDifficulty GetDifficulty() const { return Difficulty; }

	UFUNCTION(BlueprintCallable, Category = "Varrum|Difficulty")
	void SetDifficulty(EVarrumDifficulty NewDifficulty);

	/**
	 * The simple getter other systems use. Works from any world context object (actor, component, widget).
	 * Falls back to the project default if the game instance is not a UVarrumGameInstance.
	 */
	UFUNCTION(BlueprintPure, Category = "Varrum|Difficulty", meta = (WorldContext = "WorldContextObject"))
	static EVarrumDifficulty GetVarrumDifficulty(const UObject* WorldContextObject);

	/** Shorthand: true on Story difficulty. */
	UFUNCTION(BlueprintPure, Category = "Varrum|Difficulty", meta = (WorldContext = "WorldContextObject"))
	static bool IsStoryDifficulty(const UObject* WorldContextObject);

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Difficulty")
	FOnVarrumDifficultyChanged OnDifficultyChanged;

	/** Clears story flags and quest state for a fresh run (does not delete the checkpoint file). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Game")
	void ResetRunState();

private:
	UPROPERTY()
	EVarrumDifficulty Difficulty = EVarrumDifficulty::Normal;
};
