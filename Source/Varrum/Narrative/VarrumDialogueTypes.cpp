// Varrum: The Iron Saint - dialogue data types (W4).
#include "Narrative/VarrumDialogueTypes.h"

TArray<FString> FVarrumDialogueLine::SplitCell(const FString& Cell)
{
	TArray<FString> Parts;
	Cell.ParseIntoArray(Parts, TEXT("|"), /*InCullEmpty=*/true);
	for (FString& Part : Parts)
	{
		Part.TrimStartAndEndInline();
	}
	Parts.RemoveAll([](const FString& Part) { return Part.IsEmpty(); });
	return Parts;
}

TArray<FName> FVarrumDialogueLine::GetChoiceIds() const
{
	TArray<FName> Ids;
	for (const FString& Part : SplitCell(Choices))
	{
		Ids.Add(FName(*Part));
	}
	return Ids;
}

TArray<FName> FVarrumDialogueLine::GetSetFlags() const
{
	TArray<FName> Flags;
	for (const FString& Part : SplitCell(SetFlag))
	{
		Flags.Add(FName(*Part));
	}
	return Flags;
}
