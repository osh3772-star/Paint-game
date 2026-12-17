# MOD_Fascia_A (퀄리티 패스 v3 — 리깅 친화 구조, 2026-12-17)

## 개요
데크 옆판. X 4m 반복, 원점 윗변·뒷면 중앙, +Z(Unity) 바깥쪽. 플랭크 4단 + 노징 + 배튼 8개 + 볼트 16개 + 이음매 8개 + 하단 마찰대.

## 제작
- 제작 도구: Blender 4.2.16 LTS (헤드리스, `~/blender/blender`), Blender Python(bpy) 스크립트로 신규 모델링
- 생성 스크립트: `source/MOD_Fascia_A.py` (공유 빌드 스크립트 `quality_B.py`, 6종 통합 — v2 `rebuild_B.py`의 후속)
- 사용한 소스: 외부 소스 없음. 기존 게임의 캐릭터·마크·무기·지도를 베끼거나 추출하지 않았고, 전부 새로 모델링했다. 이용 조건 문제 없음.
- v3 변경: 단일 Body 조인 폐기 → 기능별 분리 메시 + 루트 Empty `MOD_Fascia_A` + 컬렉션 `MOD_Fascia_A`. 모디파이어는 전부 적용됨(미적용 모디파이어 없음). 생성 스크립트는 고정 시드로 결정적 동작.
- 고정 문자·숫자·실존 로고·워터마크 없음. 작은 나사 수십 개는 생략.

## 실측
- 지정 치수: 4.00 x 0.22 x 0.80 m (폭 x 깊이 x 높이)
- 실제 치수: 4.000 x 0.231 x 0.800 m (오차 0.0% / 4.8% / 0.0%)
- 삼각형 수: 4184 (상한 6000, v2 대비 증가 — 퀄리티 패스)
- 메시 수: 50개 (부품별 분리, 아래 목록 참조)
- 재질: Fascia, Dark
- 텍스처 (`export/textures/`): accent_albedo.png, accent_metal.png, accent_normal.png, accent_rough.png, dark_albedo.png, dark_metal.png, dark_normal.png, dark_rough.png, fascia_albedo.png, fascia_metal.png, fascia_normal.png, fascia_rough.png
- UV: UVMap 1세트. 텍스처는 절차적 생성(numpy fbm 노이즈 → PNG) 후 이미지 텍스처로 적용(알베도 sRGB, 러프니스·메탈릭·노멀 Non-Color). v3에서 variation 강화(texgen_B_v3.py, 파일명·크기·v 규칙 동일).
- 원점: fascia (루트 Empty `MOD_Fascia_A` 위치 (0,0,0), 회전 (0,0,0), 스케일 (1,1,1)). Unity Y-up, +Z 정면.

