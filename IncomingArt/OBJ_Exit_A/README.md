# OBJ_Exit_A — HQ v2

탈출 선착장 발판 장식. 가운데가 빈 말굽 3개 링 + Team 테두리 + 중앙 회전 Rotor.

## 기본 정보

- **ID:** OBJ_Exit_A
- **도구:** Blender 4.2.16 LTS (헤드리스), Eevee 미리보기, Cycles EMIT 베이크
- **생성 스크립트:** `source/make_OBJ_Exit_A_v2.py` (공유 모듈 `source/jd_hq.py`)
- **실측 치수:** 2.857 × 2.857 × 0.493 m (목표 2.80 × 2.80 × 0.48 m, +2.0% / +2.0% / +2.7% — ±5% 이내)
- **삼각형 수:** 12,634 (목표 10,000~20,000)
  - Body 11,120 / Rotor 1,514
- **메시 수:** 2개 (Body, Rotor — 분리 유지) + Empty 1개 (Signal)
- **오브젝트/컬렉션:** `OBJ_Exit_A` 컬렉션, 오브젝트 Body / Rotor / Signal

## 설계

- **베이스 슬래브** 2.80×2.80×0.12 m, 베벨 0.04 + 서브디비전 1. 코너 볼트 4개(6각, ±1.25) + 와셔 4개.
- **말굽 링 3개** (전부 300° 호 + 60° 갭, 갭 중심각 ring1 150° / ring2 30° / ring3 270°, 정면=-Y 기준)
  - ring1: r 0.96–1.11, z 0.115–0.30 (Shell 상단 / Metal 벽 / Rubber 바닥)
  - ring2: r 1.15–1.27, z 0.115–0.40 (Shell 상단 / Metal 벽 / Rubber 바닥)
  - ring3 (Team): r 1.31–1.40, z 0.115–0.48 (상단·벽·크라운 Team — 거의 흰색, Unity가 팀색 곱함)
  - 안쪽 빈 지름 1.92 m (검수 기준 1.90 m 이상 통과)
  - 링 상단 **크라운 튜브** (토러스 호, minor r 0.016), 방사 이음매 스트립 6개, ring1 외벽 거싯 6개, 스커트 리브 8개(측면 4 + 코너 대각 4)
- **Rotor** (중앙, 분리 메시)
  - 디스크 r 0.88 (64세그, 베벨 0.012), 테이퍼 블레이드 3개(120° 간격, 신호색), 허브 r 0.12, 돔 콘 r 0.08
  - **베이스 상단(0.12) 위 3 mm 베어링 갭** (z 0.123~0.203) — 360° 스핀 시 본체와 겹침 0 (월드 공간 BVH 검수 통과)
  - 원점 Blender (0, 0, 0.155), Z축 회전 = Unity Y축 회전

## 재질·텍스처

재질 5개 (Shell / Metal / Rubber / Signal / Team). 재질당 텍스처 4장
(BaseColor + Roughness + Metallic + Normal, 프로시저럴 → Cycles EMIT 베이크),
총 **20장** — 전부 `export/` 폴더에 FBX와 함께 있으며 FBX가 참조함.

- Shell #F4F8E8 (조개색, metal 0.05, rough 0.50, 1024)
- Metal #357784 (부식 금속, metal 0.75, rough 0.42±0.18, 1024)
- Rubber #18253B (고무, metal 0, rough 0.85, 512)
- Signal #D1FF48 (신호, metal 0.10, rough 0.35, 발광 0.18, 512)
- Team (거의 흰색 base, rough 0.45, metal 0.10, 1024 — Unity 팀색 틴트용)

## 소켓 (Unity 기준)

- **Signal** (Empty): Unity (0, 0.48, 0) = Blender (0, 0, 0.48). 정면 Blender -Y = Unity +Z.

## 가동부

- **Rotor — Z축(Unity Y축) 360° 스핀.** 중립·0/90/180/270/360° 전 구간에서 본체와 BVH 겹침 0쌍.
- 간섭 주의: Rotor 디스크는 베이스 상단 위 3 mm 갭으로 떠 있음(베어링 간격). 스핀 시 블레이드·허브·돔이 링에 닿지 않음. Rotor를 낮추거나 베이스를 높이면 간섭이 생기므로 갭을 유지할 것.

## Team 틴트 확인

- Team 재질 BaseColor 이미지를 주황 #FF6129 / 파랑 #245AFF 단색으로 바꿔 정면 렌더 비교: **6.7% 픽셀 차이** — 외곽 링이 팀색으로 전환됨을 확인.

## 검수 (FBX 재임포트, 수정된 월드 공간 BVH 검수기)

- 전 항목 통과 (치수 ±5%, tri 범위, 지면 접촉, 중복 이름 없음, 중립 자세, 스케일 1, Rotor 피벗 (0,0,0.155), 면적 0/떠 있는 정점/변질 법선 0, 부호 부피 > 0, UV0, 텍스처 20장 전수 FBX 참조, 소켓 위치·정면, 안쪽 빈 지름 1.90 m 이상, Rotor 스핀 겹침 0, 분리 파트 접촉 Body 35파트 / Rotor 6파트, Team 틴트, 미리보기 1200×800).
- 검수기 수정 사항: `BVHTree.FromObject`는 오브젝트 로컬 공간 BVH라 재임포트 물체(회전 +90°X)에 맞지 않아 거짓 FAIL/거짓 PASS를 냄. 월드 공간 BVH(`FromPolygons` + `matrix_world` 변환 정점)로 교체하고, Team BaseColor 노드는 이름이 아니라 Principled 'Base Color' 링크로 찾도록 수정. 이 검수로 Coffer Lid 스윙의 실제 간섭(닫힌 상태 실링·가스킷 관통)도 잡아 수정했음.
- 미검증 항목: 없음.
