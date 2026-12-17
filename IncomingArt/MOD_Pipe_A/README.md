# MOD_Pipe_A (퀄리티 패스 v3 — 리깅 친화 구조, 2026-12-17)

## 개요
담수관 직선. 중심축 X, 원점 축 중앙. 양 끝 외경 0.56m, 플랜지 외경 0.64m. +X 끝에 게이트 밸브 휠(손잡이) + 용접 링 2개 + 플랜지 링 2개 + 데이터판.

## 제작
- 제작 도구: Blender 4.2.16 LTS (헤드리스, `~/blender/blender`), Blender Python(bpy) 스크립트로 신규 모델링
- 생성 스크립트: `source/MOD_Pipe_A.py` (공유 빌드 스크립트 `quality_B.py`, 6종 통합 — v2 `rebuild_B.py`의 후속)
- 사용한 소스: 외부 소스 없음. 기존 게임의 캐릭터·마크·무기·지도를 베끼거나 추출하지 않았고, 전부 새로 모델링했다. 이용 조건 문제 없음.
- v3 변경: 단일 Body 조인 폐기 → 기능별 분리 메시 + 루트 Empty `MOD_Pipe_A` + 컬렉션 `MOD_Pipe_A`. 모디파이어는 전부 적용됨(미적용 모디파이어 없음). 생성 스크립트는 고정 시드로 결정적 동작.
- 고정 문자·숫자·실존 로고·워터마크 없음. 작은 나사 수십 개는 생략.

## 실측
- 지정 치수: 4.00 x 0.64 x 0.64 m (폭 x 깊이 x 높이)
- 실제 치수: 4.130 x 0.640 x 0.640 m (오차 3.2% / 0.0% / 0.0%)
- 삼각형 수: 4700 (상한 6000, v2 대비 증가 — 퀄리티 패스)
- 메시 수: 20개 (부품별 분리, 아래 목록 참조)
- 재질: Pipe, Flange, Accent
- 텍스처 (`export/textures/`): accent_albedo.png, accent_metal.png, accent_normal.png, accent_rough.png, dark_albedo.png, dark_metal.png, dark_normal.png, dark_rough.png, flange_albedo.png, flange_metal.png, flange_normal.png, flange_rough.png, pipe_albedo.png, pipe_metal.png, pipe_normal.png, pipe_rough.png
- UV: UVMap 1세트. 텍스처는 절차적 생성(numpy fbm 노이즈 → PNG) 후 이미지 텍스처로 적용(알베도 sRGB, 러프니스·메탈릭·노멀 Non-Color). v3에서 variation 강화(texgen_B_v3.py, 파일명·크기·v 규칙 동일).
- 원점: pipe (루트 Empty `MOD_Pipe_A` 위치 (0,0,0), 회전 (0,0,0), 스케일 (1,1,1)). Unity Y-up, +Z 정면.

## 부품 목록 (리깅·수정용)
- 구조: 루트 Empty `MOD_Pipe_A` 아래 부품 메시 20개가 직접 자식으로 붙어 있음. 각 부품의 오브젝트 원점이 피벗이다. 기본 이름(Cube.001 등) 없음.
- 회전축 표기는 Blender 기준. FBX 내보내기(axis_forward '-Z', axis_up 'Y')에서 Blender X→Unity X, Blender Y→Unity -Z, Blender Z→Unity Y로 매핑된다.
- `Tube`: 1512 tri, 피벗 Blender (0.00, 0.00, 0.00), 회전축 - — static; centre pivot (axis X)
- `FlangeL`: 92 tri, 피벗 Blender (-1.85, 0.00, 0.00), 회전축 - — static; centre pivot
- `EndLipL`: 240 tri, 피벗 Blender (-1.98, 0.00, 0.00), 회전축 - — static; centre pivot
- `FlangeRingL`: 240 tri, 피벗 Blender (-1.90, 0.00, 0.00), 회전축 - — static; centre pivot
- `FlangeR`: 92 tri, 피벗 Blender (1.85, 0.00, 0.00), 회전축 - — static; centre pivot
- `EndLipR`: 240 tri, 피벗 Blender (1.98, 0.00, 0.00), 회전축 - — static; centre pivot
- `FlangeRingR`: 240 tri, 피벗 Blender (1.90, 0.00, 0.00), 회전축 - — static; centre pivot
- `Clamp0`: 288 tri, 피벗 Blender (-1.00, 0.00, 0.00), 회전축 - — static; centre pivot
- `Clamp1`: 288 tri, 피벗 Blender (0.00, 0.00, 0.00), 회전축 - — static; centre pivot
- `Clamp2`: 288 tri, 피벗 Blender (1.00, 0.00, 0.00), 회전축 - — static; centre pivot
- `WeldSeam`: 108 tri, 피벗 Blender (0.00, 0.00, 0.28), 회전축 - — static; centre pivot
- `WeldRing0`: 280 tri, 피벗 Blender (-0.60, 0.00, 0.00), 회전축 - — static; centre pivot
- `WeldRing1`: 280 tri, 피벗 Blender (0.60, 0.00, 0.00), 회전축 - — static; centre pivot
- `DataPlate`: 44 tri, 피벗 Blender (0.80, 0.00, 0.28), 회전축 - — static; centre pivot
- `ValveBody`: 60 tri, 피벗 Blender (2.02, 0.00, 0.00), 회전축 - — static; centre pivot
- `ValveStem`: 36 tri, 피벗 Blender (2.06, 0.00, 0.00), 회전축 - — static; centre pivot
- `ValveHandle`: 240 tri, 피벗 Blender (2.10, 0.00, 0.00), 회전축 X spin — spin about Blender X (= Unity X, pipe axis) to open/close
- `ValveSpoke0`: 44 tri, 피벗 Blender (2.10, 0.00, 0.00), 회전축 X spin — spoke of ValveHandle; spins with it
- `ValveSpoke1`: 44 tri, 피벗 Blender (2.10, 0.00, 0.00), 회전축 X spin — spoke of ValveHandle; spins with it
- `ValveHub`: 44 tri, 피벗 Blender (2.10, 0.00, 0.00), 회전축 X spin — hub of ValveHandle; spins with it
- 의도적 분리: 모든 부품은 다른 부품과 맞닿아 있거나(볼트·링·컵 등 부착물) 지면에 닿아 있다. 떠 있는 부품은 없다(검수에서 접촉 검사). Shells(Pylon)는 52개 조개가 하나의 메시로 합쳐진 것으로, 각각이 Column 면에 붙어 있다.

