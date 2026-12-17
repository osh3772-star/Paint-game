# PRP_Barrel_A (v3 quality + rigging pass, 2026-12-17)

PBR rebuild (v2) + quality/rigging pass (v3). Old vertex-colour build
is superseded; old files kept in `~/jellydrift/backup_c_v1/PRP_Barrel_A/` for
reference only.

## Build

- Tool: Blender 4.2.16 LTS, headless (`~/blender/blender -b --python`), metric, Z-up, -Y front.
- Generation script: `source/PRP_Barrel_A_build.py` (+ `source/jd2_lib.py`, `source/jd2_tex.py`)
  on top of the project shared helper `~/jellydrift/scripts/jelly.py`.
  The script is deterministic (fixed seeds, no randomness) and regenerates
  the .blend + FBX from scratch; v2 build script kept as `source/PRP_Barrel_A_build_v2.py`.
- Textures: `python3 source/jd2_tex.py PRP_Barrel_A export/textures/` (numpy/PIL, tileable procedural).
- Preview: `preview_c3.py` (Eevee, sun + 2 area lights, Nishita sky world)
  + project `~/jellydrift/scripts/jd2_compose.py` -> `preview/PRP_Barrel_A.png` (1200x800).
- Sources / licence: 100% newly modelled in Blender for this task. No existing
  game characters, marks, weapons, maps, textures, or files were copied or extracted.
  Palette per JellyDrift spec (sRGB): rubber/gap #18253B, shell base #F4F8E8,
  structure signal #D1FF48, corroded metal #357784, collectible #FFCE47 (not used
  where the brief forbids gold/yellow), team preview #FF6129 / #245AFF
  (verification only, not in the asset). No fixed text, numbers, real logos or watermarks.

## v3 changes

- Dent rust rebuilt: the v2 per-face material switch read as one flat brown
  rectangle. Now a curved decal shell (Barrel_RustPatch) hugs the dented
  surface 4 mm proud with a noise-ragged outline, plus a smaller satellite
  patch and 3 drip streaks below the dent; body texture rust varied too.
  No per-face rust assignment remains on the body.
- Body lathe 40 -> 56 segments + extra profile rings in the dent zone, so
  the dent silhouette is smooth. Added: bottom chime ring, back weld seam,
  6 lid bolts, handle mounting plates.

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
| Barrel_Body | drum shell (dented +X side) | static (identity) |
| Barrel_RustPatch | rust decal shell over the dent (ragged outline) | static (identity; 4 mm proud of the shell — rebuild from script if the dent moves) |
| Barrel_RustPatch2 | small satellite rust patch | static (identity) |
| Barrel_Drip0-2 | rust drip streaks below the dent | static (identity) |
| Barrel_Seam | vertical weld seam (back, -X) | static (identity) |
| Barrel_HoopLo / Hi | rolling hoops | static (identity) |
| Barrel_Chime | bottom chime ring | static (identity) |
| Barrel_Rim | lid rim ring (drum top edge) | static (identity; belongs to the body, not the lid) |
| Barrel_Lid | domed lid | MOVABLE hinge pivot (-0.395, 0, 1.005) — rotate about Y, 0 (closed) to -110° (open) |
| Barrel_BungA / B | bung caps on the lid | MOVABLE same hinge pivot as the lid (lid assembly) |
| Barrel_Bolt0-5 | lid bolts | MOVABLE same hinge pivot as the lid (lid assembly) |
| Barrel_HandlePlateL / R | handle mounting plates | MOVABLE same hinge pivot as the lid (lid assembly) |
| Barrel_Handle | slanted grab handle on the lid | MOVABLE pivot (0, 0, 1.012) — swing about X ±80° |

## Measured (FBX re-imported into a fresh empty scene; verify_c3.py)

