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
- LOD0 실측: 6.79 x 3.88 x 3.25 m (X x Y x Z) (z 범위 -0.70 .. 2.55 m)
- LOD1 실측: 6.79 x 3.86 x 3.23 m (X x Y x Z)
- 각 축 목표 대비 ±5%% 이내 (검수에서 확인).

## 삼각형 수 / 메시 수 / 재질 / 텍스처
- LOD0: 17176 tris (목표 약 21000, 구 예산의 약 8.2배), 메시 1개
- LOD1: 6010 tris (LOD0 실측의 35.0%, 40% 이하)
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

## 파일
- `source/SEA_Wreck_A.blend` — LOD0 원본 씬 (베이크된 PBR 재질 포함)
- `source/build_SEA_Wreck_A.py`, `source/jd2_lib.py` — 생성 스크립트
- `export/SEA_Wreck_A.fbx` — LOD0
- `export/SEA_Wreck_A_LOD1.fbx` — LOD1
- `export/textures/*.png` — 베이크된 PBR 텍스처
- `preview/SEA_Wreck_A.png` — 1200x800 Eevee 미리보기 (정면/측면/뒤 3/4 + 96px 축소)
