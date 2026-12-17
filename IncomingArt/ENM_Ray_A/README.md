# ENM_Ray_A

## 기본 정보
- 도구: Blender 4.2.16 LTS (헤드리스, voice-vm-1), 생성 스크립트: `source/build_ENM_Ray_A.py` (+ 공통 `source/jdlib_hq.py`)
- 소스·이용조건: **전부 신규 제작**. 원작/기존 게임에서 추출한 파일·메시·텍스처를 일절 사용하지 않음. Blender Python(bpy) 프리미티브·래스(lathe)·파라메트릭 그리드 + 프로시저럴 PBR 텍스처로 새로 모델링. HQ 1차 + v2.1 리깅 정리·디테일 보강: 삼각형 상한 폐기, 스무스 셰이딩·서브디비전·베벨 적용, Eevee 미리보기.
- 파일: `source/ENM_Ray_A.blend`, `export/ENM_Ray_A.fbx` (+ 텍스처 PNG, FBX와 동일 폴더)
- 미리보기: `preview/ENM_Ray_A.png` (1200x800, Eevee, 정면·측면·뒤 3/4·최대 자세·96px 축소, 중간 명도 청회색 배경)

## 실측 치수 (Blender 미터, 폭 x 깊이 x 높이)
- 목표: 2.2 x 1.25 x 0.66 m (±5%)
- 실측: 2.253 x 1.253 x 0.686 m (재임포트 FBX 기준)
- 접지: 최소 z = 0 (지면 접촉), 루트 원점 (0,0,0), 회전 0, 스케일 1, 양의 배율

## 삼각형 수 (삼각분할 후 실측)
- LOD0: 30176 tri (HQ 목표 24000~48000) — 메시별: Body 10696, WingL 9740, WingR 9740
- 메시 수: 3개 (Body, WingL, WingR)
- 재질: Shell, Dark, Metal, Signal, Gold, Team — PBR (Principled BSDF, BaseColor/Roughness/Metallic 이미지 텍스처, UV0 1세트)
  - Shell: 조개색 #F4F8E8 계열 프로시저럴 텍스처 / Dark: 고무 #18253B / Metal: 부식 금속 #357784 (Metallic ~0.75) / Signal: 신호 #D1FF48 / Gold: 수집품 금 #FFCE47 (Metallic ~0.85) / Team: 흰색 베이스 — 게임이 팀색(#FF6129/#245AFF)을 곱함
- 텍스처 (export 폴더, FBX와 함께):
  - ENM_Ray_A_Dark_BaseColor.png
  - ENM_Ray_A_Dark_Metallic.png
  - ENM_Ray_A_Dark_Roughness.png
  - ENM_Ray_A_Gold_BaseColor.png
  - ENM_Ray_A_Gold_Metallic.png
  - ENM_Ray_A_Gold_Roughness.png
  - ENM_Ray_A_Metal_BaseColor.png
  - ENM_Ray_A_Metal_Metallic.png
  - ENM_Ray_A_Metal_Roughness.png
  - ENM_Ray_A_Shell_BaseColor.png
  - ENM_Ray_A_Shell_Metallic.png
  - ENM_Ray_A_Shell_Roughness.png
  - ENM_Ray_A_Signal_BaseColor.png
  - ENM_Ray_A_Signal_Metallic.png
  - ENM_Ray_A_Signal_Roughness.png
  - ENM_Ray_A_Team_BaseColor.png
  - ENM_Ray_A_Team_Metallic.png
  - ENM_Ray_A_Team_Roughness.png

## 소켓 (Unity 기준, Empty, 앞방향 +Z)
- Muzzle: Unity (x=0.0, y=0.03, z=0.15) — Empty, 앞방향 +Z

## 가동 부품
- WingL: Unity Z flap, 최대 35° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)
- WingR: Unity Z flap, 최대 -35° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)
- 간섭 주의: 최대 자세에서도 회전부가 본체를 심하게 관통하지 않음을 프리뷰(최대 자세 패널) 육안으로 확인. 팔·날개·종은 중립 자세에서 본체와 겹치지 않게 배치됨.

## 리깅 노트 (v2.1 검수, Blender 미터 기준 — 피벗 = 각 부품 메시의 Blender 원점)
- Body: 정적 메시, 원점 (0, 0, 0) = 루트 (v2.1에서 lathe 중심 (0, 0, 0.341)에서 이동).
- WingL: 피벗 Blender (-0.30, 0, 0.42) — 날개 뿌리 앞전. 회전 Blender Y = Unity Z flap, 가동 +35°.
- WingR: 피벗 Blender (0.30, 0, 0.42) — 날개 뿌리 앞전. 회전 Blender Y = Unity Z flap, 가동 -35°.
- Muzzle: Blender (0, -0.15, 0.011) = Unity (0, 0.011, 0.15), 배 아래 (목표 y 0.03, 허용오차 안).
- 최대 자세에서 날개 끝이 위/아래로 퍼덕이고 뿌리는 본체에 박힌 채로 움직이며 본체를 관통하지 않음.
- 모든 가동 부품은 Body와 분리된 별도 메시이며 루트 Empty의 직속 자식이다. 피벗이 회전축 위에 있고, 중립·최대 자세에서 본체를 심하게 관통하지 않음을 프리뷰로 육안 확인했다.
- 씬 구조: `<ID>` 이름의 전용 컬렉션 안에 루트 Empty·Body·가동 부품·소켓 Empty가 들어 있다. 잡오브젝트·숨은 백업 메시 없음.
- 재질 이름은 전 JellyDrift 에셋 공통 HQ 6종(Shell/Dark/Metal/Signal/Gold/Team) 규격이다. FBX 임포트 시 에셋별 네임스페이스로 분리된다.

## 검수 결과 (내보낸 FBX를 새 빈 씬에 재임포트)
- 59/59 항목 통과. 상세: `source/check.json`
- 실패 항목 없음.

- 확인 항목: 미터 크기·정면·루트·중립 자세·지면 접촉, 뒤집힌 법선/면적 0 삼각형/떠 있는 부품/음수 배율/중복 이름/스무스 셰이딩/UV·텍스처 존재 없음, Team 주황·파랑 번갈아 표시 시 다른 영역 색 불변 및 96px 구분, 필수 부품·소켓 각 1개 및 지정 축 회전.
- 미검증: Unity 실기 이식(인게임 팀색 곱셈·애니메이션 클립 연동)은 Unity 측 확인 필요.
