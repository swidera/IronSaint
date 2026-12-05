// Varrum: The Iron Saint - checkpoint save data.
#include "Core/VarrumSaveGame.h"
#include "Varrum.h"

bool UVarrumSaveGame::MigrateToLatest()
{
	if (SaveVersion > EVarrumSaveVersion::Latest)
	{
		UE_LOG(LogVarrum, Warning, TEXT("Checkpoint save version %d is newer than this build (%d); ignoring it."),
			SaveVersion, static_cast<int32>(EVarrumSaveVersion::Latest));
		return false;
	}
	if (SaveVersion < EVarrumSaveVersion::Initial)
	{
		UE_LOG(LogVarrum, Warning, TEXT("Checkpoint save has invalid version %d; ignoring it."), SaveVersion);
		return false;
	}

	// Migration steps go here, one per version, in order. Example for a future version 2:
	// if (SaveVersion < EVarrumSaveVersion::AddedSomething) { /* fill new fields */ SaveVersion = EVarrumSaveVersion::AddedSomething; }

	SaveVersion = EVarrumSaveVersion::Latest;
	return true;
}
