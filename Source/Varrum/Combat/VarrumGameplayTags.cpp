#include "Combat/VarrumGameplayTags.h"

namespace VarrumTags
{
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_LightAttack, "InputTag.LightAttack", "Light attack input");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_HeavyAttack, "InputTag.HeavyAttack", "Heavy attack input");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_Block, "InputTag.Block", "Held block input");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_Dodge, "InputTag.Dodge", "Dodge input");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_Spell1, "InputTag.Spell1", "Spell slot 1");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_Spell2, "InputTag.Spell2", "Spell slot 2");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_Spell3, "InputTag.Spell3", "Spell slot 3");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_Spell4, "InputTag.Spell4", "Spell slot 4");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(InputTag_SwapWeapon, "InputTag.SwapWeapon", "Swap weapon input");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Melee, "Ability.Melee", "Any melee attack");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Melee_Light, "Ability.Melee.Light", "Light combo string");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Melee_Heavy, "Ability.Melee.Heavy", "Heavy attacks");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Block, "Ability.Block", "Held block");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Dodge, "Ability.Dodge", "Dodge");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_HitReact, "Ability.HitReact", "Hit reaction / stagger");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_SwapWeapon, "Ability.SwapWeapon", "Weapon swap");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Spell, "Ability.Spell", "Any spell");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Spell_Stoneskin, "Ability.Spell.Stoneskin", "Earth / Ward line");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Spell_TidalLash, "Ability.Spell.TidalLash", "Water / Lash line");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Spell_GaleStep, "Ability.Spell.GaleStep", "Wind / Step line");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Ability_Spell_EmberEdge, "Ability.Spell.EmberEdge", "Fire / Edge line");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_Dead, "State.Dead", "Character is dead");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_Attacking, "State.Attacking", "Melee attack in progress");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_Blocking, "State.Blocking", "Holding block");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_Dodging, "State.Dodging", "Dodge in progress");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_Invulnerable, "State.Invulnerable", "I-frames: attacks pass through");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_HitReact, "State.HitReact", "Flinching");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_Staggered, "State.Staggered", "Poise broken / guard broken");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_HyperArmor, "State.HyperArmor", "Does not flinch");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_SwappingWeapon, "State.SwappingWeapon", "Weapon swap in progress");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_Casting, "State.Casting", "Spell cast in progress");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_CounterReady, "State.CounterReady", "Blocked a hit; next attack may be a counter-finisher");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_Stoneskin, "State.Stoneskin", "Stoneskin absorb shield active");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(State_EmberEdge, "State.EmberEdge", "Weapon burning");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Skill_HaldensStance, "Skill.HaldensStance", "Father's Way capstone: counter-finisher after a blocked hit");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Status_Soaked, "Status.Soaked", "Soaked (water)");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Status_Burning, "Status.Burning", "Burning (fire)");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Element_Earth, "Element.Earth", "Earth school");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Element_Water, "Element.Water", "Water school");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Element_Wind, "Element.Wind", "Wind school");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Element_Fire, "Element.Fire", "Fire school");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Damage_Melee, "Damage.Melee", "Weapon damage");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Damage_Spell, "Damage.Spell", "Spell damage");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Damage_Status, "Damage.Status", "Damage over time from a status");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Damage_Combo, "Damage.Combo", "Elemental combo damage");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Damage_Environmental, "Damage.Environmental", "Spikes, fire pits, walls: environmental kills");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Damage_CounterFinisher, "Damage.CounterFinisher", "Counter-finisher after a blocked hit");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Combo_SteamBurst, "Combo.SteamBurst", "Soaked + Fire");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Data_Damage, "Data.Damage", "SetByCaller: damage");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Data_PoiseDamage, "Data.PoiseDamage", "SetByCaller: poise damage");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Data_Duration, "Data.Duration", "SetByCaller: effect duration");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_HitWindowBegin, "Event.Combat.HitWindowBegin", "Weapon trace window opens");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_HitWindowEnd, "Event.Combat.HitWindowEnd", "Weapon trace window closes");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_AttackStarted, "Event.Combat.AttackStarted", "An attack or spell started");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_MeleeHit, "Event.Combat.MeleeHit", "Attacker landed a hit");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_Blocked, "Event.Combat.Blocked", "Blocker stopped a hit");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_GuardBreak, "Event.Combat.GuardBreak", "Block ran out of stamina");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_HitReact, "Event.Combat.HitReact", "Flinch");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_Stagger, "Event.Combat.Stagger", "Poise broken");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_HitTaken, "Event.Combat.HitTaken", "Victim took damage");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_DodgeThrough, "Event.Combat.DodgeThrough", "An attack passed through i-frames");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_Kill, "Event.Combat.Kill", "Killer notified of a kill");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_ElementalCombo, "Event.Combat.ElementalCombo", "Elemental combo fired (VFX/SFX hook)");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Combat_CounterFinisher, "Event.Combat.CounterFinisher", "Counter-finisher performed");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Favor_NewCombo, "Event.Favor.NewCombo", "Favor: new combo");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Favor_DodgeThrough, "Event.Favor.DodgeThrough", "Favor: dodge through an attack");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Favor_ElementalCombo, "Event.Favor.ElementalCombo", "Favor: elemental combo");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Favor_EnvironmentalKill, "Event.Favor.EnvironmentalKill", "Favor: environmental kill");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Event_Favor_ClutchKill, "Event.Favor.ClutchKill", "Favor: low-health clutch kill");
}