## 부품 목록 (리깅·수정용)
- 구조: 루트 Empty `MOD_Fascia_A` 아래 부품 메시 50개가 직접 자식으로 붙어 있음. 각 부품의 오브젝트 원점이 피벗이다. 기본 이름(Cube.001 등) 없음.
- 회전축 표기는 Blender 기준. FBX 내보내기(axis_forward '-Z', axis_up 'Y')에서 Blender X→Unity X, Blender Y→Unity -Z, Blender Z→Unity Y로 매핑된다.
- `Panel0`: 432 tri, 피벗 Blender (0.00, -0.11, -0.09), 회전축 - — static panel; centre pivot
- `Panel1`: 432 tri, 피벗 Blender (0.00, -0.11, -0.29), 회전축 - — static panel; centre pivot
- `Panel2`: 432 tri, 피벗 Blender (0.00, -0.11, -0.48), 회전축 - — static panel; centre pivot
- `Panel3`: 432 tri, 피벗 Blender (0.00, -0.11, -0.68), 회전축 - — static panel; centre pivot
- `JointStrip0_0`: 44 tri, 피벗 Blender (-1.20, -0.22, -0.09), 회전축 - — butt joint on Panel0
- `JointStrip0_1`: 44 tri, 피벗 Blender (0.80, -0.22, -0.09), 회전축 - — butt joint on Panel0
- `JointStrip1_0`: 44 tri, 피벗 Blender (-0.40, -0.22, -0.29), 회전축 - — butt joint on Panel1
- `JointStrip1_1`: 44 tri, 피벗 Blender (1.40, -0.22, -0.29), 회전축 - — butt joint on Panel1
- `JointStrip2_0`: 44 tri, 피벗 Blender (-1.60, -0.22, -0.48), 회전축 - — butt joint on Panel2
- `JointStrip2_1`: 44 tri, 피벗 Blender (0.40, -0.22, -0.48), 회전축 - — butt joint on Panel2
- `JointStrip3_0`: 44 tri, 피벗 Blender (-0.80, -0.22, -0.68), 회전축 - — butt joint on Panel3
- `JointStrip3_1`: 44 tri, 피벗 Blender (1.20, -0.22, -0.68), 회전축 - — butt joint on Panel3
- `Nosing`: 60 tri, 피벗 Blender (0.00, -0.20, -0.03), 회전축 - — static; centre pivot
- `TopCap`: 108 tri, 피벗 Blender (0.00, -0.11, -0.04), 회전축 - — static; centre pivot
- `DripEdge`: 108 tri, 피벗 Blender (0.00, -0.20, -0.76), 회전축 - — static; centre pivot
- `RubStrip`: 108 tri, 피벗 Blender (0.00, -0.22, -0.78), 회전축 - — static; embedded in Panel3 bottom edge
- `Rib0`: 108 tri, 피벗 Blender (-1.75, -0.22, -0.40), 회전축 - — static rib; centre pivot
- `RibBolt0_0`: 20 tri, 피벗 Blender (-1.75, -0.23, -0.15), 회전축 - — bolt on Rib0
- `RibBolt0_1`: 20 tri, 피벗 Blender (-1.75, -0.23, -0.65), 회전축 - — bolt on Rib0
- `Rib1`: 108 tri, 피벗 Blender (-1.25, -0.22, -0.40), 회전축 - — static rib; centre pivot
- `RibBolt1_0`: 20 tri, 피벗 Blender (-1.25, -0.23, -0.15), 회전축 - — bolt on Rib1
- `RibBolt1_1`: 20 tri, 피벗 Blender (-1.25, -0.23, -0.65), 회전축 - — bolt on Rib1
- `Rib2`: 108 tri, 피벗 Blender (-0.75, -0.22, -0.40), 회전축 - — static rib; centre pivot
- `RibBolt2_0`: 20 tri, 피벗 Blender (-0.75, -0.23, -0.15), 회전축 - — bolt on Rib2
- `RibBolt2_1`: 20 tri, 피벗 Blender (-0.75, -0.23, -0.65), 회전축 - — bolt on Rib2
- `Rib3`: 108 tri, 피벗 Blender (-0.25, -0.22, -0.40), 회전축 - — static rib; centre pivot
- `RibBolt3_0`: 20 tri, 피벗 Blender (-0.25, -0.23, -0.15), 회전축 - — bolt on Rib3
- `RibBolt3_1`: 20 tri, 피벗 Blender (-0.25, -0.23, -0.65), 회전축 - — bolt on Rib3
- `Rib4`: 108 tri, 피벗 Blender (0.25, -0.22, -0.40), 회전축 - — static rib; centre pivot
- `RibBolt4_0`: 20 tri, 피벗 Blender (0.25, -0.23, -0.15), 회전축 - — bolt on Rib4
- `RibBolt4_1`: 20 tri, 피벗 Blender (0.25, -0.23, -0.65), 회전축 - — bolt on Rib4
- `Rib5`: 108 tri, 피벗 Blender (0.75, -0.22, -0.40), 회전축 - — static rib; centre pivot
- `RibBolt5_0`: 20 tri, 피벗 Blender (0.75, -0.23, -0.15), 회전축 - — bolt on Rib5
- `RibBolt5_1`: 20 tri, 피벗 Blender (0.75, -0.23, -0.65), 회전축 - — bolt on Rib5
- `Rib6`: 108 tri, 피벗 Blender (1.25, -0.22, -0.40), 회전축 - — static rib; centre pivot
- `RibBolt6_0`: 20 tri, 피벗 Blender (1.25, -0.23, -0.15), 회전축 - — bolt on Rib6
- `RibBolt6_1`: 20 tri, 피벗 Blender (1.25, -0.23, -0.65), 회전축 - — bolt on Rib6
- `Rib7`: 108 tri, 피벗 Blender (1.75, -0.22, -0.40), 회전축 - — static rib; centre pivot
- `RibBolt7_0`: 20 tri, 피벗 Blender (1.75, -0.23, -0.15), 회전축 - — bolt on Rib7
- `RibBolt7_1`: 20 tri, 피벗 Blender (1.75, -0.23, -0.65), 회전축 - — bolt on Rib7
- `Groove0`: 44 tri, 피벗 Blender (0.00, -0.22, -0.19), 회전축 - — static; centre pivot
- `Groove1`: 44 tri, 피벗 Blender (0.00, -0.22, -0.39), 회전축 - — static; centre pivot
- `Groove2`: 44 tri, 피벗 Blender (0.00, -0.22, -0.58), 회전축 - — static; centre pivot
- `BackRail`: 108 tri, 피벗 Blender (0.00, -0.02, -0.65), 회전축 - — static; centre pivot (hidden inside panels)
- `EndCapL`: 108 tri, 피벗 Blender (-1.97, -0.11, -0.40), 회전축 - — static end cap; centre pivot
- `EndBoltL_0`: 20 tri, 피벗 Blender (-2.00, -0.11, -0.20), 회전축 - — bolt on EndCapL
- `EndBoltL_1`: 20 tri, 피벗 Blender (-2.00, -0.11, -0.60), 회전축 - — bolt on EndCapL
- `EndCapR`: 108 tri, 피벗 Blender (1.97, -0.11, -0.40), 회전축 - — static end cap; centre pivot
- `EndBoltR_0`: 20 tri, 피벗 Blender (2.00, -0.11, -0.20), 회전축 - — bolt on EndCapR
- `EndBoltR_1`: 20 tri, 피벗 Blender (2.00, -0.11, -0.60), 회전축 - — bolt on EndCapR
- 의도적 분리: 모든 부품은 다른 부품과 맞닿아 있거나(볼트·링·컵 등 부착물) 지면에 닿아 있다. 떠 있는 부품은 없다(검수에서 접촉 검사). Shells(Pylon)는 52개 조개가 하나의 메시로 합쳐진 것으로, 각각이 Column 면에 붙어 있다.

