#include "Characters/VarrumPlayerCharacter.h"
#include "Combat/VarrumAbilitySystemComponent.h"
#include "Combat/VarrumCombatStatics.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumGameplayTags.h"
#include "Combat/Abilities/VarrumGA_Defense.h"
#include "Combat/Abilities/VarrumGA_MeleeAttack.h"
#include "Favor/VarrumCrowdFavorComponent.h"
#include "Spells/VarrumSpellAbilities.h"
#include "Varrum.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputCoreTypes.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"

AVarrumPlayerCharacter::AVarrumPlayerCharacter(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	TeamId = 0;
	StatsRowName = TEXT("Teren");

	// Third-person, over-the-shoulder camera (God of War 2018 framing). Tune on the BP.
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;
	if (UCharacterMovementComponent* Movement = GetCharacterMovement())
	{
		Movement->bOrientRotationToMovement = true;
		Movement->RotationRate = FRotator(0.f, 720.f, 0.f);
	}

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 320.f;
	CameraBoom->SocketOffset = FVector(0.f, 55.f, 65.f);
	CameraBoom->bUsePawnControlRotation = true;
	CameraBoom->bEnableCameraLag = true;
	CameraBoom->CameraLagSpeed = 12.f;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;

	CrowdFavor = CreateDefaultSubobject<UVarrumCrowdFavorComponent>(TEXT("CrowdFavor"));

	auto AddGrant = [this](TSubclassOf<UGameplayAbility> Ability, const FGameplayTag& InputTag)
	{
		FVarrumAbilityGrant Grant;
		Grant.Ability = Ability;
		Grant.InputTag = InputTag;
		DefaultAbilities.Add(Grant);
	};
	AddGrant(UVarrumGA_LightAttack::StaticClass(), VarrumTags::InputTag_LightAttack);
	AddGrant(UVarrumGA_HeavyAttack::StaticClass(), VarrumTags::InputTag_HeavyAttack);
	AddGrant(UVarrumGA_Block::StaticClass(), VarrumTags::InputTag_Block);
	AddGrant(UVarrumGA_Dodge::StaticClass(), VarrumTags::InputTag_Dodge);
	AddGrant(UVarrumGA_SwapWeapon::StaticClass(), VarrumTags::InputTag_SwapWeapon);

	// Practice-yard loadout: the four tier-1 spells.
	const TSubclassOf<UGameplayAbility> DefaultSpells[] = {
		UVarrumGA_Stoneskin::StaticClass(), UVarrumGA_TidalLash::StaticClass(),
		UVarrumGA_GaleStep::StaticClass(), UVarrumGA_EmberEdge::StaticClass() };
	for (const TSubclassOf<UGameplayAbility>& Spell : DefaultSpells)
	{
		FVarrumSpellSlot& Slot = SpellSlots.AddDefaulted_GetRef();
		Slot.Spell = Spell;
		Slot.Tier = 1;
	}
}

void AVarrumPlayerCharacter::BeginPlay()
{
	Super::BeginPlay();
	EnsureInputAssets();
	AddMappingContext();
}

void AVarrumPlayerCharacter::GrantStartupAbilities()
{
	Super::GrantStartupAbilities();

	const FGameplayTag SlotTags[] = { VarrumTags::InputTag_Spell1, VarrumTags::InputTag_Spell2, VarrumTags::InputTag_Spell3, VarrumTags::InputTag_Spell4 };
	for (int32 Index = 0; Index < SpellSlots.Num() && Index < static_cast<int32>(UE_ARRAY_COUNT(SlotTags)); ++Index)
	{
		GetVarrumASC()->GrantAbilityWithInput(SpellSlots[Index].Spell, SpellSlots[Index].Tier, SlotTags[Index]);
	}
}

// =====================================================================================
// Input
// =====================================================================================

