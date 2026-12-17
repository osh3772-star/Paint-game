# ARN_Spawn_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트, 전면 재설계 HQ v2)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용. v1 납품물은 source/backup_v1/ 에 보존.
- 지정 치수(W x D x H): 2.00 x 2.00 x 0.16 m
- 실측 치수(W x D x H): 2.018 x 2.018 x 0.162 m
- 삼각형 LOD0: 5940 (목표 약 6,000), LOD1: 없음
- 메시 수: 14 (Body, InnerGroove, OuterTrim, TeamPlate0, TeamPlate1, TeamPlate2, TeamPlate3, DirectionNotch, NotchStud0, NotchStud1, Marker0, Marker1, Marker2, Marker3)
- 재질: PBR 이미지 텍스처 7종 (rubber, metal_corr, shell, signal, gold, team_orange, team_blue). 각 재질 base/rough/metal/normal 1024px, textures/ 폴더에 납품, FBX에도 내장. 꼭짓점 색 미사용.
- 소켓 (Unity 기준 위치 x, y, z): 없음
- 가동 각도/간섭 주의: 움직이는 부품 없음 (지면 고정 링). 링은 둥글게 베벨된 단면의 폐쇄 lathe (안지름 1.6m, 바깥지름 2.0m). Team 삽입판 4개는 대각선 4분할, 오렌지/블루 교대. 안쪽 링 홈(고무), 바깥 트림(부식 금속), 정면(-Y, Unity +Z) 금색 방향 홈 + 스터드 2개, 마커 스터드 4개. 스무스 셰이딩. FBX 재가져오기 검수 13/13 PASS (비매니폴드 0, 0면적 0, 음수 배율 없음, 중복 이름 없음, UV·텍스처 있음).
- 원점: 접지면 중앙 (지시서 §3 기준)
- 미리보기: Eevee (조명·그림자 있음), preview/ARN_Spawn_A.png 1200x800 (정면/측면/뒤 3/4/96px 축소)

## 리깅 정리 패스 (2026-12-17)

- 움직이는 파트: 없음 (정적 지면 링, 부모 설정 없음).
- 이름 정리: 변경 없음 (기존 이름이 이미 부위별 역할명으로 명확하고 중복 없음).
- 겹침·부유물 정리:
  - TeamPlate0-3: 링 상단이 돔형(평탄부 0.140m, 가장자리 0.126m)이라 평판 하단이 가장자리에서 최대 0.021m 떠 있었음 → 판 중심 높이를 z 0.146에서 0.138로 내려 평탄부에 박히고 0.004m만 돌출되게 함 (재검증: 접촉 삼각형 36→84개, 최대 간격 0.014m).
  - InnerGroove: 안쪽 베벨에 접촉 없이 0.004m 떠 있었음 → 중심 높이를 z 0.128에서 0.116으로 내려 베벨 모서리에 박히게 함 (재검증: 접촉 삼각형 0→414개).
  - Marker3이 DirectionNotch 위에 겹쳐 있는 것은 의도된 구조 (4번째 방위 마커를 방향 홈 위에 올린 것, 접촉 확인). NotchStud0/1은 홈 옆 링 상단에 앉아 있음 (본체와 접촉 확인).
- .blend·스크립트 정리: 오브젝트 전부를 `ARN_Spawn_A` 컬렉션으로 정리, .blend 안에 `RIG_NOTES` 텍스트 블록 추가. 생성 스크립트 source/build_ARN_Spawn_A.py에 PLATE_Z/GROOVE_Z 상수와 안착 근거 주석 추가. source/jd_hq.py에 tidy_collection()/rig_notes() 헬퍼와 FBX 계층 보존 주석 추가 (4종 동일본).
- 치수·지면 재확인: FBX를 새 빈 씬에 다시 가져와 실측 2.018 x 2.018 x 0.162 m (지정 대비 W/D +0.9%, H +1.3%, 모두 ±5% 이내), 최하단 z = 0. 삼각형 5940, 비매니폴드 0, 0면적 0. 검증 기록: source/ARN_Spawn_A_rig_verify.json.
