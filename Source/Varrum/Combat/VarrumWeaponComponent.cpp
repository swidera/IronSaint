#include "Combat/VarrumWeaponComponent.h"
#include "Combat/VarrumCombatStatics.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Varrum.h"
#include "Animation/AnimMontage.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "DrawDebugHelpers.h"

UVarrumWeaponComponent::UVarrumWeaponComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
	// After animation has posed the sockets this frame.
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
}

void UVarrumWeaponComponent::BeginPlay()
{
	Super::BeginPlay();
	if (Loadout.Num() > 0 && EquippedRowName.IsNone())
	{
		LoadoutIndex = 0;
		EquipWeapon(Loadout[0]);
	}
}

const FVarrumWeaponRow* UVarrumWeaponComponent::GetEquippedRow() const
{
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(this);
	return Subsystem ? Subsystem->FindWeapon(EquippedRowName) : nullptr;
}

const TArray<FName>* UVarrumWeaponComponent::GetAttackSteps(EVarrumAttackKind Kind) const
{
	const FVarrumWeaponRow* Row = GetEquippedRow();
	if (!Row)
	{
		return nullptr;
	}
	return Kind == EVarrumAttackKind::Light ? &Row->LightComboSteps : &Row->HeavySteps;
}

FName UVarrumWeaponComponent::GetNextLoadoutRowName() const
{
	if (Loadout.Num() < 2)
	{
		return NAME_None;
	}
	const int32 Next = (FMath::Max(LoadoutIndex, 0) + 1) % Loadout.Num();
	return Loadout[Next];
}

bool UVarrumWeaponComponent::CycleWeapon()
{
	if (Loadout.Num() < 2)
	{
		return false;
	}
	LoadoutIndex = (FMath::Max(LoadoutIndex, 0) + 1) % Loadout.Num();
	return EquipWeapon(Loadout[LoadoutIndex]);
}

UStaticMeshComponent* UVarrumWeaponComponent::SpawnWeaponMesh(const TSoftObjectPtr<UStaticMesh>& MeshRef, FName Socket)
{
	ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (!Character || MeshRef.IsNull())
	{
		return nullptr;
	}
	UStaticMesh* Mesh = MeshRef.LoadSynchronous();
	if (!Mesh)
	{
		return nullptr;
	}
	UStaticMeshComponent* Component = NewObject<UStaticMeshComponent>(Character);
	Component->SetStaticMesh(Mesh);
	Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Component->SetGenerateOverlapEvents(false);
	Component->SetupAttachment(Character->GetMesh(), Socket);
	Component->RegisterComponent();
	return Component;
}

void UVarrumWeaponComponent::PreloadMontages(const FVarrumWeaponRow& Row)
{
	LoadedMontages.Reset();
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(this);
	if (!Subsystem)
	{
		return;
	}
	auto LoadSteps = [this, Subsystem](const TArray<FName>& Steps)
	{
		for (const FName& StepName : Steps)
		{
			if (const FVarrumAttackStepRow* Step = Subsystem->FindAttackStep(StepName))
			{
				if (UAnimMontage* Montage = Step->Montage.LoadSynchronous())
				{
					LoadedMontages.Add(Montage);
				}
			}
			else
			{
				UE_LOG(LogVarrum, Warning, TEXT("Weapon %s: attack step row %s missing"), *EquippedRowName.ToString(), *StepName.ToString());
			}
		}
	};
	LoadSteps(Row.LightComboSteps);
	LoadSteps(Row.HeavySteps);
	if (UAnimMontage* Swap = Row.SwapInMontage.LoadSynchronous())
	{
		LoadedMontages.Add(Swap);
	}
}

bool UVarrumWeaponComponent::EquipWeapon(FName WeaponRow)
{
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(this);
	const FVarrumWeaponRow* Row = Subsystem ? Subsystem->FindWeapon(WeaponRow) : nullptr;
	if (!Row)
	{
		UE_LOG(LogVarrum, Warning, TEXT("EquipWeapon: no DT_Weapons row %s"), *WeaponRow.ToString());
		return false;
	}

	EndHitWindow();
	if (MainHandMeshComponent)
	{
		MainHandMeshComponent->DestroyComponent();
		MainHandMeshComponent = nullptr;
	}
	if (OffHandMeshComponent)
	{
		OffHandMeshComponent->DestroyComponent();
		OffHandMeshComponent = nullptr;
	}

	EquippedRowName = WeaponRow;
	const int32 FoundIndex = Loadout.IndexOfByKey(WeaponRow);
	if (FoundIndex != INDEX_NONE)
	{
		LoadoutIndex = FoundIndex;
	}

	MainHandMeshComponent = SpawnWeaponMesh(Row->MainHandMesh, Row->MainHandSocket);
	OffHandMeshComponent = SpawnWeaponMesh(Row->OffHandMesh, Row->OffHandSocket);
	PreloadMontages(*Row);

	OnWeaponEquipped.Broadcast(EquippedRowName, Row->Family);
	return true;
}

