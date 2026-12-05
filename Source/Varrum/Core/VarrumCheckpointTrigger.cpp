// Varrum: The Iron Saint - level-placed checkpoint.
#include "Core/VarrumCheckpointTrigger.h"
#include "Core/VarrumCheckpointSubsystem.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Components/BoxComponent.h"
#include "Components/ArrowComponent.h"
#include "GameFramework/Pawn.h"

AVarrumCheckpointTrigger::AVarrumCheckpointTrigger()
{
	PrimaryActorTick.bCanEverTick = false;

	Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Box"));
	Box->SetBoxExtent(FVector(200.f, 200.f, 150.f));
	Box->SetCollisionProfileName(TEXT("Trigger"));
	Box->SetGenerateOverlapEvents(true);
	RootComponent = Box;

	RespawnPoint = CreateDefaultSubobject<USceneComponent>(TEXT("RespawnPoint"));
	RespawnPoint->SetupAttachment(Box);

#if WITH_EDITORONLY_DATA
	RespawnArrow = CreateEditorOnlyDefaultSubobject<UArrowComponent>(TEXT("RespawnArrow"));
	if (RespawnArrow)
	{
		RespawnArrow->SetupAttachment(RespawnPoint);
		RespawnArrow->ArrowColor = FColor::Green;
	}
#endif
}

void AVarrumCheckpointTrigger::BeginPlay()
{
	Super::BeginPlay();
	Box->OnComponentBeginOverlap.AddDynamic(this, &AVarrumCheckpointTrigger::HandleBeginOverlap);
}

void AVarrumCheckpointTrigger::HandleBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor,
	UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	const APawn* Pawn = Cast<APawn>(OtherActor);
	if (!Pawn || !Pawn->IsPlayerControlled() || (bOnlyOnce && bTriggered))
	{
		return;
	}
	if (!Requirement.IsEmpty())
	{
		const UVarrumStoryFlagsSubsystem* Flags = UVarrumStoryFlagsSubsystem::Get(this);
		if (Flags && !Flags->EvaluateRequirement(Requirement))
		{
			return;
		}
	}
	if (UVarrumCheckpointSubsystem* Checkpoints = UVarrumCheckpointSubsystem::Get(this))
	{
		bTriggered = true;
		const FName Id = CheckpointId.IsNone() ? GetFName() : CheckpointId;
		// Rotation and location only: the box may be scaled, the pawn must not be.
		const FTransform Respawn(FRotator(0.f, RespawnPoint->GetComponentRotation().Yaw, 0.f), RespawnPoint->GetComponentLocation());
		Checkpoints->SaveCheckpointAt(Id, Respawn);
	}
}
