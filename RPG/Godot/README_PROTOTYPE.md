# Playable prototype: practice yard

Main scene: `Scenes/PracticeYard.tscn`. Press F5 in the Godot editor to play.

## Controls
| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Move | WASD | left stick |
| Camera | mouse | right stick |
| Sprint | Shift | L3 |
| Jump | Space | A |
| Dodge (no direction = hop back) | Ctrl or Alt | B |
| Light combo (3 hits) | left click | X |
| Heavy attack | F | Y |
| Block (hold) | right click | LB |
| Free mouse / restart | Esc / F5 | |

## How it is put together
- `Scripts/Gameplay/player.gd`: movement, camera, combat states (move, attack, dodge, block).
  Combo timings and damage are in the `COMBO` and `HEAVY` tables at the top.
- `Scripts/Gameplay/teren_poser.gd`: stand-in procedural animation (aims the limbs) until real clips exist.
- `Scripts/Gameplay/dummy.gd`: training dummies (wobble, flash, damage numbers; reset instead of dying).
- `Scripts/Gameplay/practice_yard.gd`: the yard, lighting and HUD, built in code from simple blocks.
  Each block is a stand-in that can be swapped for a modelled asset later without touching gameplay.

## When the Mixamo clips arrive
Import them into Teren's AnimationPlayer with these names and they replace the procedural poses
automatically: `idle`, `walk`, `run`, `sprint` (optional), `jump`, `attack_1`, `attack_2`, `attack_3`
(or one `attack`), `heavy_attack`, `block`, `dodge` (optional), `hit`, `death`.
