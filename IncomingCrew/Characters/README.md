# Rig-ready — Splatoon characters TRELLIS v1 (octoling / inkling-variant / smallfry)

Source: `/mnt/data/splatoon-characters/models/{octoling,inkling-variant,smallfry}.glb`
(TRELLIS.2 v1, seed 2026; raw high-poly GLBs kept untouched in `models/`).
Made 2026-12-17 on voice-vm-1 (Blender 4.2 headless), script `~/trellis-rigprep4.py`
(adapted from `~/trellis-rigprep3.py`, Inkling v2 pipeline).

## Files

| File | Size | Contents |
|---|---|---|
| `Octoling_rigready.blend` | 8.4M | Octoling body, 6 parts, no texture |
| `Octoling_rigready.fbx` | 1.4M | Same, FBX for Unity/Blender 5.3 |
| `Headphones_Octoling.blend` | 5.4M | Red headphones extracted from the octoling |
| `Headphones_Octoling.fbx` | 122K | Same, FBX |
| `InklingVariant_rigready.blend` | 9.4M | Inkling-variant body, 5 parts, no texture |
| `InklingVariant_rigready.fbx` | 1.1M | Same, FBX |
| `Slosher_Inkling.blend` | 7.5M | Slosher weapon extracted from the inkling |
| `Slosher_Inkling.fbx` | 333K | Same, FBX |
| `Smallfry_rigready.blend` | 11M | Smallfry body, 6 parts, no texture |
| `Smallfry_rigready.fbx` | 1.3M | Same, FBX |
| `previews/*.png` | — | Color-coded parts, front/side/persp per file (15 renders) |
| `*_parts.json` | — | Per-part verts/faces/non-manifold counts from the prep run |

## Parts (`.blend` re-check verified; FBX re-import verified, scale 1.0)

### Octoling — body 67,281 faces / 33,105 verts, height 1.590 m, feet z = 0

| Part | Faces | Verts |
|---|---|---|
| Head | 44,255 | 20,921 |
| Arm_R | 9,792 | 5,169 |
| Torso | 7,163 | 4,006 |
| Arm_L | 3,203 | 1,486 |
| Leg_R | 1,929 | 1,028 |
| Leg_L | 939 | 495 |
| **Body total** | **67,281** | **33,105** |
| Headphones_Octoling (separate file) | 5,255 | 2,492 |

### Inkling-variant — body 54,951 faces / 26,213 verts, height 1.600 m, feet z = 0

| Part | Faces | Verts |
|---|---|---|
| Head | 14,980 | 6,581 |
| Leg_R | 13,608 | 6,310 |
| Arm_L | 12,231 | 5,537 |
| Leg_L | 7,959 | 3,666 |
| Torso | 6,173 | 4,119 |
| **Body total** | **54,951** | **26,213** |
| Slosher (separate file) | 15,799 | 7,647 |

No separate Arm_R: the right arm is fused into the slosher grip and went
with the weapon. See defects.

### Smallfry — body 64,361 faces / 31,588 verts, height 0.500 m, tail tip z = 0

| Part | Faces | Verts |
|---|---|---|
| Body | 17,583 | 11,054 |
| Head | 15,876 | 7,097 |
| Tail | 15,765 | 6,463 |
| Fin_L | 7,606 | 3,430 |
| Fin_R | 6,665 | 3,088 |
| Crest | 866 | 456 |
| **Body total** | **64,361** | **31,588** |

## Pose / size / orientation

- **None of the three is a T/A pose** (dynamic TRELLIS poses, kept as-is;
  do not mirror — all three are asymmetric).
- Octoling: standing, slight lean, head tilted down/forward, both arms
  forward holding the headphones (now a separate file). Legs slightly
  apart, one foot forward. Width ≈ 0.90 m.
- Inkling-variant: dynamic lunge, both hands on the slosher (now a separate
  file), left arm bent across the body. Width ≈ 1.95 m (horns + lunge stance).
- Smallfry: head-up / tail-down fish, slight tilt, mouth open. No legs;
  the tail tip touches z = 0. Width ≈ 0.62 m.
- Blender front is -Y; FBX exported with axis_forward=-Z, axis_up=Y so Unity
  front is +Z (same convention as Inkling v2). Root at origin, scale 1.
- Hands are NOT separate meshes — they ride with the arms (octoling) or are
  fused into the weapon grip (inkling-variant). Smallfry has no hands.
- Accessories keep character-space coordinates (headphones z 0.72–1.02,
  slosher z 0.47–1.01) — they float at chest height by design, so the
  feet-z check does not apply to them.

## How it was made

1. Voxel remesh 0.0035 m of the raw TRELLIS mesh (~950k faces imported ->
   ~330k faces).
2. Merge doubles + recalc normals, decimate to 80,000 faces.
3. Whole-mesh tiny-component cleanup (bmesh BFS), then scale to target
   height (1.6 / 1.6 / 0.5 m), feet/tail at Z = 0, centered X/Y.
4. Split by space boxes (headphones/slosher first, then head, arms, legs /
   fins, tail, crest; remainder = torso/body).
5. Per part: delete tiny disconnected components (<1% of part faces) —
   this removed the floating fragments. Smooth shading on.
6. Accessories exported to their own .blend + .fbx; character files are
   body-only.

