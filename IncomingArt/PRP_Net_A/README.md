# PRP_Net_A (v3 quality + rigging pass, 2026-12-17)

PBR rebuild (v2) + quality/rigging pass (v3). Old vertex-colour build
is superseded; old files kept in `~/jellydrift/backup_c_v1/PRP_Net_A/` for
reference only.

## Build

- Tool: Blender 4.2.16 LTS, headless (`~/blender/blender -b --python`), metric, Z-up, -Y front.
- Generation script: `source/PRP_Net_A_build.py` (+ `source/jd2_lib.py`, `source/jd2_tex.py`)
  on top of the project shared helper `~/jellydrift/scripts/jelly.py`.
  The script is deterministic (fixed seeds, no randomness) and regenerates
  the .blend + FBX from scratch; v2 build script kept as `source/PRP_Net_A_build_v2.py`.
- Textures: `python3 source/jd2_tex.py PRP_Net_A export/textures/` (numpy/PIL, tileable procedural).
- Preview: `preview_c3.py` (Eevee, sun + 2 area lights, Nishita sky world)
  + project `~/jellydrift/scripts/jd2_compose.py` -> `preview/PRP_Net_A.png` (1200x800).
- Sources / licence: 100% newly modelled in Blender for this task. No existing
  game characters, marks, weapons, maps, textures, or files were copied or extracted.
  Palette per JellyDrift spec (sRGB): rubber/gap #18253B, shell base #F4F8E8,
  structure signal #D1FF48, corroded metal #357784, collectible #FFCE47 (not used
  where the brief forbids gold/yellow), team preview #FF6129 / #245AFF
  (verification only, not in the asset). No fixed text, numbers, real logos or watermarks.

## v3 changes