UAnimMontage* UVarrumWeaponComponent::ResolveMontage(const TSoftObjectPtr<UAnimMontage>& Montage)
{
	if (Montage.IsNull())
	{
		return nullptr;
	}
	if (UAnimMontage* Loaded = Montage.Get())
	{
		return Loaded;
	}
	// Not preloaded (e.g. a character-level montage): load now and keep it.
	UAnimMontage* Loaded = Montage.LoadSynchronous();
	if (Loaded)
	{
		LoadedMontages.AddUnique(Loaded);
	}
	return Loaded;
}

void UVarrumWeaponComponent::GetBladePoints(FVector& OutStart, FVector& OutEnd) const
{
	const FVarrumWeaponRow* Row = GetEquippedRow();
	if (MainHandMeshComponent && Row
		&& MainHandMeshComponent->DoesSocketExist(Row->TraceStartSocket)
		&& MainHandMeshComponent->DoesSocketExist(Row->TraceEndSocket))
	{
		OutStart = MainHandMeshComponent->GetSocketLocation(Row->TraceStartSocket);
		OutEnd = MainHandMeshComponent->GetSocketLocation(Row->TraceEndSocket);
		return;
	}

	// Fallback for stand-in poses / missing meshes: a blade straight out in front of the hand.
	const AActor* Owner = GetOwner();
	const ACharacter* Character = Cast<ACharacter>(Owner);
	const USkeletalMeshComponent* Mesh = Character ? Character->GetMesh() : nullptr;
	const FName HandSocket = Row ? Row->MainHandSocket : FName(TEXT("weapon_r"));
	const float Length = Row ? Row->FallbackTraceLength : 120.f;

	OutStart = (Mesh && Mesh->DoesSocketExist(HandSocket)) ? Mesh->GetSocketLocation(HandSocket) : Owner->GetActorLocation();
	OutEnd = OutStart + Owner->GetActorForwardVector() * Length;
}

void UVarrumWeaponComponent::BeginHitWindow()
{
	HitThisWindow.Reset();
	bWindowActive = true;
	bHasLastTip = false;
	SetComponentTickEnabled(true);
	TraceBlade();
}

void UVarrumWeaponComponent::EndHitWindow()
{
	if (!bWindowActive)
	{
		return;
	}
	TraceBlade();
	bWindowActive = false;
	bHasLastTip = false;
	HitThisWindow.Reset();
	SetComponentTickEnabled(false);
}

void UVarrumWeaponComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (bWindowActive)
	{
		TraceBlade();
	}
}

void UVarrumWeaponComponent::TraceBlade()
{
	if (!GetOwner())
	{
		return;
	}
	const FVarrumWeaponRow* Row = GetEquippedRow();
	const float Radius = Row ? Row->TraceRadius : 12.f;

	FVector Start, End;
	GetBladePoints(Start, End);
	SweepSegment(Start, End, Radius);
	if (bHasLastTip)
	{
		// Covers fast swings between frames.
		SweepSegment(LastTip, End, Radius);
	}
	LastTip = End;
	bHasLastTip = true;
}

void UVarrumWeaponComponent::SweepSegment(const FVector& From, const FVector& To, float Radius)
{
	UWorld* World = GetWorld();
	AActor* Owner = GetOwner();
	if (!World || !Owner)
	{
		return;
	}

	TArray<FHitResult> Hits;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(VarrumWeaponTrace), false, Owner);
	World->SweepMultiByObjectType(Hits, From, To, FQuat::Identity, FCollisionObjectQueryParams(ECC_Pawn),
		FCollisionShape::MakeSphere(Radius), Params);

#if ENABLE_DRAW_DEBUG
	if (bDebugDrawTrace)
	{
		DrawDebugCapsule(World, (From + To) * 0.5f, (To - From).Size() * 0.5f + Radius, Radius,
			FRotationMatrix::MakeFromZ(To - From).ToQuat(), Hits.Num() > 0 ? FColor::Red : FColor::Green, false, 0.5f);
	}
#endif

	for (const FHitResult& Hit : Hits)
	{
		AActor* Target = Hit.GetActor();
		if (!Target || Target == Owner || HitThisWindow.Contains(Target) || !UVarrumCombatStatics::IsHostile(Owner, Target))
		{
			continue;
		}
		HitThisWindow.Add(Target);
		const EVarrumHitResult Result = UVarrumCombatStatics::ResolveMeleeHit(Owner, Target, Hit, AttackParams);
		if (Result != EVarrumHitResult::None)
		{
			OnWeaponHit.Broadcast(Target, Result);
		}
	}
}