void AVarrumPlayerCharacter::EnsureInputAssets()
{
	if (DefaultMappingContext)
	{
		return;
	}

	// No IMC assigned: build the default gamepad-first layout in code so the practice yard is
	// playable before input assets exist. Designers replace this by assigning IMC_Default / IA_*.
	UE_LOG(LogVarrum, Log, TEXT("%s: no DefaultMappingContext; using the code-built default layout."), *GetName());

	auto MakeAction = [this](const TCHAR* Name, EInputActionValueType Type) -> UInputAction*
	{
		UInputAction* Action = NewObject<UInputAction>(this, FName(Name));
		Action->ValueType = Type;
		return Action;
	};
	auto OrMake = [&MakeAction](TObjectPtr<UInputAction>& Slot, const TCHAR* Name, EInputActionValueType Type)
	{
		if (!Slot)
		{
			Slot = MakeAction(Name, Type);
		}
	};

	OrMake(MoveAction, TEXT("IA_Move"), EInputActionValueType::Axis2D);
	OrMake(LookAction, TEXT("IA_Look"), EInputActionValueType::Axis2D);
	OrMake(LightAttackAction, TEXT("IA_LightAttack"), EInputActionValueType::Boolean);
	OrMake(HeavyAttackAction, TEXT("IA_HeavyAttack"), EInputActionValueType::Boolean);
	OrMake(BlockAction, TEXT("IA_Block"), EInputActionValueType::Boolean);
	OrMake(DodgeAction, TEXT("IA_Dodge"), EInputActionValueType::Boolean);
	OrMake(LockOnAction, TEXT("IA_LockOn"), EInputActionValueType::Boolean);
	OrMake(SwitchTargetAction, TEXT("IA_SwitchTarget"), EInputActionValueType::Axis1D);
	OrMake(Spell1Action, TEXT("IA_Spell1"), EInputActionValueType::Boolean);
	OrMake(Spell2Action, TEXT("IA_Spell2"), EInputActionValueType::Boolean);
	OrMake(Spell3Action, TEXT("IA_Spell3"), EInputActionValueType::Boolean);
	OrMake(Spell4Action, TEXT("IA_Spell4"), EInputActionValueType::Boolean);
	OrMake(SwapWeaponAction, TEXT("IA_SwapWeapon"), EInputActionValueType::Boolean);
	OrMake(InteractAction, TEXT("IA_Interact"), EInputActionValueType::Boolean);
	OrMake(FeedbackAction, TEXT("IA_Feedback"), EInputActionValueType::Boolean);

	UInputMappingContext* Context = NewObject<UInputMappingContext>(this, TEXT("IMC_VarrumFallback"));
	DefaultMappingContext = Context;

	auto Map = [Context](UInputAction* Action, const FKey& Key) -> FEnhancedActionKeyMapping&
	{
		return Context->MapKey(Action, Key);
	};

	// Move: left stick / WASD.
	Map(MoveAction, EKeys::Gamepad_Left2D).Modifiers.Add(NewObject<UInputModifierDeadZone>(Context));
	Map(MoveAction, EKeys::W).Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(Context));
	{
		FEnhancedActionKeyMapping& Back = Map(MoveAction, EKeys::S);
		Back.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(Context));
		Back.Modifiers.Add(NewObject<UInputModifierNegate>(Context));
	}
	Map(MoveAction, EKeys::A).Modifiers.Add(NewObject<UInputModifierNegate>(Context));
	Map(MoveAction, EKeys::D);

	// Look: right stick (scaled to degrees/second) / mouse.
	{
		FEnhancedActionKeyMapping& Stick = Map(LookAction, EKeys::Gamepad_Right2D);
		Stick.Modifiers.Add(NewObject<UInputModifierDeadZone>(Context));
		UInputModifierScalar* Rate = NewObject<UInputModifierScalar>(Context);
		Rate->Scalar = FVector(GamepadLookRate, GamepadLookRate, 1.f);
		Stick.Modifiers.Add(Rate);
		Stick.Modifiers.Add(NewObject<UInputModifierScaleByDeltaTime>(Context));
	}
	{
		FEnhancedActionKeyMapping& Mouse = Map(LookAction, EKeys::Mouse2D);
		UInputModifierScalar* Sensitivity = NewObject<UInputModifierScalar>(Context);
		Sensitivity->Scalar = FVector(MouseLookScale, MouseLookScale, 1.f);
		Mouse.Modifiers.Add(Sensitivity);
	}

	// Combat (God of War 2018 layout): R1 light, R2 heavy, L1 block, Cross dodge, R3 lock-on.
	Map(LightAttackAction, EKeys::Gamepad_RightShoulder);
	Map(LightAttackAction, EKeys::LeftMouseButton);
	Map(HeavyAttackAction, EKeys::Gamepad_RightTrigger);
	Map(HeavyAttackAction, EKeys::RightMouseButton);
	Map(BlockAction, EKeys::Gamepad_LeftShoulder);
	Map(BlockAction, EKeys::LeftShift);
	Map(DodgeAction, EKeys::Gamepad_FaceButton_Bottom);
	Map(DodgeAction, EKeys::SpaceBar);
	Map(LockOnAction, EKeys::Gamepad_RightThumbstick);
	Map(LockOnAction, EKeys::MiddleMouseButton);
	Map(SwitchTargetAction, EKeys::Gamepad_RightX);
	Map(SwitchTargetAction, EKeys::MouseWheelAxis);

	// Spells on the d-pad / number keys.
	Map(Spell1Action, EKeys::Gamepad_DPad_Up);
	Map(Spell1Action, EKeys::One);
	Map(Spell2Action, EKeys::Gamepad_DPad_Right);
	Map(Spell2Action, EKeys::Two);
	Map(Spell3Action, EKeys::Gamepad_DPad_Down);
	Map(Spell3Action, EKeys::Three);
	Map(Spell4Action, EKeys::Gamepad_DPad_Left);
	Map(Spell4Action, EKeys::Four);

	Map(SwapWeaponAction, EKeys::Gamepad_FaceButton_Left);
	Map(SwapWeaponAction, EKeys::Q);
	Map(InteractAction, EKeys::Gamepad_FaceButton_Top);
	Map(InteractAction, EKeys::E);
	// FeedbackAction is left unmapped: UVarrumFeedbackSubsystem (Debug) already owns F9 / View.
}

