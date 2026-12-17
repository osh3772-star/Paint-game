# SEA_Beacon_A (v2 — PBR 고퀄 리빌드)

## 제작 도구와 버전
- Blender 4.2.16 LTS, headless (`blender -b --factory-startup -noaudio --python`)
- 생성 스크립트: `source/build_SEA_Beacon_A.py` (+ 공용 헬퍼 `source/jd2_lib.py`), 전부 Blender Python(bpy)으로 새로 모델링
- 프로시저럴 PBR 재질(노이즈·러스트 패치)을 Cycles로 베이크해 PNG 텍스처로 저장, Eevee로 미리보기 렌더
- 내보내기: FBX, `axis_forward=-Z, axis_up=Y, use_space_transform=True, bake_space_transform=True, use_triangles=True, colors_type=LINEAR, mesh_smooth_type=FACE, path_mode=AUTO`

## 사용한 소스와 이용 조건
- 외부 소스 없음. 기존 게임의 캐릭터/마크/무기/지도 파일을 베끼거나 추출하지 않았고, 모든 지오메트리·재질·텍스처를 위 스크립트로 새로 만들었다.
- 스무스 셰이딩 + 각도 제한 베벨 + 서브디비전으로 형태를 만들었으며, 박스·원통을 그대로 붙인 형태는 쓰지 않았다.
- 고정 문자/숫자/실존 로고/워터마크 없음. 렌즈는 불투명 색면 + 흰 반사점(발광 포함).

## 실제 치수
- 목표: 5.00 x 5.00 x 12.00 m (X x Y x Z)
- LOD0 실측: 4.81 x 5.07 x 11.93 m (X x Y x Z) (z 범위 0.00 .. 11.93 m)
- LOD1 실측: 4.81 x 5.07 x 11.93 m (X x Y x Z)
- 각 축 목표 대비 ±5%% 이내 (검수에서 확인).

## 삼각형 수 / 메시 수 / 재질 / 텍스처
- LOD0: 47096 tris (v2 43920 → HQ2A 47096), 메시 2개
- LOD1: 16483 tris (LOD0 실측의 35.0%, 40% 이하)
- 재질: PBR_SEA_Beacon_A_Body, PBR_SEA_Beacon_A_Rotor, Team
- Team 파트는 흰 베이스 재질(게임이 색을 곱함).
- 텍스처 (`export/textures/`, PNG):
  - `albedo`: SEA_Beacon_A_Body_albedo.png
  - `rough`: SEA_Beacon_A_Body_rough.png
  - `normal`: SEA_Beacon_A_Body_normal.png
  - `metal`: SEA_Beacon_A_Body_metal.png
  - `emit`: SEA_Beacon_A_Body_emit.png
  - `albedo`: SEA_Beacon_A_Rotor_albedo.png
  - `rough`: SEA_Beacon_A_Rotor_rough.png
  - `normal`: SEA_Beacon_A_Rotor_normal.png
  - `metal`: SEA_Beacon_A_Rotor_metal.png
  - `emit`: SEA_Beacon_A_Rotor_emit.png
- UV: Smart UV Project, 유효한 UV0 한 세트. 스무스 셰이딩 적용.

## 소켓 (Unity 기준 위치, m)
Unity 좌표 = Blender (x, y, z) -> (x, z, -y). 앞방향 +Z (Unity).
- Signal (Empty): (0.000, 10.650, -0.000)
- Rotor_axis (회전축, Unity): (0.000, 10.650, -0.000)

## 가동 각도와 간섭 주의사항
- Rotor: 렌즈실 전체(Unity (0, 10.65, 0))를 축으로 Unity Y축(수직) 기준 360도 회전. 렌즈 패널·지붕이 함께 돈다. 회전 반경 1.12m 안에 장애물이 없어야 하며, 갤러리 난간(반경 1.45m, 높이 10.12m)과 간섭하지 않는다(렌즈실 하단 링 9.85m가 난간 위를 돈다).
- Signal: 렌즈 중앙(Unity (0, 10.65, 0)) — 등대 불빛 지점.
- 뒤틀린 층: 각 층이 7도씩 회전해 쌓여 있으며, 상부 링은 300도 아치(60도 끊김)가 특징이다.

