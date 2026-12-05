// Varrum: The Iron Saint - editor import helpers.
#include "Narrative/VarrumDialogueImportLibrary.h"
#include "Internationalization/StringTable.h"
#include "Internationalization/StringTableCore.h"
#include "Misc/Paths.h"
#include "Varrum.h"

bool UVarrumDialogueImportLibrary::ImportStringTableFromCSV(UStringTable* StringTable, const FString& CsvFilePath)
{
#if WITH_EDITOR
	if (!StringTable || !FPaths::FileExists(CsvFilePath))
	{
		UE_LOG(LogVarrum, Error, TEXT("ImportStringTableFromCSV: missing table or file %s"), *CsvFilePath);
		return false;
	}
	StringTable->Modify();
	FStringTableRef Table = StringTable->GetMutableStringTable();
	Table->ClearSourceStrings();
	const bool bOk = Table->ImportStringsFromCSVFile(CsvFilePath);
	StringTable->MarkPackageDirty();
	UE_LOG(LogVarrum, Log, TEXT("Imported %s into %s: %s"), *CsvFilePath, *StringTable->GetPathName(), bOk ? TEXT("ok") : TEXT("FAILED"));
	return bOk;
#else
	return false;
#endif
}

int32 UVarrumDialogueImportLibrary::GetStringTableEntryCount(UStringTable* StringTable)
{
	if (!StringTable)
	{
		return 0;
	}
	int32 Count = 0;
	StringTable->GetStringTable()->EnumerateSourceStrings([&Count](const FString& Key, const FString& Source)
	{
		++Count;
		return true; // continue
	});
	return Count;
}