void AVarrumPlayerCharacter::AddMappingContext()
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || !DefaultMappingContext)
	{
		return;
	}
	if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
	{
		if (!Subsystem->HasMappingContext(DefaultMappingContext))
		{
			Subsystem->AddMappingContext(DefaultMappingContext, 0);
		}
	}
}

void AVarrumPlayerCharacter::NotifyControllerChanged()
{
	Super::NotifyControllerChanged();
	EnsureInputAssets();
	AddMappingContext();
}

void AVarrumPlayerCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	EnsureInputAssets();

	UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!Input)
	{
		UE_LOG(LogVarrum, Error, TEXT("AVarrumPlayerCharacter needs EnhancedInputComponent as the default input component class."));
		return;
	}

	Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AVarrumPlayerCharacter::Input_Move);
	Input->BindAction(LookAction, ETriggerEvent::Triggered, this, &AVarrumPlayerCharacter::Input_Look);
	Input->BindAction(LockOnAction, ETriggerEvent::Started, this, &AVarrumPlayerCharacter::Input_LockOn);
	Input->BindAction(SwitchTargetAction, ETriggerEvent::Triggered, this, &AVarrumPlayerCharacter::Input_SwitchTarget);
	Input->BindAction(SwitchTargetAction, ETriggerEvent::Completed, this, &AVarrumPlayerCharacter::Input_SwitchTargetReleased);
	Input->BindAction(InteractAction, ETriggerEvent::Started, this, &AVarrumPlayerCharacter::Input_Interact);
	Input->BindAction(FeedbackAction, ETriggerEvent::Started, this, &AVarrumPlayerCharacter::Input_Feedback);

	auto BindAbility = [this, Input](UInputAction* Action, const FGameplayTag& InputTag)
	{
		if (Action)
		{
			Input->BindAction(Action, ETriggerEvent::Started, this, &AVarrumPlayerCharacter::Input_AbilityPressed, InputTag);
			Input->BindAction(Action, ETriggerEvent::Completed, this, &AVarrumPlayerCharacter::Input_AbilityReleased, InputTag);
		}
	};
	BindAbility(LightAttackAction, VarrumTags::InputTag_LightAttack);
	BindAbility(HeavyAttackAction, VarrumTags::InputTag_HeavyAttack);
	BindAbility(BlockAction, VarrumTags::InputTag_Block);
	BindAbility(DodgeAction, VarrumTags::InputTag_Dodge);
	BindAbility(SwapWeaponAction, VarrumTags::InputTag_SwapWeapon);
	BindAbility(Spell1Action, VarrumTags::InputTag_Spell1);
	BindAbility(Spell2Action, VarrumTags::InputTag_Spell2);
	BindAbility(Spell3Action, VarrumTags::InputTag_Spell3);
	BindAbility(Spell4Action, VarrumTags::InputTag_Spell4);
}

void AVarrumPlayerCharacter::Input_AbilityPressed(FGameplayTag InputTag)
{
	if (UVarrumAbilitySystemComponent* ASC = GetVarrumASC())
	{
		ASC->AbilityInputTagPressed(InputTag);
	}
}

