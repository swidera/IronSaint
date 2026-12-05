// Varrum: The Iron Saint - one data asset that points at every combat table (create DA_CombatData).
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Templates/SubclassOf.h"
#include "VarrumCombatData.generated.h"

class UDataTable;
class UGameplayEffect;
class UVarrumFavorTuning;

UCLASS(BlueprintType)
class VARRUM_API UVarrumCombatData : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	UVarrumCombatData();

	/** FVarrumWeaponRow */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tables", meta = (RequiredAssetDataTags = "RowStructure=/Script/Varrum.VarrumWeaponRow"))
	TObjectPtr<UDataTable> Weapons;

	/** FVarrumAttackStepRow */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tables", meta = (RequiredAssetDataTags = "RowStructure=/Script/Varrum.VarrumAttackStepRow"))
	TObjectPtr<UDataTable> AttackSteps;

	/** FVarrumSpellRow */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tables", meta = (RequiredAssetDataTags = "RowStructure=/Script/Varrum.VarrumSpellRow"))
	TObjectPtr<UDataTable> Spells;

	/** FVarrumCombatTuningRow (row "Default") */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tables", meta = (RequiredAssetDataTags = "RowStructure=/Script/Varrum.VarrumCombatTuningRow"))
	TObjectPtr<UDataTable> CombatTuning;

	/** FVarrumDifficultyRow (rows Story / Normal / Hard / Iron) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tables", meta = (RequiredAssetDataTags = "RowStructure=/Script/Varrum.VarrumDifficultyRow"))
	TObjectPtr<UDataTable> Difficulty;

	/** FVarrumCharacterStatsRow */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tables", meta = (RequiredAssetDataTags = "RowStructure=/Script/Varrum.VarrumCharacterStatsRow"))
	TObjectPtr<UDataTable> CharacterStats;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Favor")
	TObjectPtr<UVarrumFavorTuning> FavorTuning;

	/** Row in CombatTuning to use. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tables")
	FName TuningRowName = TEXT("Default");

	// Effects (default to the native classes; swap for Blueprint children to add cues/VFX).
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effects") TSubclassOf<UGameplayEffect> DamageEffect;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effects") TSubclassOf<UGameplayEffect> SoakedEffect;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effects") TSubclassOf<UGameplayEffect> BurningEffect;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effects") TSubclassOf<UGameplayEffect> StoneskinEffect;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effects") TSubclassOf<UGameplayEffect> EmberEdgeEffect;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effects") TSubclassOf<UGameplayEffect> CounterReadyEffect;
};
