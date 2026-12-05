#include "Combat/VarrumAttackTokenSubsystem.h"
#include "Combat/VarrumCombatStatics.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

UVarrumAttackTokenSubsystem* UVarrumAttackTokenSubsystem::Get(const UObject* WorldContextObject)
{
	const UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	return World ? World->GetSubsystem<UVarrumAttackTokenSubsystem>() : nullptr;
}

int32 UVarrumAttackTokenSubsystem::GetMaxTokens() const
{
	return FMath::Max(1, UVarrumCombatSubsystem::DifficultyRow(this).MaxAttackTokens);
}

void UVarrumAttackTokenSubsystem::Prune(TArray<FTokenHolder>& Holders) const
{
	const UWorld* World = GetWorld();
	const double Now = World ? World->GetTimeSeconds() : 0.0;
	const float Timeout = UVarrumCombatSubsystem::Tuning(this).AttackTokenTimeout;
	Holders.RemoveAll([Now, Timeout](const FTokenHolder& Holder)
	{
		return !Holder.Attacker.IsValid()
			|| !UVarrumCombatStatics::IsAlive(Holder.Attacker.Get())
			|| (Timeout > 0.f && Now - Holder.GrantedTime > Timeout);
	});
}

bool UVarrumAttackTokenSubsystem::RequestAttackToken(AActor* Attacker, AActor* Target)
{
	if (!Attacker || !Target)
	{
		return false;
	}
	TArray<FTokenHolder>& Holders = TokensByTarget.FindOrAdd(Target);
	Prune(Holders);

	for (const FTokenHolder& Holder : Holders)
	{
		if (Holder.Attacker.Get() == Attacker)
		{
			return true;
		}
	}
	if (Holders.Num() >= GetMaxTokens())
	{
		return false;
	}
	FTokenHolder& NewHolder = Holders.AddDefaulted_GetRef();
	NewHolder.Attacker = Attacker;
	NewHolder.GrantedTime = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	return true;
}

void UVarrumAttackTokenSubsystem::ReleaseAttackToken(AActor* Attacker)
{
	for (auto It = TokensByTarget.CreateIterator(); It; ++It)
	{
		It.Value().RemoveAll([Attacker](const FTokenHolder& Holder)
		{
			return !Holder.Attacker.IsValid() || Holder.Attacker.Get() == Attacker;
		});
		if (!It.Key().IsValid() || It.Value().Num() == 0)
		{
			It.RemoveCurrent();
		}
	}
}

bool UVarrumAttackTokenSubsystem::HasAttackToken(const AActor* Attacker, const AActor* Target) const
{
	const TArray<FTokenHolder>* Holders = TokensByTarget.Find(const_cast<AActor*>(Target));
	if (!Holders)
	{
		return false;
	}
	for (const FTokenHolder& Holder : *Holders)
	{
		if (Holder.Attacker.Get() == Attacker)
		{
			return true;
		}
	}
	return false;
}

int32 UVarrumAttackTokenSubsystem::GetActiveTokenCount(const AActor* Target) const
{
	const TArray<FTokenHolder>* Holders = TokensByTarget.Find(const_cast<AActor*>(Target));
	if (!Holders)
	{
		return 0;
	}
	int32 Count = 0;
	for (const FTokenHolder& Holder : *Holders)
	{
		Count += Holder.Attacker.IsValid() ? 1 : 0;
	}
	return Count;
}
