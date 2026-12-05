// Varrum: The Iron Saint - level-placed story trigger (W4).
#include "Narrative/VarrumStoryTrigger.h"
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Components/BoxComponent.h"
#include "GameFramework/Pawn.h"
#include "Varrum.h"

AVarrumStoryTrigger::AVarrumStoryTrigger()
{
	PrimaryActorTick.bCanEverTick = false;
	Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Box"));
	Box->SetBoxExtent(FVector(150.f, 150.f, 120.f));
	Box->SetCollisionProfileName(TEXT("Trigger"));
	Box->SetGenerateOverlapEvents(true);
	RootComponent = Box;
}

void AVarrumStoryTrigger::BeginPlay()
{
	Super::BeginPlay();
	Box->OnComponentBeginOverlap.AddDynamic(this, &AVarrumStoryTrigger::HandleBeginOverlap);
}

void AVarrumStoryTrigger::HandleBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor,
	UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	const APawn* Pawn = Cast<APawn>(OtherActor);
	if (bFireOnPlayerEnter && Pawn && Pawn->IsPlayerControlled())
	{
		Fire();
	}
}

bool AVarrumStoryTrigger::Fire()
{
	if (bOnlyOnce && bFired)
	{
		return false;
	}
	UVarrumStoryFlagsSubsystem* Flags = UVarrumStoryFlagsSubsystem::Get(this);
	if (Flags && !Flags->EvaluateRequirement(Requirement))
	{
		return false;
	}
	UVarrumDialogueSubsystem* Dialogue = UVarrumDialogueSubsystem::Get(this);

	bool bOk = true;
	switch (Action)
	{
	case EVarrumStoryTriggerAction::Conversation:
		bOk = Dialogue && Dialogue->StartConversation(LineId);
		break;
	case EVarrumStoryTriggerAction::Bark:
		bOk = Dialogue && Dialogue->PlayBark(LineId);
		break;
	case EVarrumStoryTriggerAction::ShowPrompt:
		if (Dialogue) { Dialogue->ShowPrompt(LineId); }
		break;
	case EVarrumStoryTriggerAction::HidePrompt:
		if (Dialogue) { Dialogue->HidePrompt(); }
		break;
	default:
		break;
	}
	if (!bOk)
	{
		// A conversation was already running: stay armed so the player can retrigger.
		UE_LOG(LogVarrum, Verbose, TEXT("%s: %s did not start"), *GetName(), *LineId.ToString());
		return false;
	}
	bFired = true;
	if (Flags)
	{
		Flags->SetFlagsFromString(FlagsToSet);
	}
	return true;
}
