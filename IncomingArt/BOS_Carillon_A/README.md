# BOS_Carillon_A

## 기본 정보
- 도구: Blender 4.2.16 LTS (헤드리스, voice-vm-1), 생성 스크립트: `source/build_BOS_Carillon_A.py` (+ 공통 `source/jdlib_hq.py`)
- 소스·이용조건: **전부 신규 제작**. 원작/기존 게임에서 추출한 파일·메시·텍스처를 일절 사용하지 않음. Blender Python(bpy) 프리미티브·래스(lathe)·파라메트릭 그리드 + 프로시저럴 PBR 텍스처로 새로 모델링. HQ 1차 + v2.1 리깅 정리·디테일 보강: 삼각형 상한 폐기, 스무스 셰이딩·서브디비전·베벨 적용, Eevee 미리보기.
- 파일: `source/BOS_Carillon_A.blend`, `export/BOS_Carillon_A.fbx` (+ 텍스처 PNG, FBX와 동일 폴더)
- 미리보기: `preview/BOS_Carillon_A.png` (1200x800, Eevee, 정면·측면·뒤 3/4·최대 자세·96px 축소, 중간 명도 청회색 배경)

## 실측 치수 (Blender 미터, 폭 x 깊이 x 높이)
- 목표: 4.6 x 3.8 x 4.0 m (±5%)
- 실측: 4.591 x 3.745 x 3.802 m (재임포트 FBX 기준)
- 접지: 최소 z = 0 (지면 접촉), 루트 원점 (0,0,0), 회전 0, 스케일 1, 양의 배율

## 삼각형 수 (삼각분할 후 실측)
- LOD0: 95810 tri (HQ 목표 88000~176000) — 메시별: Body 71754, ArmL 3924, ArmR 3924, Bell 16208
- 메시 수: 4개 (Body, ArmL, ArmR, Bell)
- 재질: Shell, Dark, Metal, Signal, Gold, Team — PBR (Principled BSDF, BaseColor/Roughness/Metallic 이미지 텍스처, UV0 1세트)
  - Shell: 조개색 #F4F8E8 계열 프로시저럴 텍스처 / Dark: 고무 #18253B / Metal: 부식 금속 #357784 (Metallic ~0.75) / Signal: 신호 #D1FF48 / Gold: 수집품 금 #FFCE47 (Metallic ~0.85) / Team: 흰색 베이스 — 게임이 팀색(#FF6129/#245AFF)을 곱함
- 텍스처 (export 폴더, FBX와 함께):
  - BOS_Carillon_A_Dark_BaseColor.png
  - BOS_Carillon_A_Dark_Metallic.png
  - BOS_Carillon_A_Dark_Roughness.png
  - BOS_Carillon_A_Gold_BaseColor.png
  - BOS_Carillon_A_Gold_Metallic.png
  - BOS_Carillon_A_Gold_Roughness.png
  - BOS_Carillon_A_Metal_BaseColor.png
  - BOS_Carillon_A_Metal_Metallic.png
  - BOS_Carillon_A_Metal_Roughness.png
  - BOS_Carillon_A_Shell_BaseColor.png
  - BOS_Carillon_A_Shell_Metallic.png
  - BOS_Carillon_A_Shell_Roughness.png
  - BOS_Carillon_A_Signal_BaseColor.png
  - BOS_Carillon_A_Signal_Metallic.png
  - BOS_Carillon_A_Signal_Roughness.png
  - BOS_Carillon_A_Team_BaseColor.png
  - BOS_Carillon_A_Team_Metallic.png
  - BOS_Carillon_A_Team_Roughness.png

## 소켓 (Unity 기준, Empty, 앞방향 +Z)
- Core: Unity (x=0.0, y=2.3, z=0.68) — Empty, 앞방향 +Z
- Muzzle: Unity (x=0.0, y=2.52, z=1.2) — Empty, 앞방향 +Z

## 가동 부품
- Bell: Unity X swing, 최대 25° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)
- ArmL: Unity X swing, 최대 -60° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)
- ArmR: Unity X swing, 최대 -60° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)
- 간섭 주의: 최대 자세에서도 회전부가 본체를 심하게 관통하지 않음을 프리뷰(최대 자세 패널) 육안으로 확인. 팔·날개·종은 중립 자세에서 본체와 겹치지 않게 배치됨.

## 리깅 노트 (v2.1 검수, Blender 미터 기준 — 피벗 = 각 부품 메시의 Blender 원점)
- Body: 정적 메시, 원점 (0, 0, 0) = 루트 (v2.1에서 (-0.75, -0.05, 0.14)에서 이동).
- Bell: 피벗 Blender (0, -1.55, 3.35) — 종 상단 요크 중심. 회전 Blender X = Unity X swing, 가동 +25°. 종 몸통·클래퍼가 피벗 아래에 매달려 진자처럼 흔들림.
- ArmL: 피벗 Blender (-1.55, 0, 2.95) — 어깨 관절 중심. 회전 Blender X = Unity X swing, 가동 -60°.
- ArmR: 피벗 Blender (1.55, 0, 2.95) — 어깨 관절 중심. 회전 Blender X = Unity X swing, 가동 -60°.
- Core: Blender (0, -0.68, 2.30) = Unity (0, 2.3, 0.68), 가슴 중앙.
- Muzzle: Blender (0, -1.20, 2.52) = Unity (0, 2.52, 1.2), 종 입구.
- 최대 자세에서 팔 클로가 종 앞쪽까지 오지만 종 몸통을 심하게 관통하지 않음.
- 모든 가동 부품은 Body와 분리된 별도 메시이며 루트 Empty의 직속 자식이다. 피벗이 회전축 위에 있고, 중립·최대 자세에서 본체를 심하게 관통하지 않음을 프리뷰로 육안 확인했다.
- 씬 구조: `<ID>` 이름의 전용 컬렉션 안에 루트 Empty·Body·가동 부품·소켓 Empty가 들어 있다. 잡오브젝트·숨은 백업 메시 없음.
- 재질 이름은 전 JellyDrift 에셋 공통 HQ 6종(Shell/Dark/Metal/Signal/Gold/Team) 규격이다. FBX 임포트 시 에셋별 네임스페이스로 분리된다.

## 검수 결과 (내보낸 FBX를 새 빈 씬에 재임포트)
- 73/73 항목 통과. 상세: `source/check.json`
- 실패 항목 없음.

- 확인 항목: 미터 크기·정면·루트·중립 자세·지면 접촉, 뒤집힌 법선/면적 0 삼각형/떠 있는 부품/음수 배율/중복 이름/스무스 셰이딩/UV·텍스처 존재 없음, Team 주황·파랑 번갈아 표시 시 다른 영역 색 불변 및 96px 구분, 필수 부품·소켓 각 1개 및 지정 축 회전.
- 미검증: Unity 실기 이식(인게임 팀색 곱셈·애니메이션 클립 연동)은 Unity 측 확인 필요.
