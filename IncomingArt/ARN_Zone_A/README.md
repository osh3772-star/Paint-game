# ARN_Zone_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트, 전면 재설계 HQ v2)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용. v1 납품물은 source/backup_v1/ 에 보존.
- 지정 치수(W x D x H): 0.46 x 0.46 x 0.90 m
- 실측 치수(W x D x H): 0.460 x 0.460 x 0.925 m
- 삼각형 LOD0: 4538 (목표 약 4,500), LOD1: 없음
- 메시 수: 13 + 엠티 1 (Body, BaseStep, BaseCollar, Pole, PoleCollarLow, PoleCollarMid, Flag, FlagBorderTop, FlagBorderBot, FlagRib0, FlagRib1, Finial, FinialTip, Signal)
- 재질: PBR 이미지 텍스처 7종 (rubber, metal_corr, shell, signal, gold, team_orange, team_blue). 각 재질 base/rough/metal/normal 1024px, textures/ 폴더에 납품, FBX에도 내장. 꼭짓점 색 미사용.
- 소켓 (Unity 기준 위치 x, y, z): {"Signal": [0.0, 0.9, -0.0]} (FBX 재가져오기에서 Blender (0, 0, 0.9)로 확인)
- 가동 각도/간섭 주의: 움직이는 부품 = 깃발 1개 (아래 리깅 절 참조). 삼각 깃판은 천처럼 살짝 휘게 만든 곡면 그리드(Solidify 0.004) + 팀 블루 테두리 파이프 + 리브 2개. 얇은 테이퍼 기둥, 칼라 2개(금/신호), 2단 베이스 플린스, 신호 피니얼. 스무스 셰이딩 + 베벨. FBX 재가져오기 검수 13/13 PASS (비매니폴드 0, 0면적 0, 음수 배율 없음, 중복 이름 없음, UV·텍스처 있음).
- 원점: 접지면 중앙 (지시서 §3 기준)
- 미리보기: Eevee (조명·그림자 있음), preview/ARN_Zone_A.png 1200x800 (정면/측면/뒤 3/4/96px 축소)

## 리깅 정리 패스 (2026-12-17)

- 움직이는 파트 (Unity 로컬 기준, 원점 = 피벗):
  - Flag (+ 자식 FlagBorderTop, FlagBorderBot, FlagRib0, FlagRib1): 피벗 Unity (0, 0.73, 0) = 기둥 축 위 깃발 중간 높이. 축 = Unity 로컬 Y (수직 회전축). 기존에는 Flag 원점이 지면(0, 0, 0)에 있어 회전축은 맞았지만 피벗 위치가 어색했음 → 기둥 축 위 깃발 중간 높이로 이동. 테두리·리브를 Flag 자식으로 묶어 깃발 전체가 한 덩어리로 회전.
- 이름 정리: 변경 없음 (기존 이름이 이미 부위별 역할명으로 명확하고 중복 없음).
- 겹침·부유물 정리: 수정 없음. 깃발 안쪽 가장자리가 기둥 표면에 0.0002m 간격으로 닿아 있음, 테두리·리브는 깃발과 삼각형 접촉(각 136~197개), 피니얼·칼라·베이스칼라는 기둥과 접촉 확인.
- 소켓 유지: Signal 엠티 Unity (0, 0.9, 0) 그대로 유지 (부모 설정 없음, FBX 재가져오기에서 Blender (0, 0, 0.9) 확인).
- .blend·스크립트 정리: 오브젝트 전부를 `ARN_Zone_A` 컬렉션으로 정리, .blend 안에 `RIG_NOTES` 텍스트 블록 추가. 생성 스크립트 source/build_ARN_Zone_A.py에 rig() 함수(원점·부모 설정) 주석 추가. source/jd_hq.py에 tidy_collection()/rig_notes() 헬퍼와 FBX 계층 보존 주석 추가 (4종 동일본).
- 치수·지면 재확인: FBX를 새 빈 씬에 다시 가져와 실측 0.460 x 0.460 x 0.925 m (지정 대비 W/D 0%, H +2.8%, 모두 ±5% 이내), 최하단 z = 0. 삼각형 4538, 비매니폴드 0, 0면적 0. 검증 기록: source/ARN_Zone_A_rig_verify.json.
