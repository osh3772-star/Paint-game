# SEA_Coral_A (퀄리티 패스 v3 — 리깅 친화 구조, 2026-12-17)

## 개요
굵은 파이프 산호 5개(폴립 컵 5개·곁가지 10개) + 새싹 3개 + 위성 바위 3개 + 자갈 4개가 바위 돋움에 붙은 군락. 위 밝은 조개색·금색 끝, 아래 차가운 청록 그라데이션은 알베도 텍스처에 포함.

## 제작
- 제작 도구: Blender 4.2.16 LTS (헤드리스, `~/blender/blender`), Blender Python(bpy) 스크립트로 신규 모델링
- 생성 스크립트: `source/SEA_Coral_A.py` (공유 빌드 스크립트 `quality_B.py`, 6종 통합 — v2 `rebuild_B.py`의 후속)
- 사용한 소스: 외부 소스 없음. 기존 게임의 캐릭터·마크·무기·지도를 베끼거나 추출하지 않았고, 전부 새로 모델링했다. 이용 조건 문제 없음.
- v3 변경: 단일 Body 조인 폐기 → 기능별 분리 메시 + 루트 Empty `SEA_Coral_A` + 컬렉션 `SEA_Coral_A`. 모디파이어는 전부 적용됨(미적용 모디파이어 없음). 생성 스크립트는 고정 시드로 결정적 동작.
- 고정 문자·숫자·실존 로고·워터마크 없음. 작은 나사 수십 개는 생략.

## 실측
- 지정 치수: 2.40 x 1.60 x 2.10 m (폭 x 깊이 x 높이)
- 실제 치수: 2.420 x 1.614 x 2.078 m (오차 0.8% / 0.9% / 1.0%)
- 삼각형 수: 11012 (상한 14000, v2 대비 증가 — 퀄리티 패스)
- 메시 수: 36개 (부품별 분리, 아래 목록 참조)
- 재질: Coral, RockC
- 텍스처 (`export/textures/`): coral_albedo.png, coral_metal.png, coral_normal.png, coral_rough.png, rockc_albedo.png, rockc_metal.png, rockc_normal.png, rockc_rough.png
- UV: UVMap 1세트. 텍스처는 절차적 생성(numpy fbm 노이즈 → PNG) 후 이미지 텍스처로 적용(알베도 sRGB, 러프니스·메탈릭·노멀 Non-Color). v3에서 variation 강화(texgen_B_v3.py, 파일명·크기·v 규칙 동일).
- 원점: ground (루트 Empty `SEA_Coral_A` 위치 (0,0,0), 회전 (0,0,0), 스케일 (1,1,1)). Unity Y-up, +Z 정면.

