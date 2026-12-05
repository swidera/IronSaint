#include "Characters/VarrumCharacterBase.h"
#include "Combat/VarrumAbilitySystemComponent.h"
#include "Combat/VarrumAttributeSet.h"
#include "Combat/VarrumAttackTokenSubsystem.h"
#include "Combat/VarrumCombatData.h"
#include "Combat/VarrumCombatStatics.h"
#include "Combat/VarrumCombatSubsystem.h"
#include "Combat/VarrumGameplayTags.h"
#include "Combat/VarrumWeaponComponent.h"
#include "Combat/Abilities/VarrumGA_HitReact.h"
#include "Varrum.h"
#include "Animation/AnimMontage.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/World.h"

AVarrumCharacterBase::AVarrumCharacterBase(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	PrimaryActorTick.bCanEverTick = true;

	AbilitySystem = CreateDefaultSubobject<UVarrumAbilitySystemComponent>(TEXT("AbilitySystem"));
	AbilitySystem->SetReplicationMode(EGameplayEffectReplicationMode::Minimal);

	// Created as a subobject of the owner actor, so the ASC registers it on InitializeComponent.
	Attributes = CreateDefaultSubobject<UVarrumAttributeSet>(TEXT("Attributes"));

	Weapon = CreateDefaultSubobject<UVarrumWeaponComponent>(TEXT("Weapon"));

	// Every combatant can flinch / stagger.
	FVarrumAbilityGrant HitReact;
	HitReact.Ability = UVarrumGA_HitReact::StaticClass();
	DefaultAbilities.Add(HitReact);
}

UAbilitySystemComponent* AVarrumCharacterBase::GetAbilitySystemComponent() const
{
	return AbilitySystem;
}

void AVarrumCharacterBase::BeginPlay()
{
	if (CombatData)
	{
		if (UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(this))
		{
			Subsystem->RegisterCombatData(CombatData);
		}
	}

	// Weapon component BeginPlay (equips Loadout[0]) runs inside Super::BeginPlay, after data is registered.
	Super::BeginPlay();

	AbilitySystem->InitAbilityActorInfo(this, this);
	InitializeAttributesFromData();
	GrantStartupAbilities();

	AbilitySystem->RegisterGameplayTagEvent(VarrumTags::State_Stoneskin, EGameplayTagEventType::NewOrRemoved)
		.AddUObject(this, &AVarrumCharacterBase::OnStoneskinTagChanged);
	AbilitySystem->RegisterGameplayTagEvent(VarrumTags::State_EmberEdge, EGameplayTagEventType::NewOrRemoved)
		.AddUObject(this, &AVarrumCharacterBase::OnEmberEdgeTagChanged);
}

void AVarrumCharacterBase::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UVarrumAttackTokenSubsystem* Tokens = UVarrumAttackTokenSubsystem::Get(this))
	{
		Tokens->ReleaseAttackToken(this);
	}
	Super::EndPlay(EndPlayReason);
}

void AVarrumCharacterBase::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	if (AbilitySystem)
	{
		AbilitySystem->InitAbilityActorInfo(this, this);
	}
}

void AVarrumCharacterBase::InitializeAttributesFromData()
{
	const UVarrumCombatSubsystem* Subsystem = UVarrumCombatSubsystem::Get(this);
	const FVarrumCharacterStatsRow* Found = Subsystem ? Subsystem->FindCharacterStats(StatsRowName) : nullptr;
	if (!Found)
	{
		UE_LOG(LogVarrum, Warning, TEXT("%s: DT_CharacterStats row '%s' missing; using seed defaults."), *GetName(), *StatsRowName.ToString());
	}
	static const FVarrumCharacterStatsRow SeedStats;
	const FVarrumCharacterStatsRow& Stats = Found ? *Found : SeedStats;

	// Max values first so the clamps in the attribute set accept the current values.
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetMaxHealthAttribute(), Stats.MaxHealth);
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetMaxStaminaAttribute(), Stats.MaxStamina);
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetMaxFocusAttribute(), Stats.MaxFocus);
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetMaxPoiseAttribute(), Stats.MaxPoise);
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetHealthAttribute(), Stats.MaxHealth);
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetStaminaAttribute(), Stats.MaxStamina);
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetFocusAttribute(), Stats.StartingFocus);
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetPoiseAttribute(), Stats.MaxPoise);
	AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetAbsorbShieldAttribute(), 0.f);

	if (UCharacterMovementComponent* Movement = GetCharacterMovement())
	{
		Movement->MaxWalkSpeed = Stats.WalkSpeed;
	}
}

void AVarrumCharacterBase::GrantStartupAbilities()
{
	if (bAbilitiesGranted)
	{
		return;
	}
	bAbilitiesGranted = true;
	for (const FVarrumAbilityGrant& Grant : DefaultAbilities)
	{
		AbilitySystem->GrantAbilityWithInput(Grant.Ability, Grant.Level, Grant.InputTag);
	}
}

bool AVarrumCharacterBase::IsDead() const
{
	return AbilitySystem && AbilitySystem->HasMatchingGameplayTag(VarrumTags::State_Dead);
}

bool AVarrumCharacterBase::IsBlocking() const
{
	return AbilitySystem && AbilitySystem->HasMatchingGameplayTag(VarrumTags::State_Blocking);
}

