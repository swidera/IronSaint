// Varrum: The Iron Saint - base for every combatant (player, legionary, Thraex, Iron Saint, dummy).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "AbilitySystemInterface.h"
#include "GenericTeamAgentInterface.h"
#include "GameplayTagContainer.h"
#include "Combat/VarrumCombatTypes.h"
#include "VarrumCharacterBase.generated.h"

class UAbilitySystemComponent;
class UGameplayAbility;
class UAnimMontage;
class UVarrumAbilitySystemComponent;
class UVarrumAttributeSet;
class UVarrumWeaponComponent;
class UVarrumCombatData;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FVarrumCharacterDied, AVarrumCharacterBase*, Victim, AActor*, Killer);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FVarrumCharacterDamaged, float, Damage, AActor*, Instigator);

/** An ability granted at startup, optionally bound to an input tag. */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumAbilityGrant
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ability")
	TSubclassOf<UGameplayAbility> Ability;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ability", meta = (Categories = "InputTag"))
	FGameplayTag InputTag;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ability", meta = (ClampMin = 1, ClampMax = 3))
	int32 Level = 1;
};

UCLASS(Abstract)
class VARRUM_API AVarrumCharacterBase : public ACharacter, public IAbilitySystemInterface, public IGenericTeamAgentInterface
{
	GENERATED_BODY()

public:
	AVarrumCharacterBase(const FObjectInitializer& ObjectInitializer);

	// IAbilitySystemInterface
	virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;

	// IGenericTeamAgentInterface
	virtual void SetGenericTeamId(const FGenericTeamId& NewTeamId) override { TeamId = NewTeamId.GetId(); }
	virtual FGenericTeamId GetGenericTeamId() const override { return FGenericTeamId(TeamId); }

	virtual void PossessedBy(AController* NewController) override;
	virtual void Tick(float DeltaSeconds) override;

	UVarrumAbilitySystemComponent* GetVarrumASC() const { return AbilitySystem; }
	const UVarrumAttributeSet* GetAttributeSet() const { return Attributes; }

	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	UVarrumWeaponComponent* GetWeaponComponent() const { return Weapon; }

	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	bool IsDead() const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	bool IsBlocking() const;

	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	float GetHealthFraction() const;

	/** Target used for attack assist (player: lock-on target; AI: its current target). */
	UFUNCTION(BlueprintPure, Category = "Varrum|Combat")
	AActor* GetCombatTarget() const { return CombatTarget.Get(); }

	UFUNCTION(BlueprintCallable, Category = "Varrum|Combat")
	void SetCombatTarget(AActor* NewTarget) { CombatTarget = NewTarget; }

	const FVarrumWeaponImbue& GetWeaponImbue() const { return WeaponImbue; }
	void SetWeaponImbue(const FVarrumWeaponImbue& InImbue) { WeaponImbue = InImbue; }

	// ---- Called by the attribute set / combat statics ----
	virtual void HandleDamageTaken(float Damage, AActor* DamageInstigator, const FGameplayTagContainer& DamageTags);
	void NotifyPoiseBroken() { bPendingStagger = true; }
	void NotifyPoiseDamaged();
	void NotifyStaminaSpent();

	/** Kills immediately (scripted deaths, kill volumes). */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Combat")
	virtual void HandleDeath(AActor* Killer, const FGameplayTagContainer& KillingBlowTags);

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Combat")
	FVarrumCharacterDied OnDied;

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Combat")
	FVarrumCharacterDamaged OnDamaged;

	// ---- Animation content (W10). Empty slots fall back to data-timed behavior. ----
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation")
	TSoftObjectPtr<UAnimMontage> DodgeMontage;

	/** [0] = hit from the front, [1] = hit from behind. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation")
	TArray<TSoftObjectPtr<UAnimMontage>> HitReactMontages;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation")
	TSoftObjectPtr<UAnimMontage> StaggerMontage;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation")
	TSoftObjectPtr<UAnimMontage> BlockedHitMontage;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation")
	TSoftObjectPtr<UAnimMontage> DeathMontage;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Grants DefaultAbilities once. Subclasses add more (spells). */
	virtual void GrantStartupAbilities();
	void InitializeAttributesFromData();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UVarrumAbilitySystemComponent> AbilitySystem;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UVarrumWeaponComponent> Weapon;

	UPROPERTY()
	TObjectPtr<UVarrumAttributeSet> Attributes;

	/** Optional: registers this DA_CombatData with the combat subsystem (else the config path is used). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Data")
	TObjectPtr<UVarrumCombatData> CombatData;

	/** DT_CharacterStats row (e.g. Teren, Halden, Legionary, Thraex, TrainingDummy). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Data")
	FName StatsRowName = TEXT("Teren");

	/** 0 = player side, 1 = arena enemies. 255 = no team. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Team")
	uint8 TeamId = 1;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Abilities")
	TArray<FVarrumAbilityGrant> DefaultAbilities;

private:
	void OnStoneskinTagChanged(const FGameplayTag Tag, int32 NewCount);
	void OnEmberEdgeTagChanged(const FGameplayTag Tag, int32 NewCount);
	void RegenerateResources(float DeltaSeconds);

	TWeakObjectPtr<AActor> CombatTarget;
	FVarrumWeaponImbue WeaponImbue;
	bool bAbilitiesGranted = false;
	bool bPendingStagger = false;
	double LastStaminaSpendTime = -1000.0;
	double LastPoiseDamageTime = -1000.0;
};
