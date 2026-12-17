# PRP_Float_A (v3 quality + rigging pass, 2026-12-17)

PBR rebuild (v2) + quality/rigging pass (v3). Old vertex-colour build
is superseded; old files kept in `~/jellydrift/backup_c_v1/PRP_Float_A/` for
reference only.

## Build

- Tool: Blender 4.2.16 LTS, headless (`~/blender/blender -b --python`), metric, Z-up, -Y front.
- Generation script: `source/PRP_Float_A_build.py` (+ `source/jd2_lib.py`, `source/jd2_tex.py`)
  on top of the project shared helper `~/jellydrift/scripts/jelly.py`.
  The script is deterministic (fixed seeds, no randomness) and regenerates
  the .blend + FBX from scratch; v2 build script kept as `source/PRP_Float_A_build_v2.py`.
- Textures: `python3 source/jd2_tex.py PRP_Float_A export/textures/` (numpy/PIL, tileable procedural).
- Preview: `preview_c3.py` (Eevee, sun + 2 area lights, Nishita sky world)
  + project `~/jellydrift/scripts/jd2_compose.py` -> `preview/PRP_Float_A.png` (1200x800).
- Sources / licence: 100% newly modelled in Blender for this task. No existing
  game characters, marks, weapons, maps, textures, or files were copied or extracted.
  Palette per JellyDrift spec (sRGB): rubber/gap #18253B, shell base #F4F8E8,
  structure signal #D1FF48, corroded metal #357784, collectible #FFCE47 (not used
  where the brief forbids gold/yellow), team preview #FF6129 / #245AFF
  (verification only, not in the asset). No fixed text, numbers, real logos or watermarks.

## v3 changes

- Reflector plates enlarged (0.38 x 0.20 m, Signal lime) and moved onto the
  mast just above the cone tip — v2 plates were half-buried in the cone and
  read as dots at 96 px; they now read as a lime cross at thumbnail size.
- Portholes enlarged (r 0.055 -> 0.07) with metal rim rings; fins widened
  (0.12 -> 0.16 tangential) and set prouder; mast collar, beacon base ring,
  and 12 rivet studs around the seam ring added.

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
Collections in the .blend: `Rig_Movable` / `Static` / `Sockets`.

| Part | Role | Pivot / axis / range (Blender coords) |
|---|---|---|
| Float_Ballast | submerged pointed ballast | static (identity) |
| Float_Hull | main hull | static (identity) |
| Float_Collar | waterline rubber collar | static (identity) |
| Float_TeamBand | team-colour band (game tints it) | static (identity) |
| Float_BandEdgeLo / Hi | rubber edge strips framing the band | static (identity) |
| Float_SeamRing | hull/cone junction trim ring | static (identity) |
| Float_Rivet0-11 | rivet studs around the seam ring | static (identity) |
| Float_TopCone | pointed upper cone | static (identity) |
| Float_MastCollar | mast socket ring at cone tip | static (identity) |
| Float_Mast | mast (corroded teal metal) | MOVABLE pivot (0, 0, 1.27) — spin Z / sway X,Y ±15° |
| Float_Beacon | signal beacon ball | MOVABLE pivot (0, 0, 1.345) — spin Z 360° |
| Float_BeaconRing | beacon base ring | static (identity) |
| Float_ReflX / ReflY | radar-reflector cross plates (Signal lime) | MOVABLE pivot (0, 0, 1.29) — spin Z 360°, rotate together |
| Float_Fin0-3 | current fins (45° diagonals) | static (identity) |
| Float_Port0-3 | porthole discs | static (identity) |
| Float_PortRim0-3 | porthole metal rims | static (identity) |
| Signal | EMPTY socket at mast top | socket (0, 0, 1.40), rotation 0 — DO NOT rotate |

## Measured (FBX re-imported into a fresh empty scene; verify_c3.py)

