// Varrum: The Iron Saint - game instance.
#include "Core/VarrumGameInstance.h"
#include "Core/VarrumGameSettings.h"
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Narrative/Quest/VarrumQuestSubsystem.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Varrum.h"

void UVarrumGameInstance::Init()
{
	Super::Init();
	Difficulty = UVarrumGameSettings::Get()->DefaultDifficulty;
}

void UVarrumGameInstance::SetDifficulty(EVarrumDifficulty NewDifficulty)
{
	if (Difficulty == NewDifficulty)
	{
		return;
	}
	Difficulty = NewDifficulty;
	UE_LOG(LogVarrum, Log, TEXT("Difficulty set to %s"), *UEnum::GetValueAsString(NewDifficulty));
	OnDifficultyChanged.Broadcast(NewDifficulty);
}

EVarrumDifficulty UVarrumGameInstance::GetVarrumDifficulty(const UObject* WorldContextObject)
{
	if (const UVarrumGameInstance* GI = Cast<UVarrumGameInstance>(UGameplayStatics::GetGameInstance(WorldContextObject)))
	{
		return GI->GetDifficulty();
	}
	return UVarrumGameSettings::Get()->DefaultDifficulty;
}

bool UVarrumGameInstance::IsStoryDifficulty(const UObject* WorldContextObject)
{
	return GetVarrumDifficulty(WorldContextObject) == EVarrumDifficulty::Story;
}

void UVarrumGameInstance::ResetRunState()
{
	if (UVarrumStoryFlagsSubsystem* Flags = GetSubsystem<UVarrumStoryFlagsSubsystem>())
	{
		Flags->ClearAll();
	}
	if (UVarrumQuestSubsystem* Quests = GetSubsystem<UVarrumQuestSubsystem>())
	{
		Quests->ResetAll();
	}
}
