// Varrum: The Iron Saint - checkpoint saves. Checkpoints are the ONLY saves (no manual saves in Cycle 0).
// Saves are written at checkpoint triggers (AVarrumCheckpointTrigger) and quest steps marked bCheckpointOnEnter.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VarrumCheckpointSubsystem.generated.h"

class UVarrumSaveGame;
class USaveGame;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnVarrumCheckpointSaved, FName, CheckpointId, bool, bSuccess);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnVarrumCheckpointLoaded, FName, CheckpointId);

UCLASS()
class VARRUM_API UVarrumCheckpointSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVarrumCheckpointSubsystem* Get(const UObject* WorldContextObject);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Autosave at the player's current position. Deferred until a running conversation ends. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Checkpoint")
	void SaveCheckpoint(FName CheckpointId);

	/** Autosave with an explicit respawn transform (checkpoint triggers pass their respawn point). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Checkpoint")
	void SaveCheckpointAt(FName CheckpointId, const FTransform& RespawnTransform);

	UFUNCTION(BlueprintPure, Category = "Varrum|Checkpoint")
	bool HasCheckpoint() const;

	/**
	 * Loads the last checkpoint: restores difficulty, flags and quests, then reopens the checkpoint's level
	 * (which also resets enemies); the game mode spawns the player at the saved transform.
	 */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Checkpoint")
	bool LoadLastCheckpoint();

	/** Deletes the checkpoint file and clears run state (new game). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Checkpoint")
	void StartNewGame();

	/** Last save read or written this session (may be null). */
	UFUNCTION(BlueprintPure, Category = "Varrum|Checkpoint")
	UVarrumSaveGame* GetLastSave() const { return LastSave; }

	/** Called by AVarrumGameMode when spawning the player. True (once) when a loaded checkpoint wants this level's player placed. */
	bool ConsumePendingSpawn(const UWorld* World, FTransform& OutTransform, FRotator& OutControlRotation);

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Checkpoint")
	FOnVarrumCheckpointSaved OnCheckpointSaved;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Checkpoint")
	FOnVarrumCheckpointLoaded OnCheckpointLoaded;

	/** Level package name without the PIE prefix. */
	static FString GetCleanLevelPackageName(const UWorld* World);

private:
	void WriteSave(FName CheckpointId, const FTransform& RespawnTransform, const FRotator& ControlRotation);
	void HandleAsyncSaveFinished(const FString& SlotName, const int32 UserIndex, bool bSuccess, FName CheckpointId);
	void HandleConversationEnded();

	UPROPERTY()
	TObjectPtr<UVarrumSaveGame> LastSave;

	/** A save requested during a conversation, written when it ends. */
	bool bHasDeferredSave = false;
	FName DeferredCheckpointId;
	FTransform DeferredTransform;
	bool bDeferredHasExplicitTransform = false;

	/** Set by LoadLastCheckpoint, consumed by the game mode in the target level. */
	bool bHasPendingSpawn = false;
	FString PendingSpawnLevel;
	FTransform PendingSpawnTransform;
	FRotator PendingSpawnControlRotation;

	FDelegateHandle ConversationEndedHandle;
};
