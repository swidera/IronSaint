#include "Combat/VarrumCombatData.h"
#include "Combat/VarrumGameplayEffects.h"

UVarrumCombatData::UVarrumCombatData()
{
	DamageEffect = UVarrumGE_Damage::StaticClass();
	SoakedEffect = UVarrumGE_Soaked::StaticClass();
	BurningEffect = UVarrumGE_Burning::StaticClass();
	StoneskinEffect = UVarrumGE_Stoneskin::StaticClass();
	EmberEdgeEffect = UVarrumGE_EmberEdge::StaticClass();
	CounterReadyEffect = UVarrumGE_CounterReady::StaticClass();
}
