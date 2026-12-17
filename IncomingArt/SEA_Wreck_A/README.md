# SEA_Wreck_A (v2 — PBR 고퀄 리빌드)

## 제작 도구와 버전
- Blender 4.2.16 LTS, headless (`blender -b --factory-startup -noaudio --python`)
- 생성 스크립트: `source/build_SEA_Wreck_A.py` (+ 공용 헬퍼 `source/jd2_lib.py`), 전부 Blender Python(bpy)으로 새로 모델링
- 프로시저럴 PBR 재질(노이즈·러스트 패치)을 Cycles로 베이크해 PNG 텍스처로 저장, Eevee로 미리보기 렌더
- 내보내기: FBX, `axis_forward=-Z, axis_up=Y, use_space_transform=True, bake_space_transform=True, use_triangles=True, colors_type=LINEAR, mesh_smooth_type=FACE, path_mode=AUTO`

## 사용한 소스와 이용 조건
- 외부 소스 없음. 기존 게임의 캐릭터/마크/무기/지도 파일을 베끼거나 추출하지 않았고, 모든 지오메트리·재질·텍스처를 위 스크립트로 새로 만들었다.
- 스무스 셰이딩 + 각도 제한 베벨 + 서브디비전으로 형태를 만들었으며, 박스·원통을 그대로 붙인 형태는 쓰지 않았다.
- 고정 문자/숫자/실존 로고/워터마크 없음. 렌즈는 불투명 색면 + 흰 반사점(발광 포함).

## 실제 치수
- 목표: 6.60 x 3.80 x 3.20 m (X x Y x Z)
- LOD0 실측: 6.78 x 3.90 x 3.24 m (X x Y x Z) (z 범위 -0.70 .. 2.54 m)
- LOD1 실측: 6.76 x 3.88 x 3.24 m (X x Y x Z)
- 각 축 목표 대비 ±5%% 이내 (검수에서 확인).

## 삼각형 수 / 메시 수 / 재질 / 텍스처
- LOD0: 23284 tris (v2 17176 → HQ2A 23284), 메시 1개
- LOD1: 8148 tris (LOD0 실측의 35.0%, 40% 이하)
- 재질: PBR_SEA_Wreck_A_Body, Team
- Team 파트는 흰 베이스 재질(게임이 색을 곱함).
- 텍스처 (`export/textures/`, PNG):
  - `albedo`: SEA_Wreck_A_Body_albedo.png
  - `rough`: SEA_Wreck_A_Body_rough.png
  - `normal`: SEA_Wreck_A_Body_normal.png
  - `metal`: SEA_Wreck_A_Body_metal.png
  - `emit`: SEA_Wreck_A_Body_emit.png
- UV: Smart UV Project, 유효한 UV0 한 세트. 스무스 셰이딩 적용.

## 소켓 (Unity 기준 위치, m)
Unity 좌표 = Blender (x, y, z) -> (x, z, -y). 앞방향 +Z (Unity).

## 가동 각도와 간섭 주의사항
- 가동 부품·소켓 없음. 원점은 수선 중앙(수선 아래 0.7m, 위 약 2.5m).
- 좌현으로 3도 기울어진 자세가 지오메트리에 baked돼 있다(오브젝트 회전은 0). 물에 띄울 때 수선에 맞춘다.
- 갑판은 선수 절반만 남아 있고 후방은 열려 있어 어두운 내부(바닥·늑골·절단면 림)가 보인다. 절단면은 의도된 열린 면이다.
- 우현 선측의 Team 판(흰 꼭짓점)은 게임에서 팀색으로 표시된다.

## 검수
- 검수 도구: 내보낸 FBX를 새 빈 씬에 다시 가져와 확인 (`verify2.py`).
- 결과: 40개 항목 통과, 0개 실패.
- 확인 항목: 미터 치수(±5%%), 삼각형 수(LOD1 40%% 이하), 정면(-Y), 루트 위치/회전 0·스케일 1, 접지면/수선 접촉, 면적 0 삼각형·떠 있는 부품·음수 배율·중복 이름 없음, 스무스 셰이딩, UV0, 필수 부품/소켓 각 1개, 텍스처 파일 존재 + FBX 참조, Team 파트 주황/파랑 번갈아 표시 시 다른 영역 색 불변.

## HQ 패스 2A (2026-12-17, 퀄리티 100배 + 리깅 친화)

v2 결과물에 적용한 패스. ID·치수(±5%)·소켓 위치/축·FBX 파일명은 유지했다.

### 추가한 디테일

- 선체: 녹 줄무늬 12개 + 플레이트 심(2단)으로 흰 평면 해소, 선수 스템 대신 부러진 마스트·굴뚝 스텁, 갑판 가장자리 레일 추가
- 절단면 림: 어두운 rubber → corroded + collect 코너 마커 4개
- 내부 밝힘: 내부 로프트·바닥 rubber → shell_dark, 내벽 패널·크레이트 2개·매달린 lens 램프 추가 (절단면이 어둡던 문제 해소)
- PBR variation 강화: shell 얼룩 대비·녹 면적 확대 (jd2_lib)

### 부품 목록 (리깅)

| 부품 | 종류 | 피벗 (Blender / Unity, m) | 회전축·가동 범위 | 비고 |
|---|---|---|---|---|
| Body | 정적 | — | — | 선체·내부·갑판·절단면 |

가동 부품·소켓 없음. 원점은 수선 중앙(수선 아래 0.7 m, 위 약 2.5 m). 좌현 3도 기울기가 지오메트리에 baked돼 있다 (오브젝트 회전 0).

### 리깅 노트

- 움직이는 부품(Radar·Rotor·Turn)은 본체와 분리된 별도 메시이며, 오브젝트 원점이 피벗을 정확히 지난다. 중립 자세(회전 0)에서 FBX로 내보냈다.
- 부품명은 전부 기능명(Body/Radar/Rotor/Turn/Dock/Signal)이며 Cube.001 같은 임시 이름은 없다.
- 소켓은 Empty 오브젝트로 저장돼 있다. 가동 부품에 딸린 소켓(Crane Dock)은 중립 자세 위치이며, 회전 시 위치는 위 표의 식으로 계산한다.
- LOD1도 같은 부품·소켓 구조이며 소켓 위치는 LOD0과 동일하다 (검수에서 확인).

### 모디파이어·컬렉션

- 모디파이어는 전부 적용된 상태다 (라이브 모디파이어 0개 — hq_check 6개 항목 통과, 0개 실패).
- .blend에는 `SEA_Wreck_A` 컬렉션이 있으며 LOD0 오브젝트가 전부 들어 있다.
- 떠 있는 조각 전수 점검(hq_check, 0.03 m 기준): 떠 있는 조각 없음.
- 생성 스크립트(`source/build_SEA_Wreck_A.py` + `source/jd2_lib.py`)를 재실행하면 동일 결과물이 나온다. 테스트용 오브젝트·라이트·카메라는 .blend에 남기지 않았다 (미리보기는 별도 스크립트로 렌더).

## 파일
- `source/SEA_Wreck_A.blend` — LOD0 원본 씬 (베이크된 PBR 재질 포함)
- `source/build_SEA_Wreck_A.py`, `source/jd2_lib.py` — 생성 스크립트
- `export/SEA_Wreck_A.fbx` — LOD0
- `export/SEA_Wreck_A_LOD1.fbx` — LOD1
- `export/textures/*.png` — 베이크된 PBR 텍스처
- `preview/SEA_Wreck_A.png` — 1200x800 Eevee 미리보기 (정면/측면/뒤 3/4 + 96px 축소)
