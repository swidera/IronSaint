// Varrum: The Iron Saint - native gameplay effects for damage and status states.
// Magnitudes and durations are always SetByCaller (Data.Damage / Data.Duration) so the numbers
// come from data tables. Blueprint children may add cues/VFX; set them in DA_CombatData.
#pragma once

#include "CoreMinimal.h"
#include "GameplayEffect.h"
#include "VarrumGameplayEffects.generated.h"

/** Instant: Damage += SetByCaller(Data.Damage), PoiseDamage += SetByCaller(Data.PoiseDamage). */
UCLASS()
class VARRUM_API UVarrumGE_Damage : public UGameplayEffect
{
	GENERATED_BODY()
public:
	UVarrumGE_Damage();
};

/** Base for duration effects that grant one tag to the target for SetByCaller(Data.Duration) seconds. */
UCLASS(Abstract)
class VARRUM_API UVarrumGE_TimedTag : public UGameplayEffect
{
	GENERATED_BODY()
public:
	UVarrumGE_TimedTag();
protected:
	void GrantTargetTag(const FGameplayTag& Tag);
};

UCLASS()
class VARRUM_API UVarrumGE_Soaked : public UVarrumGE_TimedTag
{
	GENERATED_BODY()
public:
	UVarrumGE_Soaked();
};

/** Burning: grants Status.Burning and deals SetByCaller(Data.Damage) every Period (1 s). */
UCLASS()
class VARRUM_API UVarrumGE_Burning : public UVarrumGE_TimedTag
{
	GENERATED_BODY()
public:
	UVarrumGE_Burning();
};

UCLASS()
class VARRUM_API UVarrumGE_Stoneskin : public UVarrumGE_TimedTag
{
	GENERATED_BODY()
public:
	UVarrumGE_Stoneskin();
};

UCLASS()
class VARRUM_API UVarrumGE_EmberEdge : public UVarrumGE_TimedTag
{
	GENERATED_BODY()
public:
	UVarrumGE_EmberEdge();
};

UCLASS()
class VARRUM_API UVarrumGE_CounterReady : public UVarrumGE_TimedTag
{
	GENERATED_BODY()
public:
	UVarrumGE_CounterReady();
};
