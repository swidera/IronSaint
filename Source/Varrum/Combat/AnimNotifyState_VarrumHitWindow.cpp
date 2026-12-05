#include "Combat/AnimNotifyState_VarrumHitWindow.h"
#include "Combat/VarrumWeaponComponent.h"
#include "Combat/VarrumGameplayTags.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"
#include "Engine/World.h"

namespace
{
	void SendWindowEvent(AActor* Owner, const FGameplayTag& Tag)
	{
		FGameplayEventData Payload;
		Payload.EventTag = Tag;
		Payload.Instigator = Owner;
		UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Owner, Tag, Payload);
	}
}

void UAnimNotifyState_VarrumHitWindow::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration,
	const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);
	AActor* Owner = MeshComp ? MeshComp->GetOwner() : nullptr;
	if (!Owner || !Owner->GetWorld() || !Owner->GetWorld()->IsGameWorld())
	{
		return; // editor preview
	}
	if (UVarrumWeaponComponent* Weapon = Owner->FindComponentByClass<UVarrumWeaponComponent>())
	{
		Weapon->BeginHitWindowFromNotify();
	}
	if (bSendGameplayEvents)
	{
		SendWindowEvent(Owner, VarrumTags::Event_Combat_HitWindowBegin);
	}
}

void UAnimNotifyState_VarrumHitWindow::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
	const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);
	AActor* Owner = MeshComp ? MeshComp->GetOwner() : nullptr;
	if (!Owner || !Owner->GetWorld() || !Owner->GetWorld()->IsGameWorld())
	{
		return;
	}
	if (UVarrumWeaponComponent* Weapon = Owner->FindComponentByClass<UVarrumWeaponComponent>())
	{
		Weapon->EndHitWindowFromNotify();
	}
	if (bSendGameplayEvents)
	{
		SendWindowEvent(Owner, VarrumTags::Event_Combat_HitWindowEnd);
	}
}

FString UAnimNotifyState_VarrumHitWindow::GetNotifyName_Implementation() const
{
	return TEXT("Varrum Hit Window");
}
