# MOD_Fascia_A (재제작 v2 — 새 최종 기준, 2026-12-17)

## 개요
데크 옆판. X 4m 반복, 원점 윗변·뒷면 중앙, +Z(Unity) 바깥쪽. 플랭크 4단 + 노징 + 배튼 8개.

## 제작
- 제작 도구: Blender 4.2.16 LTS (헤드리스, `~/blender/blender`), Blender Python(bpy) 스크립트로 신규 모델링
- 생성 스크립트: `source/MOD_Fascia_A.py` (공유 빌드 스크립트 `rebuild_B.py`, 6종 통합)
- 사용한 소스: 외부 소스 없음. 기존 게임의 캐릭터·마크·무기·지도를 베끼거나 추출하지 않았고, 전부 새로 모델링했다. 이용 조건 문제 없음.
- 새 최종 기준: 삼각형 예산 상한 폐기(약 10배 수준으로 형태 재구성), 꼭짓점 색 폐기 → PBR 텍스처 사용, 스무스 셰이딩·서브디비전·베벨 적극 사용, Eevee 미리보기(조명·그림자).
- 고정 문자·숫자·실존 로고·워터마크 없음. 작은 나사 수십 개는 생략.

## 실측
- 지정 치수: 4.00 x 0.22 x 0.80 m (폭 x 깊이 x 높이)
- 실제 치수: 4.000 x 0.230 x 0.800 m (오차 0.0% / 4.5% / 0.0%)
- 삼각형 수: 3324 (목표 수준 ~3200, 구 예산의 약 10배)
- 메시 수: 1 (Body, 단일 메시·복수 재질 슬롯)
- 재질: Fascia, Dark
- 텍스처 (`export/textures/`): accent_albedo.png, accent_metal.png, accent_normal.png, accent_rough.png, dark_albedo.png, dark_metal.png, dark_normal.png, dark_rough.png, fascia_albedo.png, fascia_metal.png, fascia_normal.png, fascia_rough.png
- UV: UVMap 1세트. 텍스처는 절차적 생성(numpy fbm 노이즈 → PNG) 후 이미지 텍스처로 적용(알베도 sRGB, 러프니스·메탈릭·노멀 Non-Color).
- 원점: fascia (루트 Body 위치 (0,0,0), 회전 (0,0,0), 스케일 (1,1,1)). Unity Y-up, +Z 정면.

## 소켓 (Unity 기준 위치)
없음.

## 가동부
없음. 전부 정지 장식이라 가동 각도·간섭 없음.

## 파일
- `source/MOD_Fascia_A.blend` (+ 생성 스크립트 `source/MOD_Fascia_A.py`)
- `export/MOD_Fascia_A.fbx` (지정 내보내기 설정: use_selection, MESH/EMPTY, axis_forward '-Z', axis_up 'Y', FBX_SCALE_ALL, use_triangles, colors LINEAR, mesh_smooth_type FACE)
- `export/textures/` PBR 텍스처 PNG (알베도·러프니스·메탈릭·노멀, 재질별 4장)
- `preview/MOD_Fascia_A.png` (1200x800, Eevee, 정면·측면·뒤 3/4·96px 축소 모습, 배경 중간 명도 청회색 #6E7F92)

## 검수 (FBX 재가져오기, 빈 씬)
- 방법: `~/jellydrift/scripts/verify_B2.py` 로 내보낸 FBX를 새 빈 씬에 다시 가져와 확인.
- 결과: 삼각형 3324 / 한도 4160, 면적 0 삼각형 0개, 비매니폴드 엣지 0개, 고립 정점 0개, 동일면 중복 0개, 떠 있는 아일랜드 0개, 치수 오차 0% / 4.55% / 0%, 앵커 max_z 0.0·max_y 0.0 PASS, 3개 연결 이음새 틈 0.00 m·전체 폭 12.00 m PASS, 원본 .blend 루트 회전 0·스케일 1·UV 1세트, 텍스처 12장 전부 존재·참조 누락 없음, 음수 배율 없음, 중복 이름 없음. 미리보기 Eevee 3방향 + 96px 축소 재확인 완료(라임 띠 위치 수정 후).
- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.