Pipeline notes: `separate(LOOSE)+join` shatters parts and BFS cleanup must
never run on a non-remeshed TRELLIS soup mesh (same lessons as Inkling v2).
Accessory `.blend` files are saved from a temp full-scene blend, NOT via an
FBX round-trip: the first octoling run showed the FBX exporter drops a few
sliver faces, which shifted the re-imported accessory bbox. The FBX files
themselves still lose ~0.1–0.3% faces to the exporter dropping degenerate
faces (character FBX totals: octoling 67,179; inkling-variant 54,836;
smallfry 64,191; headphones 5,250; slosher 15,765).

## Known defects (read before rigging)

- **Surface is lacy / holey** in places — worst on the octoling tentacle
  hair, the inkling helmet horns, and the smallfry fins/tail. The TRELLIS
  source mesh is thin and fragmented; voxel remesh + decimate keeps that
  character. Silhouette and part boundaries are correct, but Astra should
  expect hole-filling / sculpt cleanup. These are rigging bases, not
  finished game assets.
- Non-manifold edges remain: octoling ~9,800, inkling-variant ~8,900,
  smallfry ~12,400 across the body (per part 55–5,400). Zero-area faces: 0.
- **No UVs / no texture on any character.** Voxel remesh drops them. The
  original textured GLBs are in `/mnt/data/splatoon-characters/models/` —
  re-apply or redo the texture from them.
- Octoling: the left hand + forearm fragments gripping the headphones stayed
  fused to the torso chest (pink ball in the part preview); Arm_L is only
  the outer upper arm. The grey backpack stays with the torso.
- Inkling-variant: no Arm_R (fused into the slosher grip). A spiky yellow
  ink-drip fragment from the slosher is attached to Leg_R (visible at the
  far left in the part preview) — delete it or reassign it to the slosher.
- Smallfry: the crest is small (866 faces) and the mouth/tongue are part of
  Body; the eyes are part of Head.
- Accessories are rough TRELLIS extractions: the headphone cups are lacy
  and carry fused finger fragments; the slosher carries fused hand
  fragments. Usable as held props, not as standalone hero assets.

## Astra's tasks (PC Blender 5.3)

1. Add armature + weights (octoling 6 parts, inkling-variant 5 parts,
   smallfry 6 parts; hands ride with the arms).
2. Clean holes / strings, especially octoling head/hair, inkling helmet
   horns, smallfry fins and tail; fill the head if needed.
3. Octoling: clean the left-hand / torso-chest junction; decide whether the
   fused hand stays on the torso or moves to the headphones.
4. Inkling-variant: decide Arm_R — rebuild it or rig the slosher grip as the
   hand; delete the ink drip from Leg_R (or move it to the slosher).
5. Confirm heights (octoling 1.59 m, inkling-variant 1.60 m, smallfry
   0.50 m), feet/tail at z = 0, +Z front.
6. Re-apply texture from the original `models/*.glb` files or re-texture.
7. Place the accessories in the hands (they are in character-space
   coordinates already).

## Previews

`previews/` — color-coded parts, front/side/persp for each of the 5 files.
Original textured previews: `/mnt/data/splatoon-characters/previews/`.

## T-pose 변환 (2026-12-17 20:30 KST)

- 원본 rig-ready 파일은 건드리지 않음. `<이름>_tpose.blend` + `<이름>_tpose.fbx` 별도 저장.
- 방법: 부위 원점이 전부 (0,0,0)이라 PCA로 관절 피벗 추정 → 팔(Arm_L/R, Fin_L/R)을 어깨 중심으로 수평, 다리를 수직으로 강체 회전. 리메시 없음.
- 검증: FBX 재임포트 3종 PASS. 옥토링 높이 1.6m, 발 z=0. 잉클링 변형 1.6m, 발 z=0. 스몰프라이 0.5m, 발 z=0. 정면 +Z, 스케일 1.
- 높이 조정: 다리를 펴면 원래 웅크린 자세보다 키가 커짐 (옥토링 1.829m, 잉클링 2.473m, 스몰프라이 0.542m) → 균일 스케일로 목표 높이로 맞춤 (0.875 / 0.647 / 0.922). 비율은 유지됨.
- 알려진 결함 (아스트라 리깅 시 정리 필요):
  - 어깨 이음새 벌어짐: 팔을 돌리면 어깨와 몸통 사이에 틈이 생김. 메우는 건 리깅 몫.
  - 옥토링 Arm_L은 바깥 위팔만 분리됨 (손·팔뚝은 가슴에 융합) — T자세에서도 짧은 스텁으로 남음.
  - 잉클링 변형은 Arm_R 분리 부위 없음 (오른팔이 슬로셔 그립에 융합) — 오른팔 T자세 불가, 슬로셔와 함께 처리할 것.
  - 다리는 무릎이 굽은 채 강체 회전돼서 발이 모이거나 겹칠 수 있음 (곧게 펴는 건 리깅에서).
  - 액세서리(헤드폰, 슬로셔)는 원래 위치 그대로 파일에 포함 — 손이 이동해서 공중에 뜬 상태. 리깅 시 손에 재배치할 것.
  - 스몰프라이: 지느러미(Fin_L/R)를 팔처럼 수평으로 펼침. 다리 없음.
- 미리보기: previews/*_tpose_front.png (부위별 색상 렌더).
