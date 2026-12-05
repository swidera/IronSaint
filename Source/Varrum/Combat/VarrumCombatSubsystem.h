// Varrum: The Iron Saint - game-wide access to combat data tables and the current difficulty.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Combat/VarrumCombatTypes.h"
#include "VarrumCombatSubsystem.generated.h"

class UVarrumCombatData;
class UVarrumFavorTuning;
struct FVarrumSpellRow;

/**
 * Holds DA_CombatData. The asset is found from (1) a character that registers it
 * (AVarrumCharacterBase::CombatData), or (2) the config path below, e.g. in DefaultGame.ini:
 *   [/Script/Varrum.VarrumCombatSubsystem]
 *   CombatDataPath=/Game/Varrum/Data/Combat/DA_CombatData.DA_CombatData
 */
UCLASS(Config = Game)
class VARRUM_API UVarrumCombatSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVarrumCombatSubsystem* Get(const UObject* WorldContextObject);

	UFUNCTION(BlueprintCallable, Category = "Varrum|Combat")
	void RegisterCombatData(UVarrumCombatData* InData);

	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	UVarrumCombatData* GetCombatData() const;

	/** Current difficulty, read from UVarrumGameInstance (Core owns it). */
	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	EVarrumDifficulty GetDifficulty() const;

	// Row access. Never null: a missing table/row logs once and returns the seed defaults.
	const FVarrumCombatTuningRow& GetTuning() const;
	const FVarrumDifficultyRow& GetDifficultyRow() const;
	const FVarrumWeaponRow* FindWeapon(FName RowName) const;
	const FVarrumAttackStepRow* FindAttackStep(FName RowName) const;
	const FVarrumCharacterStatsRow* FindCharacterStats(FName RowName) const;
	/** Finds <SpellId>_T<Tier>, falling back to lower tiers. */
	const FVarrumSpellRow* FindSpell(FName SpellId, int32 Tier) const;
	const UVarrumFavorTuning* GetFavorTuning() const;

	/** Static helpers that tolerate a missing subsystem (returns seed defaults). */
	static const FVarrumCombatTuningRow& Tuning(const UObject* WorldContextObject);
	static const FVarrumDifficultyRow& DifficultyRow(const UObject* WorldContextObject);

protected:
	UPROPERTY(Config)
	FSoftObjectPath CombatDataPath;

	UPROPERTY(Transient)
	TObjectPtr<UVarrumCombatData> CombatData;
};
