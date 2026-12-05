// Varrum: The Iron Saint - practice-yard training dummy (W1 test target). Enemy AI is W2's.
#pragma once

#include "CoreMinimal.h"
#include "Characters/VarrumCharacterBase.h"
#include "VarrumTrainingDummy.generated.h"

/** Hostile, stationary target that flinches and reports hits. Stats: DT_CharacterStats row "TrainingDummy". */
UCLASS()
class VARRUM_API AVarrumTrainingDummy : public AVarrumCharacterBase
{
	GENERATED_BODY()

public:
	AVarrumTrainingDummy(const FObjectInitializer& ObjectInitializer)
		: Super(ObjectInitializer)
	{
		TeamId = 1;
		StatsRowName = TEXT("TrainingDummy");
	}
};
