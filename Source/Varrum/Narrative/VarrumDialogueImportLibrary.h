// Varrum: The Iron Saint - editor helpers used by Tools/Editor/import_dialogue.py (Python has no string-table write API).
#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "VarrumDialogueImportLibrary.generated.h"

class UStringTable;

UCLASS()
class VARRUM_API UVarrumDialogueImportLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Editor only. Replaces the entries of StringTable with the rows of a CSV (columns Key,SourceString[,Comment...];
	 * extra columns become entry metadata). Returns false outside the editor or on a read error.
	 */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Import")
	static bool ImportStringTableFromCSV(UStringTable* StringTable, const FString& CsvFilePath);

	/** Editor only. Number of entries in a string table (for import checks). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Import")
	static int32 GetStringTableEntryCount(UStringTable* StringTable);
};
