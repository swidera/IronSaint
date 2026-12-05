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
	}
}