## 부품 목록 (리깅·수정용)
- 구조: 루트 Empty `SEA_Coral_A` 아래 부품 메시 36개가 직접 자식으로 붙어 있음. 각 부품의 오브젝트 원점이 피벗이다. 기본 이름(Cube.001 등) 없음.
- 회전축 표기는 Blender 기준. FBX 내보내기(axis_forward '-Z', axis_up 'Y')에서 Blender X→Unity X, Blender Y→Unity -Z, Blender Z→Unity Y로 매핑된다.
- `RockBase`: 1280 tri, 피벗 Blender (0.00, 0.00, 0.00), 회전축 - — static base; bottom centre pivot
- `RockSat0`: 80 tri, 피벗 Blender (0.85, 0.35, 0.00), 회전축 - — static; sits on RockBase
- `RockSat1`: 80 tri, 피벗 Blender (-0.80, 0.30, 0.00), 회전축 - — static; sits on RockBase
- `RockSat2`: 80 tri, 피벗 Blender (0.30, -0.62, 0.00), 회전축 - — static; sits on RockBase
- `Pebble0`: 20 tri, 피벗 Blender (1.00, -0.15, 0.00), 회전축 - — static; sits on RockBase
- `Pebble1`: 20 tri, 피벗 Blender (-0.95, 0.45, 0.00), 회전축 - — static; sits on RockBase
- `Pebble2`: 20 tri, 피벗 Blender (0.45, 0.62, 0.00), 회전축 - — static; sits on RockBase
- `Pebble3`: 20 tri, 피벗 Blender (-0.30, 0.68, 0.00), 회전축 - — static; sits on RockBase
- `Branch0`: 1160 tri, 피벗 Blender (0.55, 0.15, 0.36), 회전축 X/Y sway — sway about base pivot; tip at (0.82, 0.23, 2.04)
- `Twig0_0`: 260 tri, 피벗 Blender (0.60, 0.31, 1.04), 회전축 X/Y sway — sway about base pivot on Branch0
- `Twig0_1`: 260 tri, 피벗 Blender (0.70, 0.21, 1.40), 회전축 X/Y sway — sway about base pivot on Branch0
- `PolypCup0`: 120 tri, 피벗 Blender (0.82, 0.23, 2.06), 회전축 spin Z — polyp rim on Branch0 tip; spin about branch axis
- `PolypDisc0`: 44 tri, 피벗 Blender (0.82, 0.23, 2.05), 회전축 - — recessed polyp mouth (gold in texture v=1)
- `Branch1`: 1160 tri, 피벗 Blender (-0.60, -0.10, 0.36), 회전축 X/Y sway — sway about base pivot; tip at (-0.83, -0.16, 1.86)
- `Twig1_0`: 260 tri, 피벗 Blender (-0.64, -0.25, 0.97), 회전축 X/Y sway — sway about base pivot on Branch1
- `Twig1_1`: 260 tri, 피벗 Blender (-0.72, -0.15, 1.30), 회전축 X/Y sway — sway about base pivot on Branch1
- `Twig1_2`: 260 tri, 피벗 Blender (-0.80, -0.21, 1.66), 회전축 X/Y sway — sway about base pivot on Branch1
- `PolypCup1`: 120 tri, 피벗 Blender (-0.83, -0.16, 1.88), 회전축 spin Z — polyp rim on Branch1 tip; spin about branch axis
- `PolypDisc1`: 44 tri, 피벗 Blender (-0.83, -0.16, 1.88), 회전축 - — recessed polyp mouth (gold in texture v=1)
- `Branch2`: 1044 tri, 피벗 Blender (0.10, 0.45, 0.36), 회전축 X/Y sway — sway about base pivot; tip at (0.16, 0.68, 1.66)
- `Twig2_0`: 260 tri, 피벗 Blender (-0.00, 0.56, 0.89), 회전축 X/Y sway — sway about base pivot on Branch2
- `PolypCup2`: 120 tri, 피벗 Blender (0.17, 0.69, 1.68), 회전축 spin Z — polyp rim on Branch2 tip; spin about branch axis
- `PolypDisc2`: 44 tri, 피벗 Blender (0.17, 0.69, 1.67), 회전축 - — recessed polyp mouth (gold in texture v=1)
- `Branch3`: 1044 tri, 피벗 Blender (-0.15, -0.50, 0.36), 회전축 X/Y sway — sway about base pivot; tip at (-0.21, -0.70, 1.49)
- `Twig3_0`: 260 tri, 피벗 Blender (-0.04, -0.60, 0.83), 회전축 X/Y sway — sway about base pivot on Branch3
- `Twig3_1`: 260 tri, 피벗 Blender (-0.16, -0.62, 1.07), 회전축 X/Y sway — sway about base pivot on Branch3
- `PolypCup3`: 120 tri, 피벗 Blender (-0.21, -0.71, 1.51), 회전축 spin Z — polyp rim on Branch3 tip; spin about branch axis
- `PolypDisc3`: 44 tri, 피벗 Blender (-0.21, -0.71, 1.50), 회전축 - — recessed polyp mouth (gold in texture v=1)
- `Branch4`: 1044 tri, 피벗 Blender (0.75, -0.35, 0.36), 회전축 X/Y sway — sway about base pivot; tip at (0.92, -0.44, 1.29)
- `Twig4_0`: 260 tri, 피벗 Blender (0.86, -0.27, 0.75), 회전축 X/Y sway — sway about base pivot on Branch4
- `Twig4_1`: 260 tri, 피벗 Blender (0.85, -0.38, 0.95), 회전축 X/Y sway — sway about base pivot on Branch4
- `PolypCup4`: 120 tri, 피벗 Blender (0.92, -0.45, 1.31), 회전축 spin Z — polyp rim on Branch4 tip; spin about branch axis
- `PolypDisc4`: 44 tri, 피벗 Blender (0.92, -0.45, 1.30), 회전축 - — recessed polyp mouth (gold in texture v=1)
- `Sprout0`: 180 tri, 피벗 Blender (0.15, -0.15, 0.38), 회전축 X/Y sway — sway about base pivot on RockBase
- `Sprout1`: 180 tri, 피벗 Blender (-0.45, 0.35, 0.38), 회전축 X/Y sway — sway about base pivot on RockBase
- `Sprout2`: 180 tri, 피벗 Blender (0.85, 0.25, 0.38), 회전축 X/Y sway — sway about base pivot on RockBase
- 의도적 분리: 모든 부품은 다른 부품과 맞닿아 있거나(볼트·링·컵 등 부착물) 지면에 닿아 있다. 떠 있는 부품은 없다(검수에서 접촉 검사). Shells(Pylon)는 52개 조개가 하나의 메시로 합쳐진 것으로, 각각이 Column 면에 붙어 있다.

