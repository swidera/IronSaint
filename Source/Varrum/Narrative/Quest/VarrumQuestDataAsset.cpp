// Varrum: The Iron Saint - quest data asset.
#include "Narrative/Quest/VarrumQuestDataAsset.h"

#if WITH_EDITOR
#include "Misc/DataValidation.h"
#endif

FName UVarrumQuestDataAsset::GetStartedFlag() const
{
	return FName(*FString::Printf(TEXT("Q_%s_Started"), *QuestId.ToString()));
}

FName UVarrumQuestDataAsset::GetCompleteFlag() const
{
	return FName(*FString::Printf(TEXT("Q_%s_Complete"), *QuestId.ToString()));
}

const FVarrumQuestStep* UVarrumQuestDataAsset::FindStep(FName StepId) const
{
	return Steps.FindByPredicate([StepId](const FVarrumQuestStep& Step) { return Step.StepId == StepId; });
}

TArray<FName> UVarrumQuestDataAsset::GetStartStepIds() const
{
	if (StartSteps.Num() > 0)
	{
		return StartSteps;
	}
	TArray<FName> Result;
	if (Steps.Num() > 0)
	{
		Result.Add(Steps[0].StepId);
	}
	return Result;
}

FPrimaryAssetId UVarrumQuestDataAsset::GetPrimaryAssetId() const
{
	return FPrimaryAssetId(TEXT("VarrumQuest"), QuestId.IsNone() ? GetFName() : QuestId);
}

#if WITH_EDITOR
EDataValidationResult UVarrumQuestDataAsset::IsDataValid(FDataValidationContext& Context) const
{
	EDataValidationResult Result = Super::IsDataValid(Context);

	if (QuestId.IsNone())
	{
		Context.AddError(FText::FromString(TEXT("QuestId is empty.")));
		Result = EDataValidationResult::Invalid;
	}

	TSet<FName> Seen;
	for (const FVarrumQuestStep& Step : Steps)
	{
		if (Step.StepId.IsNone() || Seen.Contains(Step.StepId))
		{
			Context.AddError(FText::FromString(FString::Printf(TEXT("Step id '%s' is empty or duplicated."), *Step.StepId.ToString())));
			Result = EDataValidationResult::Invalid;
		}
		Seen.Add(Step.StepId);

		if (Step.JournalKey.IsEmpty())
		{
			Context.AddWarning(FText::FromString(FString::Printf(TEXT("Step '%s' has no journal key."), *Step.StepId.ToString())));
		}
		if (Step.CompletionFlag.IsNone())
		{
			Context.AddWarning(FText::FromString(FString::Printf(TEXT("Step '%s' has no completion flag; it can never complete."), *Step.StepId.ToString())));
		}
	}

	for (const FVarrumQuestStep& Step : Steps)
	{
		for (const FName& Next : Step.NextSteps)
		{
			if (!Seen.Contains(Next))
			{
				Context.AddError(FText::FromString(FString::Printf(TEXT("Step '%s' links to missing step '%s'."), *Step.StepId.ToString(), *Next.ToString())));
				Result = EDataValidationResult::Invalid;
			}
		}
	}
	for (const FName& Start : StartSteps)
	{
		if (!Seen.Contains(Start))
		{
			Context.AddError(FText::FromString(FString::Printf(TEXT("Start step '%s' does not exist."), *Start.ToString())));
			Result = EDataValidationResult::Invalid;
		}
	}
	return Result;
}
#endif
