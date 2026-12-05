// Varrum: The Iron Saint - level-placed story trigger (W4). When the player enters the box (or Fire() is called):
// start a conversation, play a bark, show/hide a TUTORIAL prompt, and/or set flags. All by line ID / flag name,
// so scenes play from data with no text in Blueprints.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VarrumStoryTrigger.generated.h"

class UBoxComponent;

UENUM(BlueprintType)
enum class EVarrumStoryTriggerAction : uint8
{
	/** Only set flags. */
	None,
	Conversation,
	Bark,
	ShowPrompt,
	HidePrompt
};

UCLASS(Blueprintable)
class VARRUM_API AVarrumStoryTrigger : public AActor
{
	GENERATED_BODY()

public:
	AVarrumStoryTrigger();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Story")
	EVarrumStoryTriggerAction Action = EVarrumStoryTriggerAction::Conversation;

	/** First line of the conversation / the bark / the prompt line. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Story")
	FName LineId;

	/** Flags set when it fires ('|'-separated), e.g. Q_P1_GateReached. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Story")
	FString FlagsToSet;

	/** Optional flag expression that must hold ('|' = all, '!' = not). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Story")
	FString Requirement;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Story")
	bool bOnlyOnce = true;

	/** Fire when the player pawn enters the box. Off = only by Fire(). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Story")
	bool bFireOnPlayerEnter = true;

	/** Fires now if the requirement holds. Returns true if it fired. */
	UFUNCTION(BlueprintCallable, Category = "Story")
	bool Fire();

protected:
	virtual void BeginPlay() override;

	UFUNCTION()
	void HandleBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Story")
	TObjectPtr<UBoxComponent> Box;

private:
	bool bFired = false;
};