## 소켓 (Unity 기준 위치)
없음.

## 가동부
- 회전하는 가동부(관절·애니메이션 클립)는 없다. 전부 정지 장식이다.
- 다만 피벗이 잡혀 있어 Unity에서 바로 돌릴 수 있는 부품: MOD_Pipe_A의 ValveHandle/ValveSpoke0/1/ValveHub(Blender X축 = Unity X축, 파이프 축), SEA_Coral_A의 Branch/Twig/Sprout(베이스 피벗에서 X/Y 흔들림). 나머지 부품은 정적이며 피벗은 수정·교체용 기준점이다.

## 아스트라 인계 노트 (PC에서 이어받을 때)
- 열 파일: `source/SEA_Coral_A.blend` — 컬렉션 `SEA_Coral_A` 안에 루트 Empty `SEA_Coral_A` + 부품 메시. Ground·라이트·카메라는 미리보기용으로만 쓰고 .blend에는 저장하지 않았다.
- 재생성: `source/SEA_Coral_A.py`는 6종 통합 스크립트 `quality_B.py`의 사본이다. 한 종만 다시 만들려면 스크립트 끝의 MODELS 목록에서 해당 종만 남기고 voice-vm-1에서 `~/blender/blender -b --python quality_B.py`로 실행한다. 텍스처는 `texgen_B_v3.py`로 먼저 만들어야 한다(경로 `~/jellydrift/IncomingArt/<ID>/export/textures/`).
- 수정 시: 부품 단위로 선택·이동·교체하면 된다. 치수·앵커·반복 이음(3개 연결 틈 0.00m)은 verify_B3.py가 다시 검사한다. 재질 이름(Pipe/Flange/Accent 등)과 텍스처 파일명은 바꾸지 말 것.
- 이전 버전 백업: `source/backup_pre_quality/` (v2 .blend/.py/.fbx/README + 텍스처).

## 파일
- `source/SEA_Coral_A.blend` (+ 생성 스크립트 `source/SEA_Coral_A.py` + 실측 `source/measurements.json`)
- `export/SEA_Coral_A.fbx` (지정 내보내기 설정: use_selection, MESH/EMPTY, axis_forward '-Z', axis_up 'Y', FBX_SCALE_ALL, use_triangles, colors LINEAR, mesh_smooth_type FACE)
- `export/textures/` PBR 텍스처 PNG (알베도·러프니스·메탈릭·노멀, 재질별 4장)
- `preview/SEA_Coral_A.png` (1200x800, Eevee, 정면·측면·뒤 3/4·96px 축소 모습, 배경 중간 명도 청회색 #6E7F92)

## 검수 (FBX 재가져오기, 빈 씬)
- 방법: `~/jellydrift/scripts/verify_B3.py` 로 내보낸 FBX를 새 빈 씬에 다시 가져와 확인(검수 스크립트 실행 후 아래에 결과 추가).
- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.

## 검수 결과 (v3, FBX 재가져오기)
- 516/516 항목 통과. 상세: `source/check.json`
- 삼각형 11012 / 상한 14000, 실측 치수 [2.42, 1.614, 2.078] (지정 [2.4, 1.6, 2.1]), 부품 36개, 루트 Empty `SEA_Coral_A`.
- 실패 항목 없음.
- 확인 항목: 크기·정면·루트·지면 접촉/앵커, 부품별 피벗·부모·이름, 면적 0 삼각형·비매니폴드 엣지·고립 정점·중복면·떠 있는 부품 없음, 음수 배율·중복 이름 없음, UV·재질·텍스처 존재, 반복 모듈 3개 연결 틈 0.00m(해당 시), 소스 .blend 모디파이어 전부 적용·컬렉션 정리.
- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.
