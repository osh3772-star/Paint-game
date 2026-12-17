# SEA_Coral_A (재제작 v2 — 새 최종 기준, 2026-12-17)

## 개요
굵은 파이프 산호 5개 + 곁가지 7개 + 새싹 3개가 바위 돋움에 붙은 군락. 위 밝은 조개색·금색 끝, 아래 차가운 청록 그라데이션은 알베도 텍스처에 포함.

## 제작
- 제작 도구: Blender 4.2.16 LTS (헤드리스, `~/blender/blender`), Blender Python(bpy) 스크립트로 신규 모델링
- 생성 스크립트: `source/SEA_Coral_A.py` (공유 빌드 스크립트 `rebuild_B.py`, 6종 통합)
- 사용한 소스: 외부 소스 없음. 기존 게임의 캐릭터·마크·무기·지도를 베끼거나 추출하지 않았고, 전부 새로 모델링했다. 이용 조건 문제 없음.
- 새 최종 기준: 삼각형 예산 상한 폐기(약 10배 수준으로 형태 재구성), 꼭짓점 색 폐기 → PBR 텍스처 사용, 스무스 셰이딩·서브디비전·베벨 적극 사용, Eevee 미리보기(조명·그림자).
- 고정 문자·숫자·실존 로고·워터마크 없음. 작은 나사 수십 개는 생략.

## 실측
- 지정 치수: 2.40 x 1.60 x 2.10 m (폭 x 깊이 x 높이)
- 실제 치수: 2.410 x 1.604 x 2.049 m (오차 0.4% / 0.3% / 2.4%)
- 삼각형 수: 8860 (목표 수준 ~8500, 구 예산의 약 10배)
- 메시 수: 1 (Body, 단일 메시·복수 재질 슬롯)
- 재질: Coral, RockC
- 텍스처 (`export/textures/`): coral_albedo.png, coral_metal.png, coral_normal.png, coral_rough.png, rockc_albedo.png, rockc_metal.png, rockc_normal.png, rockc_rough.png
- UV: UVMap 1세트. 텍스처는 절차적 생성(numpy fbm 노이즈 → PNG) 후 이미지 텍스처로 적용(알베도 sRGB, 러프니스·메탈릭·노멀 Non-Color).
- 원점: ground (루트 Body 위치 (0,0,0), 회전 (0,0,0), 스케일 (1,1,1)). Unity Y-up, +Z 정면.

## 소켓 (Unity 기준 위치)
없음.

## 가동부
없음. 전부 정지 장식이라 가동 각도·간섭 없음.

## 파일
- `source/SEA_Coral_A.blend` (+ 생성 스크립트 `source/SEA_Coral_A.py`)
- `export/SEA_Coral_A.fbx` (지정 내보내기 설정: use_selection, MESH/EMPTY, axis_forward '-Z', axis_up 'Y', FBX_SCALE_ALL, use_triangles, colors LINEAR, mesh_smooth_type FACE)
- `export/textures/` PBR 텍스처 PNG (알베도·러프니스·메탈릭·노멀, 재질별 4장)
- `preview/SEA_Coral_A.png` (1200x800, Eevee, 정면·측면·뒤 3/4·96px 축소 모습, 배경 중간 명도 청회색 #6E7F92)

## 검수 (FBX 재가져오기, 빈 씬)
- 방법: `~/jellydrift/scripts/verify_B2.py` 로 내보낸 FBX를 새 빈 씬에 다시 가져와 확인.
- 결과: 삼각형 8860 / 한도 11050, 면적 0 삼각형 0개, 비매니폴드 엣지 0개, 고립 정점 0개, 동일면 중복 0개, 떠 있는 아일랜드 0개, 치수 오차 0.43% / 0.26% / 2.41%, 지면 접촉 min_z -0.0 PASS, 원본 .blend 루트 회전 0·스케일 1·UV 1세트, 텍스처 8장 전부 존재·참조 누락 없음, 음수 배율 없음, 중복 이름 없음. 미리보기 Eevee 3방향 + 96px 축소 재확인 완료(파랑/마젠타 얼룩·이음매 수정 후).
- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.
