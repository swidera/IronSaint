// Varrum: The Iron Saint - marks the frames of an attack montage where the weapon can hit.
#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotifyState.h"
#include "AnimNotifyState_VarrumHitWindow.generated.h"

/**
 * Place on attack montages (W10). Opens the owner's weapon trace (sphere sweep between the
 * weapon mesh's trace sockets) and sends Event.Combat.HitWindowBegin / End to the owner.
 * Steps whose DT_AttackSteps row has bUseFallbackWindow = true ignore this and use timed windows.
 */
UCLASS(meta = (DisplayName = "Varrum Hit Window"))
class VARRUM_API UAnimNotifyState_VarrumHitWindow : public UAnimNotifyState
{
	GENERATED_BODY()

public:
	virtual void NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration,
		const FAnimNotifyEventReference& EventReference) override;
	virtual void NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
		const FAnimNotifyEventReference& EventReference) override;
	virtual FString GetNotifyName_Implementation() const override;

	/** Also send the gameplay events (abilities may listen for them). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hit Window")
	bool bSendGameplayEvents = true;
};