void AVarrumPlayerCharacter::Input_AbilityReleased(FGameplayTag InputTag)
{
	if (UVarrumAbilitySystemComponent* ASC = GetVarrumASC())
	{
		ASC->AbilityInputTagReleased(InputTag);
	}
}

void AVarrumPlayerCharacter::Input_Move(const FInputActionValue& Value)
{
	const FVector2D Axis = Value.Get<FVector2D>();
	if (!Controller || IsDead())
	{
		return;
	}
	const FRotator YawRotation(0.f, Controller->GetControlRotation().Yaw, 0.f);
	const FRotationMatrix YawMatrix(YawRotation);
	AddMovementInput(YawMatrix.GetUnitAxis(EAxis::X), Axis.Y);
	AddMovementInput(YawMatrix.GetUnitAxis(EAxis::Y), Axis.X);
}

void AVarrumPlayerCharacter::Input_Look(const FInputActionValue& Value)
{
	if (LockOnTarget.IsValid())
	{
		return; // camera is driven by the lock-on; the stick switches targets instead
	}
	// Applied directly (degrees) so the result does not depend on legacy input scale settings.
	APlayerController* PC = Cast<APlayerController>(Controller);
	if (!PC)
	{
		return;
	}
	const FVector2D Axis = Value.Get<FVector2D>();
	FRotator Rotation = PC->GetControlRotation();
	Rotation.Yaw += Axis.X;
	Rotation.Pitch = FRotator::NormalizeAxis(Rotation.Pitch + Axis.Y);
	if (PC->PlayerCameraManager)
	{
		Rotation.Pitch = FMath::Clamp(Rotation.Pitch, PC->PlayerCameraManager->ViewPitchMin, PC->PlayerCameraManager->ViewPitchMax);
	}
	PC->SetControlRotation(Rotation);
}

void AVarrumPlayerCharacter::Input_LockOn(const FInputActionValue& Value)
{
	if (LockOnTarget.IsValid())
	{
		ClearLockOn();
	}
	else
	{
		SetLockOnTarget(FindLockOnTarget());
	}
}

void AVarrumPlayerCharacter::Input_SwitchTarget(const FInputActionValue& Value)
{
	if (!LockOnTarget.IsValid())
	{
		return;
	}
	const float Axis = Value.Get<float>();
	const float Threshold = UVarrumCombatSubsystem::Tuning(this).SwitchTargetStickThreshold;
	if (bSwitchStickArmed && FMath::Abs(Axis) >= Threshold)
	{
		bSwitchStickArmed = false;
		SwitchLockOnTarget(FMath::Sign(Axis));
	}
	else if (FMath::Abs(Axis) < Threshold * 0.5f)
	{
		bSwitchStickArmed = true;
	}
}

void AVarrumPlayerCharacter::Input_SwitchTargetReleased(const FInputActionValue& Value)
{
	bSwitchStickArmed = true;
}

void AVarrumPlayerCharacter::Input_Interact(const FInputActionValue& Value)
{
	OnInteractPressed.Broadcast();
}

void AVarrumPlayerCharacter::Input_Feedback(const FInputActionValue& Value)
{
	UE_LOG(LogVarrum, Log, TEXT("Feedback key pressed at %s (stub for W9 playtest notes)."), *GetActorLocation().ToString());
	OnFeedbackPressed.Broadcast();
}

// =====================================================================================
// Lock-on
// =====================================================================================

bool AVarrumPlayerCharacter::HasLineOfSight(const AActor* Target) const
{
	const UWorld* World = GetWorld();
	if (!World || !Target || !FollowCamera)
	{
		return false;
	}
	FCollisionQueryParams Params(SCENE_QUERY_STAT(VarrumLockOnLOS), false, this);
	Params.AddIgnoredActor(Target);
	FHitResult Hit;
	return !World->LineTraceSingleByChannel(Hit, FollowCamera->GetComponentLocation(), Target->GetActorLocation(), ECC_Visibility, Params);
}

