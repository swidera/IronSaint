// Varrum: The Iron Saint - equips weapon rows on the shared skeleton and runs the hit-window trace.
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Combat/VarrumCombatTypes.h"
#include "VarrumWeaponComponent.generated.h"

class UStaticMeshComponent;
class UAnimMontage;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FVarrumWeaponEquipped, FName, WeaponRow, EVarrumWeaponFamily, Family);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FVarrumWeaponHit, AActor*, Target, EVarrumHitResult, Result);

UCLASS(ClassGroup = (Varrum), meta = (BlueprintSpawnableComponent))
class VARRUM_API UVarrumWeaponComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UVarrumWeaponComponent();

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** DT_Weapons row names this character carries (content setup, e.g. Gladius_Common, Sicae_Common). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weapon")
	TArray<FName> Loadout;

	UFUNCTION(BlueprintCallable, Category = "Varrum|Weapon")
	bool EquipWeapon(FName WeaponRow);

	/** Equips the next loadout entry. Returns false if there is nothing to swap to. */
	UFUNCTION(BlueprintCallable, Category = "Varrum|Weapon")
	bool CycleWeapon();

	UFUNCTION(BlueprintPure, Category = "Varrum|Weapon")
	FName GetEquippedRowName() const { return EquippedRowName; }

	UFUNCTION(BlueprintPure, Category = "Varrum|Weapon")
	FName GetNextLoadoutRowName() const;

	const FVarrumWeaponRow* GetEquippedRow() const;
	const TArray<FName>* GetAttackSteps(EVarrumAttackKind Kind) const;

	/** Returns the montage if it is set and loaded (preloaded on equip). */
	UAnimMontage* ResolveMontage(const TSoftObjectPtr<UAnimMontage>& Montage);

	// ---- Hit window (driven by UAnimNotifyState_VarrumHitWindow or by the ability's fallback timers) ----
	void SetAttackParams(const FVarrumAttackParams& InParams) { AttackParams = InParams; }
	const FVarrumAttackParams& GetAttackParams() const { return AttackParams; }

	UFUNCTION(BlueprintCallable, Category = "Varrum|Weapon")
	void BeginHitWindow();

	UFUNCTION(BlueprintCallable, Category = "Varrum|Weapon")
	void EndHitWindow();

	UFUNCTION(BlueprintPure, Category = "Varrum|Weapon")
	bool IsHitWindowActive() const { return bWindowActive; }

	/** Called by the anim notify; ignored while the current step uses data-timed fallback windows. */
	void BeginHitWindowFromNotify() { if (bAcceptNotifyWindows) { BeginHitWindow(); } }
	void EndHitWindowFromNotify() { if (bAcceptNotifyWindows) { EndHitWindow(); } }
	void SetAcceptNotifyWindows(bool bAccept) { bAcceptNotifyWindows = bAccept; }

	UPROPERTY(BlueprintAssignable, Category = "Varrum|Weapon")
	FVarrumWeaponEquipped OnWeaponEquipped;

	/** For impact SFX/VFX (W8) and hit-stop. */
	UPROPERTY(BlueprintAssignable, Category = "Varrum|Weapon")
	FVarrumWeaponHit OnWeaponHit;

	/** Draw the trace in PIE. */
	UPROPERTY(EditAnywhere, Category = "Debug")
	bool bDebugDrawTrace = false;

private:
	void GetBladePoints(FVector& OutStart, FVector& OutEnd) const;
	void TraceBlade();
	void SweepSegment(const FVector& From, const FVector& To, float Radius);
	UStaticMeshComponent* SpawnWeaponMesh(const TSoftObjectPtr<UStaticMesh>& MeshRef, FName Socket);
	void PreloadMontages(const FVarrumWeaponRow& Row);

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> MainHandMeshComponent;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> OffHandMeshComponent;

	/** Keeps the equipped weapon's montages resident. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<UAnimMontage>> LoadedMontages;

	FName EquippedRowName;
	int32 LoadoutIndex = INDEX_NONE;

	FVarrumAttackParams AttackParams;
	bool bWindowActive = false;
	bool bAcceptNotifyWindows = true;
	bool bHasLastTip = false;
	FVector LastTip = FVector::ZeroVector;
	TSet<TWeakObjectPtr<AActor>> HitThisWindow;
};
