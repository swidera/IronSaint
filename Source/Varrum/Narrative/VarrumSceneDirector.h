// Varrum: The Iron Saint - scene camera hook (W4). Place one per scene space; assign cameras to cue names.
// Listens to UVarrumDialogueSubsystem::OnCameraCue and cuts the player's view. Level Blueprints can instead
// bind OnCameraCue themselves; this actor is the no-scripting default.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VarrumSceneDirector.generated.h"

UCLASS(Blueprintable)
class VARRUM_API AVarrumSceneDirector : public AActor
{
	GENERATED_BODY()

public:
	AVarrumSceneDirector();

	/** Scenes this director handles (e.g. P1_S02). Empty = every scene. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Scene")
	TArray<FName> Scenes;

	/**
	 * Cue name -> camera (any actor with a camera component, usually a CameraActor or CineCameraActor).
	 * Lookup order: "<Cue>_<Speaker>" (e.g. CloseA_HALDEN, CloseB_HALDEN = the listener while Halden talks), then "<Cue>".
	 * Cue names in the data: Wide, Two, CloseA, CloseB, Hands, Crowd.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Scene")
	TMap<FName, TObjectPtr<AActor>> CueCameras;

	/** 0 = hard cut. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Scene", meta = (ClampMin = "0"))
	float CutBlendTime = 0.f;

	/** Give the camera back to the player when the conversation ends. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Scene")
	bool bReturnToPlayerOnEnd = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Scene", meta = (ClampMin = "0"))
	float ReturnBlendTime = 0.4f;

	/** Called for every cue this director handles, after the cut (also when no camera matched). */
	UFUNCTION(BlueprintImplementableEvent, Category = "Scene")
	void OnCue(FName CueName, FName SceneId, FName LineId, AActor* Camera);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UFUNCTION()
	void HandleCameraCue(FName CueName, FName SceneId, FName LineId);

	UFUNCTION()
	void HandleConversationEnded(FName LastLineId, bool bSkipped);

private:
	bool bDirecting = false;
};
