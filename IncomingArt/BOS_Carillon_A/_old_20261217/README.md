# BOS_Carillon_A

## 기본 정보
- 도구: Blender 4.2.16 LTS (헤드리스, voice-vm-1), 생성 스크립트: `source/build_BOS_Carillon_A.py` (+ 공통 `source/jdlib.py`)
- 소스·이용조건: **전부 신규 제작**. 원작/기존 게임에서 추출한 파일·메시·텍스처를 일절 사용하지 않음. Blender Python(bpy) 프리미티브·래스(lathe)·직접 정점 구성으로 새로 모델링.
- 파일: `source/BOS_Carillon_A.blend`, `export/BOS_Carillon_A.fbx`, `export/BOS_Carillon_A_LOD1.fbx`
- 미리보기: `preview/BOS_Carillon_A.png` (1200x800, 정면·측면·뒤 3/4·최대 자세·96px 축소, 중간 명도 청회색 배경)

## 실측 치수 (Blender 미터, 폭 x 깊이 x 높이)
- 목표: 4.6 x 3.8 x 4.0 m (±5%)
- 실측: 4.640 x 3.900 x 4.035 m (재임포트 FBX 기준)
- 접지: 최소 z = 0 (지면 접촉), 루트 원점 (0,0,0), 회전 0, 스케일 1, 양의 배율

## 삼각형 수 (삼각분할 후 실측)
- LOD0: 5594 tri (상한 8800) — 메시별: Body 2446, Bell 1172, ArmL 988, ArmR 988
- LOD1: 1658 tri (LOD0의 29.6%, 40% 이하, 실루엣·바닥·부품·소켓 동일 유지, 별도 파일로 내보냄)
- 메시 수: 4개 (Body, Bell, ArmL, ArmR)
- 재질: Enamel, Team (최대 2개). 색은 꼭짓점 색(Paint, BYTE_COLOR, POINT, 알파 1)으로만 표현, UV0 1세트, 텍스처·셰이더 노드 의존 없음.
  - Enamel: 고정 꼭짓점 색 (조개색 #F4F8E8 65% / 어두운 재료 #18253B·#357784 25% / 기능 강조 #D1FF48·#FFCE47 10%)
  - Team: 흰 꼭짓점 색 — 게임이 팀색(#FF6129/#245AFF)을 곱함

## 소켓 (Unity 기준, Empty, 앞방향 +Z)
- Core: Unity (x=0.0, y=2.3, z=0.68) — Empty, 앞방향 +Z
- Muzzle: Unity (x=0.0, y=2.52, z=1.2) — Empty, 앞방향 +Z

## 가동 부품
- Bell: Unity X swing, 최대 25° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)
- ArmL: Unity X swing, 최대 -60° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)
- ArmR: Unity X swing, 최대 -60° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)
- 간섭 주의: 최대 자세에서도 회전부가 본체를 심하게 관통하지 않음을 프리뷰(최대 자세 패널) 육안으로 확인. 팔·날개·종은 중립 자세에서 본체와 겹치지 않게 배치됨.

## 검수 결과 (내보낸 FBX를 새 빈 씬에 재임포트)
- 142/143 항목 통과. 상세: `source/check.json`
- 실패 항목:
  - TeamTint: orange/blue renders differ only on Team area: team frac=0.014 bg_changed_px=0

- 확인 항목: 미터 크기·정면·루트·중립 자세·지면 접촉, 뒤집힌 법선/겹친 면/면적 0 삼각형/떠 있는 부품/음수 배율/중복 이름/누락 꼭짓점 색 없음, Team 주황·파랑 번갈아 표시 시 다른 영역 색 불변 및 96px 구분, 필수 부품·소켓 각 1개 및 지정 축 회전.
- 미검증: 없음. Unity 실기 이식(인게임 팀색 곱셈·애니메이션 클립 연동)은 Unity 측 확인 필요.
