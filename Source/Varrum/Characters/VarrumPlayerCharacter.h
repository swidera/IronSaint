// Varrum: The Iron Saint - player character: third-person camera, lock-on, Enhanced Input (gamepad first).
#pragma once

#include "CoreMinimal.h"
#include "Characters/VarrumCharacterBase.h"
#include "VarrumPlayerCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UInputAction;
class UInputMappingContext;
class UVarrumCrowdFavorComponent;
struct FInputActionValue;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FVarrumLockOnChanged, AActor*, NewTarget);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FVarrumPlayerSimpleEvent);

/** A spell equipped in one of the four slots. Level = tier (1-3). */
USTRUCT(BlueprintType)
struct VARRUM_API FVarrumSpellSlot
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spell")
	TSubclassOf<UGameplayAbility> Spell;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spell", meta = (ClampMin = 1, ClampMax = 3))
	int32 Tier = 1;
};

UCLASS()
class VARRUM_API AVarrumPlayerCharacter : public AVarrumCharacterBase
{
	GENERATED_BODY()

public:
	AVarrumPlayerCharacter(const FObjectInitializer& ObjectInitializer);

	virtual void Tick(float DeltaSeconds) override;
	virtual void NotifyControllerChanged() override;
	virtual void HandleDeath(AActor* Killer, const FGameplayTagContainer& KillingBlowTags) override;

	UFUNCTION(BlueprintPure, Category = "Varrum|Player")
	AActor* GetLockOnTarget() const { return LockOnTarget.Get(); }

	UFUNCTION(BlueprintCallable, Category = "Varrum|Player")
	void ClearLockOn();

	UFUNCTION(BlueprintPure, Category = "Varrum|Player")
	UVarrumCrowdFavorComponent* GetCrowdFavor() const { return CrowdFavor; }

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Player")
	FVarrumLockOnChanged OnLockOnTargetChanged;

	/** Interact pressed. The quest/dialogue layer binds here (no dependency from combat code). */
	UPROPERTY(BlueprintAssignable, Category = "Varrum|Player")
	FVarrumPlayerSimpleEvent OnInteractPressed;

	/** Feedback key stub: W9 hooks a playtest-note capture here. */
	UPROPERTY(BlueprintAssignable, Category = "Varrum|Player")
	FVarrumPlayerSimpleEvent OnFeedbackPressed;

	// ---- Spells ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spells", meta = (TitleProperty = "Spell"))
	TArray<FVarrumSpellSlot> SpellSlots;

	// ---- Input (assign IMC_Default / IA_* assets; if left empty, a code-built default layout is used) ----
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputMappingContext> DefaultMappingContext;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> MoveAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> LookAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> LightAttackAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> HeavyAttackAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> BlockAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> DodgeAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> LockOnAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> SwitchTargetAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> Spell1Action;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> Spell2Action;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> Spell3Action;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> Spell4Action;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> SwapWeaponAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> InteractAction;
	UPROPERTY(EditDefaultsOnly, Category = "Input") TObjectPtr<UInputAction> FeedbackAction;

	/** Gamepad look speed (degrees per second at full stick). Player setting, not balance. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Input")
	float GamepadLookRate = 160.f;

	/** Mouse look degrees per mouse count. Player setting, not balance. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Input")
	float MouseLookScale = 0.4f;

protected:
	virtual void BeginPlay() override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void GrantStartupAbilities() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<USpringArmComponent> CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCameraComponent> FollowCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UVarrumCrowdFavorComponent> CrowdFavor;

private:
	void EnsureInputAssets();
	void AddMappingContext();

	void Input_Move(const FInputActionValue& Value);
	void Input_Look(const FInputActionValue& Value);
	void Input_LockOn(const FInputActionValue& Value);
	void Input_SwitchTarget(const FInputActionValue& Value);
	void Input_SwitchTargetReleased(const FInputActionValue& Value);
	void Input_Interact(const FInputActionValue& Value);
	void Input_Feedback(const FInputActionValue& Value);
	void Input_AbilityPressed(FGameplayTag InputTag);
	void Input_AbilityReleased(FGameplayTag InputTag);

	AActor* FindLockOnTarget() const;
	void SwitchLockOnTarget(float Direction);
	void SetLockOnTarget(AActor* NewTarget);
	bool HasLineOfSight(const AActor* Target) const;
	void UpdateLockOnCamera(float DeltaSeconds);

	TWeakObjectPtr<AActor> LockOnTarget;
	bool bSwitchStickArmed = true;
};