## 소켓 (Unity 기준 위치)
없음.

## 가동부
- 회전하는 가동부(관절·애니메이션 클립)는 없다. 전부 정지 장식이다.
- 다만 피벗이 잡혀 있어 Unity에서 바로 돌릴 수 있는 부품: MOD_Pipe_A의 ValveHandle/ValveSpoke0/1/ValveHub(Blender X축 = Unity X축, 파이프 축), SEA_Coral_A의 Branch/Twig/Sprout(베이스 피벗에서 X/Y 흔들림). 나머지 부품은 정적이며 피벗은 수정·교체용 기준점이다.

## 아스트라 인계 노트 (PC에서 이어받을 때)
- 열 파일: `source/MOD_Fascia_A.blend` — 컬렉션 `MOD_Fascia_A` 안에 루트 Empty `MOD_Fascia_A` + 부품 메시. Ground·라이트·카메라는 미리보기용으로만 쓰고 .blend에는 저장하지 않았다.
- 재생성: `source/MOD_Fascia_A.py`는 6종 통합 스크립트 `quality_B.py`의 사본이다. 한 종만 다시 만들려면 스크립트 끝의 MODELS 목록에서 해당 종만 남기고 voice-vm-1에서 `~/blender/blender -b --python quality_B.py`로 실행한다. 텍스처는 `texgen_B_v3.py`로 먼저 만들어야 한다(경로 `~/jellydrift/IncomingArt/<ID>/export/textures/`).
- 수정 시: 부품 단위로 선택·이동·교체하면 된다. 치수·앵커·반복 이음(3개 연결 틈 0.00m)은 verify_B3.py가 다시 검사한다. 재질 이름(Pipe/Flange/Accent 등)과 텍스처 파일명은 바꾸지 말 것.
- 이전 버전 백업: `source/backup_pre_quality/` (v2 .blend/.py/.fbx/README + 텍스처).

## 파일
- `source/MOD_Fascia_A.blend` (+ 생성 스크립트 `source/MOD_Fascia_A.py` + 실측 `source/measurements.json`)
- `export/MOD_Fascia_A.fbx` (지정 내보내기 설정: use_selection, MESH/EMPTY, axis_forward '-Z', axis_up 'Y', FBX_SCALE_ALL, use_triangles, colors LINEAR, mesh_smooth_type FACE)
- `export/textures/` PBR 텍스처 PNG (알베도·러프니스·메탈릭·노멀, 재질별 4장)
- `preview/MOD_Fascia_A.png` (1200x800, Eevee, 정면·측면·뒤 3/4·96px 축소 모습, 배경 중간 명도 청회색 #6E7F92)

## 검수 (FBX 재가져오기, 빈 씬)
- 방법: `~/jellydrift/scripts/verify_B3.py` 로 내보낸 FBX를 새 빈 씬에 다시 가져와 확인(검수 스크립트 실행 후 아래에 결과 추가).
- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.

## 검수 결과 (v3, FBX 재가져오기)
- 713/713 항목 통과. 상세: `source/check.json`
- 삼각형 4184 / 상한 6000, 실측 치수 [4.0, 0.231, 0.8] (지정 [4.0, 0.22, 0.8]), 부품 50개, 루트 Empty `MOD_Fascia_A`.
- 실패 항목 없음.
- 확인 항목: 크기·정면·루트·지면 접촉/앵커, 부품별 피벗·부모·이름, 면적 0 삼각형·비매니폴드 엣지·고립 정점·중복면·떠 있는 부품 없음, 음수 배율·중복 이름 없음, UV·재질·텍스처 존재, 반복 모듈 3개 연결 틈 0.00m(해당 시), 소스 .blend 모디파이어 전부 적용·컬렉션 정리.
- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.