- Actual size (W x D x H): 0.934 x 0.934 x 1.700 m (target 0.90 x 0.90 x 1.70 m, each axis within +/-5%: True)
- Z range in Blender: -0.300 .. 1.400 m (expected -0.30 .. 1.40); ground contact: True
- Triangles (after final triangulation): 6920 (no budget cap in v2/v3; realtime game-quality target)
- Vertices: 3592
- Meshes: 38 (Float_Mast, Float_Beacon, Float_ReflX, Float_ReflY, Float_Ballast, Float_Hull, Float_Collar, Float_TeamBand, Float_BandEdgeLo, Float_BandEdgeHi, Float_SeamRing, Float_Rivet0, Float_Rivet1, Float_Rivet2, Float_Rivet3, Float_Rivet4, Float_Rivet5, Float_Rivet6, Float_Rivet7, Float_Rivet8, Float_Rivet9, Float_Rivet10, Float_Rivet11, Float_TopCone, Float_MastCollar, Float_BeaconRing, Float_Fin0, Float_Fin1, Float_Fin2, Float_Fin3, Float_Port0, Float_PortRim0, Float_Port1, Float_PortRim1, Float_Port2, Float_PortRim2, Float_Port3, Float_PortRim3)
- Materials: Float_Ballast, Float_Metal, Float_Rubber, Float_Shell, Float_Signal, Float_Team
- Textures in `export/textures/`: Float_Ballast_alb.png, Float_Ballast_met.png, Float_Ballast_nrm.png, Float_Ballast_rgh.png, Float_Metal_alb.png, Float_Metal_met.png, Float_Metal_nrm.png, Float_Metal_rgh.png, Float_Rubber_alb.png, Float_Rubber_met.png, Float_Rubber_nrm.png, Float_Rubber_rgh.png, Float_Shell_alb.png, Float_Shell_met.png, Float_Shell_nrm.png, Float_Shell_rgh.png, Float_Signal_alb.png, Float_Signal_met.png, Float_Signal_nrm.png, Float_Signal_rgh.png, Float_Team_alb.png, Float_Team_met.png, Float_Team_nrm.png, Float_Team_rgh.png
- Textures referenced in FBX: Float_Ballast_alb.png, Float_Ballast_met.png, Float_Ballast_nrm.png, Float_Ballast_rgh.png, Float_Metal_alb.png, Float_Metal_met.png, Float_Metal_nrm.png, Float_Metal_rgh.png, Float_Rubber_alb.png, Float_Rubber_met.png, Float_Rubber_nrm.png, Float_Rubber_rgh.png, Float_Shell_alb.png, Float_Shell_met.png, Float_Shell_nrm.png, Float_Shell_rgh.png, Float_Signal_alb.png, Float_Signal_met.png, Float_Signal_nrm.png, Float_Signal_rgh.png, Float_Team_alb.png, Float_Team_met.png, Float_Team_nrm.png, Float_Team_rgh.png; all present on disk: True
- UV0 `UVMap` present on all meshes: True, range U [-2.85, 3.00] V [-0.92, 2.56]
- Zero-area triangles: 0; loose verts: 0; boundary (non-manifold) edges: 160; non-manifold edges (!=1,2 faces): 0
- Duplicate names: False; negative scale: False
- Movable-part pivots (source .blend): all at their documented pivot, rotation 0, scale 1
- Movable-part contact (each movable part touches another mesh <= 0.03 m): {'Float_Mast': 0.0, 'Float_Beacon': 0.0, 'Float_ReflX': 0.0, 'Float_ReflY': 0.0}
- FBX re-import: every object rotation 0 or +90 deg about X (Blender FBX importer
  axis conversion, not file content); binary parse below is the Unity truth.
- UVs intentionally exceed 0..1 (tileable box/cylindrical UVs, 0.5 m tile): textures
  must use Repeat wrap in the importer (standard for tileable PBR sets).
- FBX: 307276 bytes; .blend: 1346880 bytes

## Sockets (Unity coordinates)

- Signal: Blender (0.00, 0.00, 1.40) / Unity (0.00, 1.40, -0.00); rotation 0 (source .blend): True
  (Blender rotation 0 => file Lcl Rotation 0 => local +Z is Unity +Z (forward);
  Empty rotation unchanged from v1, verified by direct binary-FBX parse in v1 and re-checked in v3 below.)

## Handoff for Astra (PC rigging / edits)

- Start here: `source/PRP_Float_A.blend` (parts + pivots + collections) and
  `source/PRP_Float_A_build.py` (regenerates the .blend + FBX deterministically).
  Edit the BUILD SCRIPT, not the .blend, for shape changes — re-running it
  reproduces the asset; hand edits to the .blend are lost on rebuild.
- Rigging: select a part in `Rig_Movable` and rotate it — the origin is the
  pivot, so it swings correctly with no extra setup. Parts that move together
  share a pivot (see the parts table); rotate them by the same angle.