- Mound no longer reads near-black at distance: Net_Rubber texture
  lightened (#283952 -> #3E5878, stronger weave contrast + normal), and the
  pile top gained bright rope work — a drape rope across the mound, a 3rd
  coil, 6 rope knots on the mound surface, a 4th float ball, balls enlarged
  (r 0.09 -> 0.11) — so the light/dark rhythm survives at thumbnail size.
- Each trap now has a funnel cone inside its mouth, visible through the
  mouth opening.

## Parts (rigging)

Movable parts are separate meshes whose object origin IS the rotation pivot:
rotate the object and it swings about the pivot. Static parts keep identity
transforms (location 0, rotation 0, scale 1). No parenting is stored in the
file — parts that move together share one pivot (lid assembly, trap parts);
rotate them by the same angle about that pivot, or parent them in Unity.
Pivots are stored in the .blend (object origins) AND in the FBX as node
Lcl Translations (Unity coords: x, z, -y of the Blender pivot) — the export
keeps v2 behaviour (`bake_space_transform=True`), so FBX nodes carry no
Lcl Rotation at all and the Signal Empty keeps Lcl Rotation 0 (Unity +Z
forward). (bake=False was tried in v3 and rejected: it writes a -90 deg X
rotation on every node and turns the Signal local +Z from forward into up.)
To animate a part in Unity, rotate its node about its own origin — the
node already sits at the pivot. In Blender, rotate the object itself.
Collections in the .blend: `Rig_Movable` / `Static`.

| Part | Role | Pivot / axis / range (Blender coords) |
|---|---|---|
| Net_Mound | piled net (displaced ellipsoid) | static (identity) |
| Net_Strap0-3 | 4 thick dark crossing straps | static (identity) |
| Net_TrapA_Body/Mouth/Funnel/Rib0-2/Rod0-5 | fish trap A (lying along X) | MOVABLE pivot (0.1, 0, 0.78) — roll about long axis (world X) 360°, all parts share the pivot |
| Net_TrapB_Body/Mouth/Funnel/Rib0-2/Rod0-5 | fish trap B (tilted) | MOVABLE pivot (-0.45, -0.1, 0.52) — roll about long axis (world dir ≈ (0.38, -0.66, 0.64)) 360°, all parts share the pivot |
| Net_RopeA/B/C | rope coils | MOVABLE pivot at own centre — spin flat about Z 360° |
| Net_RopeDrape | drape rope across the mound top | static (identity; rests on the mound surface) |
| Net_Knot0-5 | rope knots on the mound surface | static (identity) |
| Net_BallA-D | float balls (B = Signal lime) | MOVABLE pivot at own centre — roll any axis |

## Measured (FBX re-imported into a fresh empty scene; verify_c3.py)

- Actual size (W x D x H): 1.737 x 1.420 x 1.082 m (target 1.80 x 1.40 x 1.10 m, each axis within +/-5%: True)
- Z range in Blender: -0.000 .. 1.082 m (expected 0.00 .. 1.10); ground contact: True
- Triangles (after final triangulation): 8284 (no budget cap in v2/v3; realtime game-quality target)
- Vertices: 4290
- Meshes: 43 (Net_TrapA_Body, Net_TrapA_Mouth, Net_TrapA_Funnel, Net_TrapA_Rib0, Net_TrapA_Rib1, Net_TrapA_Rib2, Net_TrapA_Rod0, Net_TrapA_Rod1, Net_TrapA_Rod2, Net_TrapA_Rod3, Net_TrapA_Rod4, Net_TrapA_Rod5, Net_TrapB_Body, Net_TrapB_Mouth, Net_TrapB_Funnel, Net_TrapB_Rib0, Net_TrapB_Rib1, Net_TrapB_Rib2, Net_TrapB_Rod0, Net_TrapB_Rod1, Net_TrapB_Rod2, Net_TrapB_Rod3, Net_TrapB_Rod4, Net_TrapB_Rod5, Net_RopeA, Net_RopeB, Net_RopeC, Net_BallA, Net_BallB, Net_BallC, Net_BallD, Net_Mound, Net_Strap0, Net_Strap1, Net_Strap2, Net_Strap3, Net_RopeDrape, Net_Knot0, Net_Knot1, Net_Knot2, Net_Knot3, Net_Knot4, Net_Knot5)
- Materials: Net_Rope, Net_Rubber, Net_Shell, Net_Signal, Net_Strap, Net_Trap
- Textures in `export/textures/`: Net_Rope_alb.png, Net_Rope_met.png, Net_Rope_nrm.png, Net_Rope_rgh.png, Net_Rubber_alb.png, Net_Rubber_met.png, Net_Rubber_nrm.png, Net_Rubber_rgh.png, Net_Shell_alb.png, Net_Shell_met.png, Net_Shell_nrm.png, Net_Shell_rgh.png, Net_Signal_alb.png, Net_Signal_met.png, Net_Signal_nrm.png, Net_Signal_rgh.png, Net_Strap_alb.png, Net_Strap_met.png, Net_Strap_nrm.png, Net_Strap_rgh.png, Net_Trap_alb.png, Net_Trap_met.png, Net_Trap_nrm.png, Net_Trap_rgh.png
- Textures referenced in FBX: Net_Rope_alb.png, Net_Rope_met.png, Net_Rope_nrm.png, Net_Rope_rgh.png, Net_Rubber_alb.png, Net_Rubber_met.png, Net_Rubber_nrm.png, Net_Rubber_rgh.png, Net_Shell_alb.png, Net_Shell_met.png, Net_Shell_nrm.png, Net_Shell_rgh.png, Net_Signal_alb.png, Net_Signal_met.png, Net_Signal_nrm.png, Net_Signal_rgh.png, Net_Strap_alb.png, Net_Strap_met.png, Net_Strap_nrm.png, Net_Strap_rgh.png, Net_Trap_alb.png, Net_Trap_met.png, Net_Trap_nrm.png, Net_Trap_rgh.png; all present on disk: True
- UV0 `UVMap` present on all meshes: True, range U [-3.35, 3.50] V [-1.53, 1.53]
- Zero-area triangles: 0; loose verts: 0; boundary (non-manifold) edges: 220; non-manifold edges (!=1,2 faces): 0
- Duplicate names: False; negative scale: False
- Movable-part pivots (source .blend): all at their documented pivot, rotation 0, scale 1
- Movable-part contact (each movable part touches another mesh <= 0.03 m): {'Net_TrapA_Body': 0.0, 'Net_TrapA_Mouth': 0.0, 'Net_TrapA_Funnel': 0.0, 'Net_TrapA_Rib0': 0.0, 'Net_TrapA_Rib1': 0.0, 'Net_TrapA_Rib2': 0.0, 'Net_TrapA_Rod0': 0.0, 'Net_TrapA_Rod1': 0.0, 'Net_TrapA_Rod2': 0.0, 'Net_TrapA_Rod3': 0.0, 'Net_TrapA_Rod4': 0.0, 'Net_TrapA_Rod5': 0.0, 'Net_TrapB_Body': 0.0, 'Net_TrapB_Mouth': 0.0, 'Net_TrapB_Funnel': 0.0, 'Net_TrapB_Rib0': 0.0, 'Net_TrapB_Rib1': 0.0, 'Net_TrapB_Rib2': 0.0, 'Net_TrapB_Rod0': 0.0, 'Net_TrapB_Rod1': 0.0, 'Net_TrapB_Rod2': 0.0, 'Net_TrapB_Rod3': 0.0, 'Net_TrapB_Rod4': 0.0, 'Net_TrapB_Rod5': 0.0, 'Net_RopeA': 0.0, 'Net_RopeB': 0.0, 'Net_RopeC': 0.0, 'Net_BallA': 0.0, 'Net_BallB': 0.0, 'Net_BallC': 0.0, 'Net_BallD': 0.0}
- FBX re-import: every object rotation 0 or +90 deg about X (Blender FBX importer
  axis conversion, not file content); binary parse below is the Unity truth.
- UVs intentionally exceed 0..1 (tileable box/cylindrical UVs, 0.5 m tile): textures
  must use Repeat wrap in the importer (standard for tileable PBR sets).
- FBX: 382044 bytes; .blend: 1465208 bytes

## Sockets (Unity coordinates)

- None (no socket specified for this prop).

## Handoff for Astra (PC rigging / edits)

- Start here: `source/PRP_Net_A.blend` (parts + pivots + collections) and
  `source/PRP_Net_A_build.py` (regenerates the .blend + FBX deterministically).
  Edit the BUILD SCRIPT, not the .blend, for shape changes — re-running it
  reproduces the asset; hand edits to the .blend are lost on rebuild.
- Rigging: select a part in `Rig_Movable` and rotate it — the origin is the
  pivot, so it swings correctly with no extra setup. Parts that move together
  share a pivot (see the parts table); rotate them by the same angle.
- FBX for Unity: `export/PRP_Net_A.fbx` (file name = ID), textures in
  `export/textures/` (Repeat wrap — UVs exceed 0..1 by design).
- Do not move the Signal Empty (Float) and do not change its rotation.

## Notes / remaining issues

- Front (-Y in Blender) verified visually in `preview/PRP_Net_A.png` only (script cannot judge facing).
- Boundary edges: open lathe ends are covered by mating parts (same-circle joins);
  the v3 count also includes the open rust decal shells (Barrel) and trap funnels
  (Net) — intentional open shells, not holes in the visible surface.
- Intersecting (not boolean-joined) parts are intentional: game prop construction,
  no coplanar faces; small overlaps keep the silhouette solid from every angle.
- v3 verification: all checks PASS (see source/check_c3.json).

## FBX binary parse (fbx_inspect.py — Unity truth, no Blender in between)

```
FBX version 7400
GLOBAL UpAxis [1]
GLOBAL UpAxisSign [1]
GLOBAL FrontAxis [2]
GLOBAL FrontAxisSign [1]
GLOBAL CoordAxis [0]
GLOBAL CoordAxisSign [1]
GLOBAL OriginalUpAxis [-1]
GLOBAL OriginalUpAxisSign [1]
MODEL id=77672086 name='Net_TrapA_Body\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=365368665 name='Net_TrapA_Mouth\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=80227496 name='Net_TrapA_Funnel\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=362064223 name='Net_TrapA_Rib0\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=546102453 name='Net_TrapA_Rib1\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=504115528 name='Net_TrapA_Rib2\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=641026348 name='Net_TrapA_Rod0\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=637116104 name='Net_TrapA_Rod1\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=756491731 name='Net_TrapA_Rod2\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=709937010 name='Net_TrapA_Rod3\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=800758869 name='Net_TrapA_Rod4\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=539234069 name='Net_TrapA_Rod5\x00\x01Model' type='Mesh'
    Lcl Translation [0.10000000149011612, 0.7799999713897705, 0.0]
MODEL id=89209745 name='Net_TrapB_Body\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=678094354 name='Net_TrapB_Mouth\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=214562204 name='Net_TrapB_Funnel\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=825253319 name='Net_TrapB_Rib0\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=194132857 name='Net_TrapB_Rib1\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=744337317 name='Net_TrapB_Rib2\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=773355468 name='Net_TrapB_Rod0\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=899083876 name='Net_TrapB_Rod1\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=906060974 name='Net_TrapB_Rod2\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=387081315 name='Net_TrapB_Rod3\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=343125638 name='Net_TrapB_Rod4\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=407301603 name='Net_TrapB_Rod5\x00\x01Model' type='Mesh'
    Lcl Translation [-0.44999998807907104, 0.5199999809265137, 0.10000000149011612]
MODEL id=148308250 name='Net_RopeA\x00\x01Model' type='Mesh'
    Lcl Translation [0.550000011920929, 0.5, 0.3499999940395355]
MODEL id=250430832 name='Net_RopeB\x00\x01Model' type='Mesh'
    Lcl Translation [-0.6200000047683716, 0.49000000953674316, 0.2800000011920929]
MODEL id=256219759 name='Net_RopeC\x00\x01Model' type='Mesh'
    Lcl Translation [0.05000000074505806, 0.5, -0.550000011920929]
MODEL id=788439829 name='Net_BallA\x00\x01Model' type='Mesh'
    Lcl Translation [0.6200000047683716, 0.550000011920929, -0.2800000011920929]
MODEL id=38143030 name='Net_BallB\x00\x01Model' type='Mesh'
    Lcl Translation [-0.15000000596046448, 0.6000000238418579, -0.44999998807907104]
MODEL id=473626210 name='Net_BallC\x00\x01Model' type='Mesh'
    Lcl Translation [-0.6800000071525574, 0.5, -0.11999999731779099]
MODEL id=142365076 name='Net_BallD\x00\x01Model' type='Mesh'
    Lcl Translation [0.30000001192092896, 0.5199999809265137, 0.5]
MODEL id=703320328 name='Net_Mound\x00\x01Model' type='Mesh'
MODEL id=972376630 name='Net_Strap0\x00\x01Model' type='Mesh'
MODEL id=131145081 name='Net_Strap1\x00\x01Model' type='Mesh'
MODEL id=390423500 name='Net_Strap2\x00\x01Model' type='Mesh'
MODEL id=221896930 name='Net_Strap3\x00\x01Model' type='Mesh'
MODEL id=390905719 name='Net_RopeDrape\x00\x01Model' type='Mesh'
MODEL id=278790497 name='Net_Knot0\x00\x01Model' type='Mesh'
MODEL id=572036765 name='Net_Knot1\x00\x01Model' type='Mesh'
MODEL id=939161000 name='Net_Knot2\x00\x01Model' type='Mesh'
MODEL id=789420148 name='Net_Knot3\x00\x01Model' type='Mesh'
MODEL id=660085941 name='Net_Knot4\x00\x01Model' type='Mesh'
MODEL id=743716815 name='Net_Knot5\x00\x01Model' type='Mesh'
```