- Actual size (W x D x H): 0.832 x 0.832 x 1.065 m (target 0.80 x 0.80 x 1.04 m, each axis within +/-5%: True)
- Z range in Blender: -0.000 .. 1.065 m (expected 0.00 .. 1.04); ground contact: True
- Triangles (after final triangulation): 4808 (no budget cap in v2/v3; realtime game-quality target)
- Vertices: 2546
- Meshes: 23 (Barrel_Lid, Barrel_Bolt0, Barrel_Bolt1, Barrel_Bolt2, Barrel_Bolt3, Barrel_Bolt4, Barrel_Bolt5, Barrel_BungA, Barrel_BungB, Barrel_Handle, Barrel_HandlePlateL, Barrel_HandlePlateR, Barrel_Body, Barrel_RustPatch, Barrel_RustPatch2, Barrel_Drip0, Barrel_Drip1, Barrel_Drip2, Barrel_Seam, Barrel_HoopLo, Barrel_HoopHi, Barrel_Chime, Barrel_Rim)
- Materials: Barrel_Body, Barrel_Metal, Barrel_Rust
- Textures in `export/textures/`: Barrel_Body_alb.png, Barrel_Body_met.png, Barrel_Body_nrm.png, Barrel_Body_rgh.png, Barrel_Metal_alb.png, Barrel_Metal_met.png, Barrel_Metal_nrm.png, Barrel_Metal_rgh.png, Barrel_Rust_alb.png, Barrel_Rust_met.png, Barrel_Rust_nrm.png, Barrel_Rust_rgh.png
- Textures referenced in FBX: Barrel_Body_alb.png, Barrel_Body_met.png, Barrel_Body_nrm.png, Barrel_Body_rgh.png, Barrel_Metal_alb.png, Barrel_Metal_met.png, Barrel_Metal_nrm.png, Barrel_Metal_rgh.png, Barrel_Rust_alb.png, Barrel_Rust_met.png, Barrel_Rust_nrm.png, Barrel_Rust_rgh.png; all present on disk: True
- UV0 `UVMap` present on all meshes: True, range U [-2.41, 2.50] V [-0.95, 2.12]
- Zero-area triangles: 0; loose verts: 0; boundary (non-manifold) edges: 220; non-manifold edges (!=1,2 faces): 0
- Duplicate names: False; negative scale: False
- Movable-part pivots (source .blend): all at their documented pivot, rotation 0, scale 1
- Movable-part contact (each movable part touches another mesh <= 0.03 m): {'Barrel_Lid': 0.0, 'Barrel_BungA': 0.0, 'Barrel_BungB': 0.0, 'Barrel_Bolt0': 0.0, 'Barrel_Bolt1': 0.0, 'Barrel_Bolt2': 0.0, 'Barrel_Bolt3': 0.0, 'Barrel_Bolt4': 0.0, 'Barrel_Bolt5': 0.0, 'Barrel_HandlePlateL': 0.0, 'Barrel_HandlePlateR': 0.0, 'Barrel_Handle': 0.0}
- FBX re-import: every object rotation 0 or +90 deg about X (Blender FBX importer
  axis conversion, not file content); binary parse below is the Unity truth.
- UVs intentionally exceed 0..1 (tileable box/cylindrical UVs, 0.5 m tile): textures
  must use Repeat wrap in the importer (standard for tileable PBR sets).
- FBX: 202908 bytes; .blend: 982500 bytes

## Sockets (Unity coordinates)

- None (no socket specified for this prop).

## Handoff for Astra (PC rigging / edits)

- Start here: `source/PRP_Barrel_A.blend` (parts + pivots + collections) and
  `source/PRP_Barrel_A_build.py` (regenerates the .blend + FBX deterministically).
  Edit the BUILD SCRIPT, not the .blend, for shape changes — re-running it
  reproduces the asset; hand edits to the .blend are lost on rebuild.
- Rigging: select a part in `Rig_Movable` and rotate it — the origin is the
  pivot, so it swings correctly with no extra setup. Parts that move together
  share a pivot (see the parts table); rotate them by the same angle.
- FBX for Unity: `export/PRP_Barrel_A.fbx` (file name = ID), textures in
  `export/textures/` (Repeat wrap — UVs exceed 0..1 by design).
- Do not move the Signal Empty (Float) and do not change its rotation.

## Notes / remaining issues

- Front (-Y in Blender) verified visually in `preview/PRP_Barrel_A.png` only (script cannot judge facing).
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
MODEL id=596565584 name='Barrel_Lid\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=568663501 name='Barrel_Bolt0\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=541975696 name='Barrel_Bolt1\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=318420504 name='Barrel_Bolt2\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=133570777 name='Barrel_Bolt3\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=379429084 name='Barrel_Bolt4\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=722884576 name='Barrel_Bolt5\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=752838775 name='Barrel_BungA\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=192789454 name='Barrel_BungB\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=767340173 name='Barrel_Handle\x00\x01Model' type='Mesh'
    Lcl Translation [0.0, 1.0119999647140503, 0.0]
MODEL id=645807095 name='Barrel_HandlePlateL\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=974690466 name='Barrel_HandlePlateR\x00\x01Model' type='Mesh'
    Lcl Translation [-0.39500001072883606, 1.0049999952316284, 0.0]
MODEL id=458199340 name='Barrel_Body\x00\x01Model' type='Mesh'
MODEL id=108097543 name='Barrel_RustPatch\x00\x01Model' type='Mesh'
MODEL id=751316338 name='Barrel_RustPatch2\x00\x01Model' type='Mesh'
MODEL id=872881332 name='Barrel_Drip0\x00\x01Model' type='Mesh'
MODEL id=670627332 name='Barrel_Drip1\x00\x01Model' type='Mesh'
MODEL id=788336234 name='Barrel_Drip2\x00\x01Model' type='Mesh'
MODEL id=811045207 name='Barrel_Seam\x00\x01Model' type='Mesh'
MODEL id=963679479 name='Barrel_HoopLo\x00\x01Model' type='Mesh'
MODEL id=189939760 name='Barrel_HoopHi\x00\x01Model' type='Mesh'
MODEL id=798181459 name='Barrel_Chime\x00\x01Model' type='Mesh'
MODEL id=248119223 name='Barrel_Rim\x00\x01Model' type='Mesh'
```
