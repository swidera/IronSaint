// Varrum: The Iron Saint - level-placed checkpoint. Autosaves when the player enters it.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VarrumCheckpointTrigger.generated.h"

class UBoxComponent;
class USceneComponent;
class UArrowComponent;

UCLASS(Blueprintable)
class VARRUM_API AVarrumCheckpointTrigger : public AActor
{
	GENERATED_BODY()

public:
	AVarrumCheckpointTrigger();

	/** Unique checkpoint ID, e.g. CP_P1_ArenaGate. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Checkpoint")
	FName CheckpointId;

	/** Only save the first time the player enters. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Checkpoint")
	bool bOnlyOnce = true;

	/** Optional flag expression that must hold for the checkpoint to save (e.g. Q_P1_Started). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Checkpoint")
	FString Requirement;

protected:
	virtual void BeginPlay() override;

	UFUNCTION()
	void HandleBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Checkpoint")
	TObjectPtr<UBoxComponent> Box;

	/** Where the player respawns when this checkpoint is loaded. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Checkpoint")
	TObjectPtr<USceneComponent> RespawnPoint;

#if WITH_EDITORONLY_DATA
	UPROPERTY()
	TObjectPtr<UArrowComponent> RespawnArrow;
#endif

private:
	bool bTriggered = false;
};
