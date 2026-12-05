// Varrum: The Iron Saint - native gameplay tags for combat, spells and Crowd Favor (W1/W3).
#pragma once

#include "CoreMinimal.h"
#include "NativeGameplayTags.h"

namespace VarrumTags
{
	// ---- Input (mapped from Enhanced Input actions to ability specs) ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_LightAttack);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_HeavyAttack);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_Block);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_Dodge);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_Spell1);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_Spell2);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_Spell3);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_Spell4);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(InputTag_SwapWeapon);

	// ---- Ability identity ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Melee);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Melee_Light);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Melee_Heavy);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Block);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Dodge);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_HitReact);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_SwapWeapon);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Spell);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Spell_Stoneskin);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Spell_TidalLash);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Spell_GaleStep);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Ability_Spell_EmberEdge);

	// ---- Character state ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Dead);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Attacking);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Blocking);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Dodging);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Invulnerable);      // dodge / Gale Step i-frames
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_HitReact);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Staggered);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_HyperArmor);        // no flinch (still takes damage)
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_SwappingWeapon);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Casting);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_CounterReady);      // set after any blocked hit (counter-finisher hook)
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Stoneskin);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_EmberEdge);

	// ---- Skill gates (granted later by skill trees) ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Skill_HaldensStance);     // enables the counter-finisher after a blocked hit

	// ---- Status effects ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Status_Soaked);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Status_Burning);

	// ---- Elements ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Element_Earth);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Element_Water);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Element_Wind);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Element_Fire);

	// ---- Damage source tags (asset tags on damage specs) ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Damage_Melee);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Damage_Spell);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Damage_Status);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Damage_Combo);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Damage_Environmental);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Damage_CounterFinisher);

	// ---- Combos ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Combo_SteamBurst);

	// ---- SetByCaller data ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Data_Damage);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Data_PoiseDamage);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Data_Duration);

	// ---- Gameplay events ----
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_HitWindowBegin);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_HitWindowEnd);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_AttackStarted);   // InstigatorTags carry the attack token (ability tag)
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_MeleeHit);        // sent to the attacker on a landed hit
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_Blocked);         // sent to the blocker
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_GuardBreak);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_HitReact);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_Stagger);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_HitTaken);        // magnitude = health fraction after the hit
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_DodgeThrough);    // sent to the dodger
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_Kill);            // sent to the killer
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_ElementalCombo);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Combat_CounterFinisher);

	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Favor_NewCombo);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Favor_DodgeThrough);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Favor_ElementalCombo);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Favor_EnvironmentalKill);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Favor_ClutchKill);
}