AActor* AVarrumPlayerCharacter::FindLockOnTarget() const
{
	const FVarrumCombatTuningRow& Tuning = UVarrumCombatSubsystem::Tuning(this);
	TArray<AActor*> Candidates;
	UVarrumCombatStatics::FindHostilesInCone(this, Tuning.LockOnRange, 180.f, Candidates);

	const FVector ViewForward = (FollowCamera ? FollowCamera->GetForwardVector() : GetActorForwardVector()).GetSafeNormal2D();
	AActor* Best = nullptr;
	float BestDot = -2.f;
	for (AActor* Candidate : Candidates)
	{
		if (!HasLineOfSight(Candidate))
		{
			continue;
		}
		// Most centered on screen wins.
		const float Dot = FVector::DotProduct(ViewForward, (Candidate->GetActorLocation() - GetActorLocation()).GetSafeNormal2D());
		if (Dot > BestDot)
		{
			BestDot = Dot;
			Best = Candidate;
		}
	}
	return Best;
}

void AVarrumPlayerCharacter::SwitchLockOnTarget(float Direction)
{
	AActor* Current = LockOnTarget.Get();
	if (!Current || FMath::IsNearlyZero(Direction))
	{
		return;
	}
	const FVarrumCombatTuningRow& Tuning = UVarrumCombatSubsystem::Tuning(this);
	TArray<AActor*> Candidates;
	UVarrumCombatStatics::FindHostilesInCone(this, Tuning.LockOnRange, 180.f, Candidates);

	const FVector Forward = (FollowCamera ? FollowCamera->GetForwardVector() : GetActorForwardVector()).GetSafeNormal2D();
	const FVector Right = FVector::CrossProduct(FVector::UpVector, Forward);
	auto ScreenYaw = [this, &Forward, &Right](const AActor* Actor)
	{
		const FVector To = (Actor->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
		return FMath::Atan2(FVector::DotProduct(Right, To), FVector::DotProduct(Forward, To));
	};

	const float CurrentYaw = ScreenYaw(Current);
	AActor* Best = nullptr;
	float BestDelta = TNumericLimits<float>::Max();
	for (AActor* Candidate : Candidates)
	{
		if (Candidate == Current || !HasLineOfSight(Candidate))
		{
			continue;
		}
		const float Delta = (ScreenYaw(Candidate) - CurrentYaw) * FMath::Sign(Direction);
		if (Delta > 0.f && Delta < BestDelta)
		{
			BestDelta = Delta;
			Best = Candidate;
		}
	}
	if (Best)
	{
		SetLockOnTarget(Best);
	}
}

void AVarrumPlayerCharacter::SetLockOnTarget(AActor* NewTarget)
{
	if (LockOnTarget.Get() == NewTarget)
	{
		return;
	}
	LockOnTarget = NewTarget;
	SetCombatTarget(NewTarget);

	if (UCharacterMovementComponent* Movement = GetCharacterMovement())
	{
		// Locked: face the target and strafe. Free: face movement direction.
		Movement->bOrientRotationToMovement = (NewTarget == nullptr);
		Movement->bUseControllerDesiredRotation = (NewTarget != nullptr);
	}
	OnLockOnTargetChanged.Broadcast(NewTarget);
}

void AVarrumPlayerCharacter::ClearLockOn()
{
	SetLockOnTarget(nullptr);
}

void AVarrumPlayerCharacter::UpdateLockOnCamera(float DeltaSeconds)
{
	AActor* Target = LockOnTarget.Get();
	if (!Target)
	{
		return;
	}
	const FVarrumCombatTuningRow& Tuning = UVarrumCombatSubsystem::Tuning(this);
	if (!UVarrumCombatStatics::IsAlive(Target)
		|| FVector::Dist(Target->GetActorLocation(), GetActorLocation()) > Tuning.LockOnBreakDistance)
	{
		// Target died or ran off: hop to the next one, else release.
		LockOnTarget = nullptr;
		SetLockOnTarget(FindLockOnTarget());
		return;
	}

	if (Controller)
	{
		const FVector ToTarget = Target->GetActorLocation() - GetActorLocation();
		FRotator Desired = ToTarget.Rotation();
		Desired.Pitch = Tuning.LockOnCameraPitch;
		Desired.Roll = 0.f;
		const FRotator NewRotation = FMath::RInterpTo(Controller->GetControlRotation(), Desired, DeltaSeconds, Tuning.LockOnCameraInterpSpeed);
		Controller->SetControlRotation(NewRotation);
	}
}

void AVarrumPlayerCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UpdateLockOnCamera(DeltaSeconds);
}

void AVarrumPlayerCharacter::HandleDeath(AActor* Killer, const FGameplayTagContainer& KillingBlowTags)
{
	ClearLockOn();
	Super::HandleDeath(Killer, KillingBlowTags);
}