- FBX for Unity: `export/PRP_Float_A.fbx` (file name = ID), textures in
  `export/textures/` (Repeat wrap — UVs exceed 0..1 by design).
- Do not move the Signal Empty (Float) and do not change its rotation.

## Notes / remaining issues

- Front (-Y in Blender) verified visually in `preview/PRP_Float_A.png` only (script cannot judge facing).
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
MODEL id=191482186 name='Float_Mast\x00\x01Model' type='Mesh'
    Lcl Translation [0.0, 1.2699999809265137, 0.0]
MODEL id=501732627 name='Float_Beacon\x00\x01Model' type='Mesh'
    Lcl Translation [0.0, 1.3450000286102295, 0.0]
MODEL id=86131958 name='Float_ReflX\x00\x01Model' type='Mesh'
    Lcl Translation [0.0, 1.2899999618530273, 0.0]
MODEL id=519142094 name='Float_ReflY\x00\x01Model' type='Mesh'
    Lcl Translation [0.0, 1.2899999618530273, 0.0]
MODEL id=444045373 name='Float_Ballast\x00\x01Model' type='Mesh'
MODEL id=668269390 name='Float_Hull\x00\x01Model' type='Mesh'
MODEL id=743704911 name='Float_Collar\x00\x01Model' type='Mesh'
MODEL id=184758056 name='Float_TeamBand\x00\x01Model' type='Mesh'
MODEL id=282692624 name='Float_BandEdgeLo\x00\x01Model' type='Mesh'
MODEL id=151213463 name='Float_BandEdgeHi\x00\x01Model' type='Mesh'
MODEL id=54162850 name='Float_SeamRing\x00\x01Model' type='Mesh'
MODEL id=168347147 name='Float_Rivet0\x00\x01Model' type='Mesh'
MODEL id=588556330 name='Float_Rivet1\x00\x01Model' type='Mesh'
MODEL id=643280789 name='Float_Rivet2\x00\x01Model' type='Mesh'
MODEL id=639653610 name='Float_Rivet3\x00\x01Model' type='Mesh'
MODEL id=46899094 name='Float_Rivet4\x00\x01Model' type='Mesh'
MODEL id=267498848 name='Float_Rivet5\x00\x01Model' type='Mesh'
MODEL id=469153586 name='Float_Rivet6\x00\x01Model' type='Mesh'
MODEL id=451843940 name='Float_Rivet7\x00\x01Model' type='Mesh'
MODEL id=332559994 name='Float_Rivet8\x00\x01Model' type='Mesh'
MODEL id=480029315 name='Float_Rivet9\x00\x01Model' type='Mesh'
MODEL id=929483070 name='Float_Rivet10\x00\x01Model' type='Mesh'
MODEL id=590164775 name='Float_Rivet11\x00\x01Model' type='Mesh'
MODEL id=504098363 name='Float_TopCone\x00\x01Model' type='Mesh'
MODEL id=529328426 name='Float_MastCollar\x00\x01Model' type='Mesh'
MODEL id=461149240 name='Float_BeaconRing\x00\x01Model' type='Mesh'
MODEL id=741859241 name='Float_Fin0\x00\x01Model' type='Mesh'
MODEL id=85545551 name='Float_Fin1\x00\x01Model' type='Mesh'
MODEL id=240665387 name='Float_Fin2\x00\x01Model' type='Mesh'
MODEL id=775773145 name='Float_Fin3\x00\x01Model' type='Mesh'
MODEL id=501167392 name='Float_Port0\x00\x01Model' type='Mesh'
MODEL id=558395046 name='Float_PortRim0\x00\x01Model' type='Mesh'
MODEL id=172970433 name='Float_Port1\x00\x01Model' type='Mesh'
MODEL id=291470870 name='Float_PortRim1\x00\x01Model' type='Mesh'
MODEL id=287236611 name='Float_Port2\x00\x01Model' type='Mesh'
MODEL id=949111125 name='Float_PortRim2\x00\x01Model' type='Mesh'
MODEL id=141396669 name='Float_Port3\x00\x01Model' type='Mesh'
MODEL id=231786750 name='Float_PortRim3\x00\x01Model' type='Mesh'
MODEL id=245289656 name='Signal\x00\x01Model' type='Null'
    Lcl Translation [0.0, 1.399999976158142, 0.0]
```