## 소켓 (Unity 기준 위치)
없음.

## 가동부
- 회전하는 가동부(관절·애니메이션 클립)는 없다. 전부 정지 장식이다.
- 다만 피벗이 잡혀 있어 Unity에서 바로 돌릴 수 있는 부품: MOD_Pipe_A의 ValveHandle/ValveSpoke0/1/ValveHub(Blender X축 = Unity X축, 파이프 축), SEA_Coral_A의 Branch/Twig/Sprout(베이스 피벗에서 X/Y 흔들림). 나머지 부품은 정적이며 피벗은 수정·교체용 기준점이다.

## 아스트라 인계 노트 (PC에서 이어받을 때)
- 열 파일: `source/MOD_Pipe_A.blend` — 컬렉션 `MOD_Pipe_A` 안에 루트 Empty `MOD_Pipe_A` + 부품 메시. Ground·라이트·카메라는 미리보기용으로만 쓰고 .blend에는 저장하지 않았다.
- 재생성: `source/MOD_Pipe_A.py`는 6종 통합 스크립트 `quality_B.py`의 사본이다. 한 종만 다시 만들려면 스크립트 끝의 MODELS 목록에서 해당 종만 남기고 voice-vm-1에서 `~/blender/blender -b --python quality_B.py`로 실행한다. 텍스처는 `texgen_B_v3.py`로 먼저 만들어야 한다(경로 `~/jellydrift/IncomingArt/<ID>/export/textures/`).
- 수정 시: 부품 단위로 선택·이동·교체하면 된다. 치수·앵커·반복 이음(3개 연결 틈 0.00m)은 verify_B3.py가 다시 검사한다. 재질 이름(Pipe/Flange/Accent 등)과 텍스처 파일명은 바꾸지 말 것.
- 이전 버전 백업: `source/backup_pre_quality/` (v2 .blend/.py/.fbx/README + 텍스처).

## 파일
- `source/MOD_Pipe_A.blend` (+ 생성 스크립트 `source/MOD_Pipe_A.py` + 실측 `source/measurements.json`)
- `export/MOD_Pipe_A.fbx` (지정 내보내기 설정: use_selection, MESH/EMPTY, axis_forward '-Z', axis_up 'Y', FBX_SCALE_ALL, use_triangles, colors LINEAR, mesh_smooth_type FACE)
- `export/textures/` PBR 텍스처 PNG (알베도·러프니스·메탈릭·노멀, 재질별 4장)
- `preview/MOD_Pipe_A.png` (1200x800, Eevee, 정면·측면·뒤 3/4·96px 축소 모습, 배경 중간 명도 청회색 #6E7F92)

## 검수 (FBX 재가져오기, 빈 씬)
- 방법: `~/jellydrift/scripts/verify_B3.py` 로 내보낸 FBX를 새 빈 씬에 다시 가져와 확인(검수 스크립트 실행 후 아래에 결과 추가).
- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.

## 검수 결과 (v3, FBX 재가져오기)
- 292/292 항목 통과. 상세: `source/check.json`
- 삼각형 4700 / 상한 6000, 실측 치수 [4.13, 0.64, 0.64] (지정 [4.0, 0.64, 0.64]), 부품 20개, 루트 Empty `MOD_Pipe_A`.
- 실패 항목 없음.
- 확인 항목: 크기·정면·루트·지면 접촉/앵커, 부품별 피벗·부모·이름, 면적 0 삼각형·비매니폴드 엣지·고립 정점·중복면·떠 있는 부품 없음, 음수 배율·중복 이름 없음, UV·재질·텍스처 존재, 반복 모듈 3개 연결 틈 0.00m(해당 시), 소스 .blend 모디파이어 전부 적용·컬렉션 정리.
- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.
