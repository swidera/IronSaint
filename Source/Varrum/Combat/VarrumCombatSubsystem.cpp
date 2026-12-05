#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumCombatData.h"
#include "Spells/VarrumSpellTypes.h"
#include "Favor/VarrumFavorTuning.h"
#include "Core/VarrumGameInstance.h"
#include "Varrum.h"
#include "Engine/DataTable.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

namespace
{
	const FVarrumCombatTuningRow& SeedTuning() { static const FVarrumCombatTuningRow Row; return Row; }
	const FVarrumDifficultyRow& SeedDifficulty() { static const FVarrumDifficultyRow Row; return Row; }

	template <typename RowType>
	const RowType* FindRowQuiet(const UDataTable* Table, FName RowName, const TCHAR* Context)
	{
		if (!Table || RowName.IsNone())
		{
			return nullptr;
		}
		return Table->FindRow<RowType>(RowName, Context, /*bWarnIfRowMissing*/ false);
	}

	/** DT_Difficulty row name = the enum value name (Story, Normal, ...), so new modes only need a row. */
	FName DifficultyRowName(EVarrumDifficulty Difficulty)
	{
		const UEnum* Enum = StaticEnum<EVarrumDifficulty>();
		return Enum ? FName(*Enum->GetNameStringByValue(static_cast<int64>(Difficulty))) : FName(TEXT("Normal"));
	}
}

UVarrumCombatSubsystem* UVarrumCombatSubsystem::Get(const UObject* WorldContextObject)
{
	if (!WorldContextObject || !GEngine)
	{
		return nullptr;
	}
	const UWorld* World = GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull);
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UVarrumCombatSubsystem>() : nullptr;
}

void UVarrumCombatSubsystem::RegisterCombatData(UVarrumCombatData* InData)
{
	if (InData)
	{
		CombatData = InData;
	}
}

UVarrumCombatData* UVarrumCombatSubsystem::GetCombatData() const
{
	if (!CombatData && CombatDataPath.IsValid())
	{
		const_cast<UVarrumCombatSubsystem*>(this)->CombatData = Cast<UVarrumCombatData>(CombatDataPath.TryLoad());
	}
	if (!CombatData)
	{
		static bool bWarned = false;
		if (!bWarned)
		{
			bWarned = true;
			UE_LOG(LogVarrum, Warning, TEXT("VarrumCombatSubsystem: no DA_CombatData registered; using seed defaults."));
		}
	}
	return CombatData;
}

EVarrumDifficulty UVarrumCombatSubsystem::GetDifficulty() const
{
	return UVarrumGameInstance::GetVarrumDifficulty(this);
}

const FVarrumCombatTuningRow& UVarrumCombatSubsystem::GetTuning() const
{
	const UVarrumCombatData* Data = GetCombatData();
	if (Data)
	{
		if (const FVarrumCombatTuningRow* Row = FindRowQuiet<FVarrumCombatTuningRow>(Data->CombatTuning, Data->TuningRowName, TEXT("Tuning")))
		{
			return *Row;
		}
	}
	return SeedTuning();
}

const FVarrumDifficultyRow& UVarrumCombatSubsystem::GetDifficultyRow() const
{
	const UVarrumCombatData* Data = GetCombatData();
	if (Data)
	{
		if (const FVarrumDifficultyRow* Row = FindRowQuiet<FVarrumDifficultyRow>(Data->Difficulty, DifficultyRowName(GetDifficulty()), TEXT("Difficulty")))
		{
			return *Row;
		}
	}
	return SeedDifficulty();
}

const FVarrumWeaponRow* UVarrumCombatSubsystem::FindWeapon(FName RowName) const
{
	const UVarrumCombatData* Data = GetCombatData();
	return Data ? FindRowQuiet<FVarrumWeaponRow>(Data->Weapons, RowName, TEXT("Weapon")) : nullptr;
}

const FVarrumAttackStepRow* UVarrumCombatSubsystem::FindAttackStep(FName RowName) const
{
	const UVarrumCombatData* Data = GetCombatData();
	return Data ? FindRowQuiet<FVarrumAttackStepRow>(Data->AttackSteps, RowName, TEXT("AttackStep")) : nullptr;
}

const FVarrumCharacterStatsRow* UVarrumCombatSubsystem::FindCharacterStats(FName RowName) const
{
	const UVarrumCombatData* Data = GetCombatData();
	return Data ? FindRowQuiet<FVarrumCharacterStatsRow>(Data->CharacterStats, RowName, TEXT("CharacterStats")) : nullptr;
}

const FVarrumSpellRow* UVarrumCombatSubsystem::FindSpell(FName SpellId, int32 Tier) const
{
	const UVarrumCombatData* Data = GetCombatData();
	if (!Data || !Data->Spells)
	{
		return nullptr;
	}
	for (int32 T = FMath::Clamp(Tier, 1, 3); T >= 1; --T)
	{
		const FName RowName(*FString::Printf(TEXT("%s_T%d"), *SpellId.ToString(), T));
		if (const FVarrumSpellRow* Row = FindRowQuiet<FVarrumSpellRow>(Data->Spells, RowName, TEXT("Spell")))
		{
			return Row;
		}
	}
	UE_LOG(LogVarrum, Warning, TEXT("No spell row for %s (tier %d)"), *SpellId.ToString(), Tier);
	return nullptr;
}

const UVarrumFavorTuning* UVarrumCombatSubsystem::GetFavorTuning() const
{
	const UVarrumCombatData* Data = GetCombatData();
	return Data ? Data->FavorTuning.Get() : nullptr;
}

const FVarrumCombatTuningRow& UVarrumCombatSubsystem::Tuning(const UObject* WorldContextObject)
{
	const UVarrumCombatSubsystem* Subsystem = Get(WorldContextObject);
	return Subsystem ? Subsystem->GetTuning() : SeedTuning();
}

const FVarrumDifficultyRow& UVarrumCombatSubsystem::DifficultyRow(const UObject* WorldContextObject)
{
	const UVarrumCombatSubsystem* Subsystem = Get(WorldContextObject);
	return Subsystem ? Subsystem->GetDifficultyRow() : SeedDifficulty();
}