float AVarrumCharacterBase::GetHealthFraction() const
{
	if (!Attributes || Attributes->GetMaxHealth() <= 0.f)
	{
		return 0.f;
	}
	return Attributes->GetHealth() / Attributes->GetMaxHealth();
}

void AVarrumCharacterBase::NotifyStaminaSpent()
{
	LastStaminaSpendTime = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
}

void AVarrumCharacterBase::NotifyPoiseDamaged()
{
	LastPoiseDamageTime = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
}

void AVarrumCharacterBase::HandleDamageTaken(float Damage, AActor* DamageInstigator, const FGameplayTagContainer& DamageTags)
{
	if (IsDead())
	{
		bPendingStagger = false;
		return;
	}

	OnDamaged.Broadcast(Damage, DamageInstigator);

	if (Damage > 0.f)
	{
		UVarrumCombatStatics::SendEvent(this, VarrumTags::Event_Combat_HitTaken, DamageInstigator, this, GetHealthFraction(), DamageTags);
	}

	if (Attributes && Attributes->GetHealth() <= 0.f)
	{
		bPendingStagger = false;
		HandleDeath(DamageInstigator, DamageTags);
		return;
	}

	if (bPendingStagger)
	{
		bPendingStagger = false;
		UVarrumCombatStatics::SendEvent(this, VarrumTags::Event_Combat_Stagger, DamageInstigator, this, Damage);
	}
	else if (Damage > 0.f
		&& !DamageTags.HasTag(VarrumTags::Damage_Status)
		&& !AbilitySystem->HasMatchingGameplayTag(VarrumTags::State_HyperArmor)
		&& !AbilitySystem->HasMatchingGameplayTag(VarrumTags::State_Staggered))
	{
		UVarrumCombatStatics::SendEvent(this, VarrumTags::Event_Combat_HitReact, DamageInstigator, this, Damage);
	}
}

void AVarrumCharacterBase::HandleDeath(AActor* Killer, const FGameplayTagContainer& KillingBlowTags)
{
	if (IsDead())
	{
		return;
	}
	AbilitySystem->AddLooseGameplayTag(VarrumTags::State_Dead);
	AbilitySystem->CancelAllAbilities();
	if (Weapon)
	{
		Weapon->EndHitWindow();
	}
	if (UVarrumAttackTokenSubsystem* Tokens = UVarrumAttackTokenSubsystem::Get(this))
	{
		Tokens->ReleaseAttackToken(this);
	}

	if (UCharacterMovementComponent* Movement = GetCharacterMovement())
	{
		Movement->StopMovementImmediately();
		Movement->DisableMovement();
	}
	if (UCapsuleComponent* Capsule = GetCapsuleComponent())
	{
		Capsule->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	}

	UAnimMontage* Montage = DeathMontage.LoadSynchronous();
	if (!Montage || PlayAnimMontage(Montage) <= 0.f)
	{
		// Stand-in until W10's death animation: ragdoll.
		if (USkeletalMeshComponent* SkelMesh = GetMesh())
		{
			SkelMesh->SetCollisionProfileName(TEXT("Ragdoll"));
			SkelMesh->SetSimulatePhysics(true);
		}
	}

	if (Killer && Killer != this)
	{
		UVarrumCombatStatics::SendEvent(Killer, VarrumTags::Event_Combat_Kill, Killer, this, 0.f, KillingBlowTags);
	}

	OnDied.Broadcast(this, Killer);

	if (!IsPlayerControlled())
	{
		SetLifeSpan(FMath::Max(0.1f, UVarrumCombatSubsystem::Tuning(this).CorpseLifetime));
	}
}

void AVarrumCharacterBase::OnStoneskinTagChanged(const FGameplayTag Tag, int32 NewCount)
{
	if (NewCount <= 0)
	{
		AbilitySystem->SetNumericAttributeBase(UVarrumAttributeSet::GetAbsorbShieldAttribute(), 0.f);
	}
}

void AVarrumCharacterBase::OnEmberEdgeTagChanged(const FGameplayTag Tag, int32 NewCount)
{
	if (NewCount <= 0)
	{
		WeaponImbue = FVarrumWeaponImbue();
	}
}

void AVarrumCharacterBase::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	RegenerateResources(DeltaSeconds);
}

void AVarrumCharacterBase::RegenerateResources(float DeltaSeconds)
{
	if (!Attributes || IsDead() || !GetWorld())
	{
		return;
	}
	const FVarrumCombatTuningRow& Tuning = UVarrumCombatSubsystem::Tuning(this);
	const double Now = GetWorld()->GetTimeSeconds();

	if (Attributes->GetStamina() < Attributes->GetMaxStamina() && Now - LastStaminaSpendTime >= Tuning.StaminaRegenDelay)
	{
		const float Multiplier = IsBlocking() ? Tuning.BlockingStaminaRegenMultiplier : 1.f;
		UVarrumCombatStatics::AddToAttribute(this, UVarrumAttributeSet::GetStaminaAttribute(), Tuning.StaminaRegenPerSecond * Multiplier * DeltaSeconds);
	}

	if (Attributes->GetPoise() < Attributes->GetMaxPoise() && Now - LastPoiseDamageTime >= Tuning.PoiseRegenDelay)
	{
		UVarrumCombatStatics::AddToAttribute(this, UVarrumAttributeSet::GetPoiseAttribute(), Tuning.PoiseRegenPerSecond * DeltaSeconds);
	}
}