## 검수
- 검수 도구: 내보낸 FBX를 새 빈 씬에 다시 가져와 확인 (`verify2.py`).
- 결과: 67개 항목 통과, 0개 실패.
- 확인 항목: 미터 치수(±5%%), 삼각형 수(LOD1 40%% 이하), 정면(-Y), 루트 위치/회전 0·스케일 1, 접지면/수선 접촉, 면적 0 삼각형·떠 있는 부품·음수 배율·중복 이름 없음, 스무스 셰이딩, UV0, 필수 부품/소켓 각 1개, 텍스처 파일 존재 + FBX 참조, Team 파트 주황/파랑 번갈아 표시 시 다른 영역 색 불변.

## HQ 패스 2A (2026-12-17, 퀄리티 100배 + 리깅 친화)

v2 결과물에 적용한 패스. ID·치수(±5%)·소켓 위치/축·FBX 파일명은 유지했다.

### 추가한 디테일

- 뒤틀림 7°→11°/층 (총 42°→66°)으로 가독성 확보; 창·심 스트립도 같은 각도를 따름
- 문: 프레임·패널·손잡이·포트홀·벽등 추가로 평평한 문 해소
- 타워 베이스 스커트(바위/플린스 접합부 은폐), Rotor 미드밴드·지붕 리브·signal 바닥 링 추가
- 지면 접촉 교정: 계단 2개 + 착지판이 베벨로 z=-0.035까지 가라앉아 있었음 — +0.03/+0.035 m 올려 Body 최저 z=0.00으로 교정 (바위 자체는 문제없었음)
- PBR variation 강화: shell/shell_dark 얼룩 대비·녹 면적 확대 (jd2_lib)

### 부품 목록 (리깅)

| 부품 | 종류 | 피벗 (Blender / Unity, m) | 회전축·가동 범위 | 비고 |
|---|---|---|---|---|
| Body | 정적 | — | — | 바위·뒤틀린 타워·갤러리·문·계단 |
| Rotor | 회전 | Blender (0, 0, 10.65) / Unity (0, 10.65, 0) | Unity +Y, 360° 연속 | 렌즈실+지붕이 함께 돈다, 회전 반경 1.12 m, 갤러리 난간(반경 1.45 m)과 간섭 없음 |

소켓: Signal — 렌즈 중앙 Unity (0, 10.65, 0), Rotor_axis와 동일점. Rotor 원점이 곧 피벗이며, Rotor 메시는 Body와 분리돼 있다 (LOD1 동일).

### 리깅 노트

- 움직이는 부품(Radar·Rotor·Turn)은 본체와 분리된 별도 메시이며, 오브젝트 원점이 피벗을 정확히 지난다. 중립 자세(회전 0)에서 FBX로 내보냈다.
- 부품명은 전부 기능명(Body/Radar/Rotor/Turn/Dock/Signal)이며 Cube.001 같은 임시 이름은 없다.
- 소켓은 Empty 오브젝트로 저장돼 있다. 가동 부품에 딸린 소켓(Crane Dock)은 중립 자세 위치이며, 회전 시 위치는 위 표의 식으로 계산한다.
- LOD1도 같은 부품·소켓 구조이며 소켓 위치는 LOD0과 동일하다 (검수에서 확인).

### 모디파이어·컬렉션

- 모디파이어는 전부 적용된 상태다 (라이브 모디파이어 0개 — hq_check 9개 항목 통과, 0개 실패).
- .blend에는 `SEA_Beacon_A` 컬렉션이 있으며 LOD0 오브젝트가 전부 들어 있다.
- 떠 있는 조각 전수 점검(hq_check, 0.03 m 기준): 떠 있는 조각 없음.
- 생성 스크립트(`source/build_SEA_Beacon_A.py` + `source/jd2_lib.py`)를 재실행하면 동일 결과물이 나온다. 테스트용 오브젝트·라이트·카메라는 .blend에 남기지 않았다 (미리보기는 별도 스크립트로 렌더).

## 파일
- `source/SEA_Beacon_A.blend` — LOD0 원본 씬 (베이크된 PBR 재질 포함)
- `source/build_SEA_Beacon_A.py`, `source/jd2_lib.py` — 생성 스크립트
- `export/SEA_Beacon_A.fbx` — LOD0
- `export/SEA_Beacon_A_LOD1.fbx` — LOD1
- `export/textures/*.png` — 베이크된 PBR 텍스처
- `preview/SEA_Beacon_A.png` — 1200x800 Eevee 미리보기 (정면/측면/뒤 3/4 + 96px 축소)
