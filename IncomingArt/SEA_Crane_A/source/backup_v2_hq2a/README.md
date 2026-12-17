# SEA_Crane_A (v2 — PBR 고퀄 리빌드)

## 제작 도구와 버전
- Blender 4.2.16 LTS, headless (`blender -b --factory-startup -noaudio --python`)
- 생성 스크립트: `source/build_SEA_Crane_A.py` (+ 공용 헬퍼 `source/jd2_lib.py`), 전부 Blender Python(bpy)으로 새로 모델링
- 프로시저럴 PBR 재질(노이즈·러스트 패치)을 Cycles로 베이크해 PNG 텍스처로 저장, Eevee로 미리보기 렌더
- 내보내기: FBX, `axis_forward=-Z, axis_up=Y, use_space_transform=True, bake_space_transform=True, use_triangles=True, colors_type=LINEAR, mesh_smooth_type=FACE, path_mode=AUTO`

## 사용한 소스와 이용 조건
- 외부 소스 없음. 기존 게임의 캐릭터/마크/무기/지도 파일을 베끼거나 추출하지 않았고, 모든 지오메트리·재질·텍스처를 위 스크립트로 새로 만들었다.
- 스무스 셰이딩 + 각도 제한 베벨 + 서브디비전으로 형태를 만들었으며, 박스·원통을 그대로 붙인 형태는 쓰지 않았다.
- 고정 문자/숫자/실존 로고/워터마크 없음. 렌즈는 불투명 색면 + 흰 반사점(발광 포함).

## 실제 치수
- 목표: 3.20 x 6.40 x 6.80 m (X x Y x Z)
- LOD0 실측: 3.25 x 6.59 x 6.81 m (X x Y x Z) (z 범위 0.00 .. 6.81 m)
- LOD1 실측: 3.24 x 6.58 x 6.80 m (X x Y x Z)
- 각 축 목표 대비 ±5%% 이내 (검수에서 확인).

## 삼각형 수 / 메시 수 / 재질 / 텍스처
- LOD0: 25080 tris (목표 약 23000, 구 예산의 약 10.9배), 메시 2개
- LOD1: 5516 tris (LOD0 실측의 22.0%, 40% 이하)
- 재질: PBR_SEA_Crane_A_Body, PBR_SEA_Crane_A_Turn, Team
- Team 파트는 흰 베이스 재질(게임이 색을 곱함).
- 텍스처 (`export/textures/`, PNG):
  - `albedo`: SEA_Crane_A_Body_albedo.png
  - `rough`: SEA_Crane_A_Body_rough.png
  - `normal`: SEA_Crane_A_Body_normal.png
  - `metal`: SEA_Crane_A_Body_metal.png
  - `emit`: SEA_Crane_A_Body_emit.png
  - `albedo`: SEA_Crane_A_Turn_albedo.png
  - `rough`: SEA_Crane_A_Turn_rough.png
  - `normal`: SEA_Crane_A_Turn_normal.png
  - `metal`: SEA_Crane_A_Turn_metal.png
  - `emit`: SEA_Crane_A_Turn_emit.png
- UV: Smart UV Project, 유효한 UV0 한 세트. 스무스 셰이딩 적용.

## 소켓 (Unity 기준 위치, m)
Unity 좌표 = Blender (x, y, z) -> (x, z, -y). 앞방향 +Z (Unity).
- Dock (Empty): (0.000, 2.450, 3.200)
- Turn_axis (회전축, Unity): (0.000, 1.100, -0.200)

## 가동 각도와 간섭 주의사항
- Turn: 상부 구조 전체(캡·엔진·마스트·지브·갈고리)를 Unity (0, 1.10, -0.20) 축으로 Unity Y축(수직) 기준 360도 회전. 회전 시 지브 끝(반경 약 3.4m)과 카운터웨이트(반경 약 3.2m)가 주변 구조물과 간섭하지 않는지 확인할 것. 지브는 전방(-Y)으로 뻗어 있다.
- Dock: 갈고리 끝(Unity (0, 2.45, 3.20)) — 인양물 부착 지점. 갈고리는 Turn과 함께 돈다.
- 지브는 고정 각도(약 30도 상승)이며 상하 회전하지 않는다. 짧은 갈고리라 하중물은 Dock 기준으로 작게 잡을 것.

## 검수
- 검수 도구: 내보낸 FBX를 새 빈 씬에 다시 가져와 확인 (`verify2.py`).
- 결과: 67개 항목 통과, 0개 실패.
- 확인 항목: 미터 치수(±5%%), 삼각형 수(LOD1 40%% 이하), 정면(-Y), 루트 위치/회전 0·스케일 1, 접지면/수선 접촉, 면적 0 삼각형·떠 있는 부품·음수 배율·중복 이름 없음, 스무스 셰이딩, UV0, 필수 부품/소켓 각 1개, 텍스처 파일 존재 + FBX 참조, Team 파트 주황/파랑 번갈아 표시 시 다른 영역 색 불변.

## 파일
- `source/SEA_Crane_A.blend` — LOD0 원본 씬 (베이크된 PBR 재질 포함)
- `source/build_SEA_Crane_A.py`, `source/jd2_lib.py` — 생성 스크립트
- `export/SEA_Crane_A.fbx` — LOD0
- `export/SEA_Crane_A_LOD1.fbx` — LOD1
- `export/textures/*.png` — 베이크된 PBR 텍스처
- `preview/SEA_Crane_A.png` — 1200x800 Eevee 미리보기 (정면/측면/뒤 3/4 + 96px 축소)
