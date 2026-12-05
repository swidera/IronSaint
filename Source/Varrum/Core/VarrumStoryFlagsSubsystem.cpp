// Varrum: The Iron Saint - named story flags and counters.
#include "Core/VarrumStoryFlagsSubsystem.h"
#include "Engine/GameInstance.h"
#include "Kismet/GameplayStatics.h"
#include "Varrum.h"

UVarrumStoryFlagsSubsystem* UVarrumStoryFlagsSubsystem::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UVarrumStoryFlagsSubsystem>() : nullptr;
}

void UVarrumStoryFlagsSubsystem::SetFlag(FName Flag)
{
	if (Flag.IsNone())
	{
		return;
	}
	bool bAlreadySet = false;
	Flags.Add(Flag, &bAlreadySet);
	if (!bAlreadySet)
	{
		UE_LOG(LogVarrum, Log, TEXT("Flag set: %s"), *Flag.ToString());
		BroadcastFlag(Flag, true);
	}
}

void UVarrumStoryFlagsSubsystem::ClearFlag(FName Flag)
{
	if (Flags.Remove(Flag) > 0)
	{
		UE_LOG(LogVarrum, Log, TEXT("Flag cleared: %s"), *Flag.ToString());
		BroadcastFlag(Flag, false);
	}
}

void UVarrumStoryFlagsSubsystem::SetFlagValue(FName Flag, bool bValue)
{
	if (bValue)
	{
		SetFlag(Flag);
	}
	else
	{
		ClearFlag(Flag);
	}
}

bool UVarrumStoryFlagsSubsystem::HasFlag(FName Flag) const
{
	return !Flag.IsNone() && Flags.Contains(Flag);
}

bool UVarrumStoryFlagsSubsystem::EvaluateRequirement(const FString& Expression) const
{
	TArray<FString> Terms;
	Expression.ParseIntoArray(Terms, TEXT("|"), true);
	for (FString Term : Terms)
	{
		Term.TrimStartAndEndInline();
		if (Term.IsEmpty())
		{
			continue;
		}
		const bool bNegated = Term.StartsWith(TEXT("!"));
		if (bNegated)
		{
			Term.RightChopInline(1);
			Term.TrimStartInline();
		}
		const bool bHas = HasFlag(FName(*Term));
		if (bHas == bNegated)
		{
			return false;
		}
	}
	return true;
}

void UVarrumStoryFlagsSubsystem::SetFlagsFromString(const FString& Expression)
{
	TArray<FString> Terms;
	Expression.ParseIntoArray(Terms, TEXT("|"), true);
	for (FString Term : Terms)
	{
		Term.TrimStartAndEndInline();
		if (!Term.IsEmpty())
		{
			SetFlag(FName(*Term));
		}
	}
}

TArray<FName> UVarrumStoryFlagsSubsystem::GetAllFlags() const
{
	TArray<FName> Result = Flags.Array();
	Result.Sort(FNameLexicalLess());
	return Result;
}

int32 UVarrumStoryFlagsSubsystem::GetCounter(FName Counter) const
{
	const int32* Found = Counters.Find(Counter);
	return Found ? *Found : 0;
}

void UVarrumStoryFlagsSubsystem::SetCounter(FName Counter, int32 Value)
{
	if (Counter.IsNone())
	{
		return;
	}
	const int32 OldValue = GetCounter(Counter);
	if (OldValue == Value && Counters.Contains(Counter))
	{
		return;
	}
	Counters.Add(Counter, Value);
	UE_LOG(LogVarrum, Log, TEXT("Counter %s: %d -> %d"), *Counter.ToString(), OldValue, Value);
	OnCounterChanged.Broadcast(Counter, OldValue, Value);
}

int32 UVarrumStoryFlagsSubsystem::AddToCounter(FName Counter, int32 Delta)
{
	const int32 NewValue = GetCounter(Counter) + Delta;
	SetCounter(Counter, NewValue);
	return NewValue;
}

FVarrumStoryFlagsSnapshot UVarrumStoryFlagsSubsystem::MakeSnapshot() const
{
	FVarrumStoryFlagsSnapshot Snapshot;
	Snapshot.Flags = GetAllFlags();
	Snapshot.Counters = Counters;
	return Snapshot;
}

void UVarrumStoryFlagsSubsystem::RestoreSnapshot(const FVarrumStoryFlagsSnapshot& Snapshot)
{
	const TSet<FName> OldFlags = Flags;
	const TMap<FName, int32> OldCounters = Counters;

	Flags.Reset();
	for (const FName& Flag : Snapshot.Flags)
	{
		if (!Flag.IsNone())
		{
			Flags.Add(Flag);
		}
	}
	Counters = Snapshot.Counters;

	for (const FName& Flag : OldFlags)
	{
		if (!Flags.Contains(Flag))
		{
			BroadcastFlag(Flag, false);
		}
	}
	for (const FName& Flag : Flags)
	{
		if (!OldFlags.Contains(Flag))
		{
			BroadcastFlag(Flag, true);
		}
	}
	for (const TPair<FName, int32>& Pair : Counters)
	{
		const int32* Old = OldCounters.Find(Pair.Key);
		const int32 OldValue = Old ? *Old : 0;
		if (OldValue != Pair.Value)
		{
			OnCounterChanged.Broadcast(Pair.Key, OldValue, Pair.Value);
		}
	}
	for (const TPair<FName, int32>& Pair : OldCounters)
	{
		if (!Counters.Contains(Pair.Key) && Pair.Value != 0)
		{
			OnCounterChanged.Broadcast(Pair.Key, Pair.Value, 0);
		}
	}
	UE_LOG(LogVarrum, Log, TEXT("Story flags restored: %d flags, %d counters"), Flags.Num(), Counters.Num());
}

void UVarrumStoryFlagsSubsystem::ClearAll()
{
	RestoreSnapshot(FVarrumStoryFlagsSnapshot());
}

FString UVarrumStoryFlagsSubsystem::DescribeState() const
{
	FString Out = FString::Printf(TEXT("Flags (%d):"), Flags.Num());
	for (const FName& Flag : GetAllFlags())
	{
		Out += FString::Printf(TEXT("\n  %s"), *Flag.ToString());
	}
	Out += FString::Printf(TEXT("\nCounters (%d):"), Counters.Num());
	for (const TPair<FName, int32>& Pair : Counters)
	{
		Out += FString::Printf(TEXT("\n  %s = %d"), *Pair.Key.ToString(), Pair.Value);
	}
	return Out;
}

void UVarrumStoryFlagsSubsystem::BroadcastFlag(FName Flag, bool bIsSet)
{
	OnFlagChangedNative.Broadcast(Flag, bIsSet);
	OnFlagChanged.Broadcast(Flag, bIsSet);
}
