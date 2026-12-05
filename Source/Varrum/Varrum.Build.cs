using UnrealBuildTool;

public class Varrum : ModuleRules
{
	public Varrum(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core", "CoreUObject", "Engine", "InputCore",
			"EnhancedInput",
			"GameplayAbilities", "GameplayTags", "GameplayTasks",
			"AIModule", "StateTreeModule", "GameplayStateTreeModule",
			"MotionWarping",
			"UMG", "Slate", "SlateCore"
		});

		// W4 / core framework: project settings, feedback JSON lines.
		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"DeveloperSettings", "Json", "AssetRegistry"
		});

		// Lets every file include module headers by folder, e.g. "Core/VarrumGameSettings.h".
		PublicIncludePaths.Add(ModuleDirectory);
	}
}
