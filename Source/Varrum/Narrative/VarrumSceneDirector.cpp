// Varrum: The Iron Saint - scene camera hook (W4).
#include "Narrative/VarrumSceneDirector.h"
#include "Narrative/VarrumDialogueSubsystem.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

AVarrumSceneDirector::AVarrumSceneDirector()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void AVarrumSceneDirector::BeginPlay()
{
	Super::BeginPlay();
	if (UVarrumDialogueSubsystem* Dialogue = UVarrumDialogueSubsystem::Get(this))
	{
		Dialogue->OnCameraCue.AddDynamic(this, &AVarrumSceneDirector::HandleCameraCue);
		Dialogue->OnConversationEnded.AddDynamic(this, &AVarrumSceneDirector::HandleConversationEnded);
	}
}

void AVarrumSceneDirector::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UVarrumDialogueSubsystem* Dialogue = UVarrumDialogueSubsystem::Get(this))
	{
		Dialogue->OnCameraCue.RemoveDynamic(this, &AVarrumSceneDirector::HandleCameraCue);
		Dialogue->OnConversationEnded.RemoveDynamic(this, &AVarrumSceneDirector::HandleConversationEnded);
	}
	Super::EndPlay(EndPlayReason);
}

void AVarrumSceneDirector::HandleCameraCue(FName CueName, FName SceneId, FName LineId)
{
	if (Scenes.Num() > 0 && !Scenes.Contains(SceneId))
	{
		return;
	}

	AActor* Camera = nullptr;
	if (const UVarrumDialogueSubsystem* Dialogue = UVarrumDialogueSubsystem::Get(this))
	{
		if (const FVarrumDialogueLine* Line = Dialogue->FindLine(LineId))
		{
			const FName SpeakerKey(*FString::Printf(TEXT("%s_%s"), *CueName.ToString(), *Line->Speaker.ToString()));
			Camera = CueCameras.FindRef(SpeakerKey);
		}
	}
	if (!Camera)
	{
		Camera = CueCameras.FindRef(CueName);
	}

	if (Camera)
	{
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		{
			PC->SetViewTargetWithBlend(Camera, CutBlendTime);
			bDirecting = true;
		}
	}
	OnCue(CueName, SceneId, LineId, Camera);
}

void AVarrumSceneDirector::HandleConversationEnded(FName LastLineId, bool bSkipped)
{
	if (!bDirecting)
	{
		return;
	}
	bDirecting = false;
	if (!bReturnToPlayerOnEnd)
	{
		return;
	}
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		if (APawn* Pawn = PC->GetPawn())
		{
			PC->SetViewTargetWithBlend(Pawn, ReturnBlendTime);
		}
	}
}
