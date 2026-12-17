# ARN_Speaker_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트, 전면 재설계 HQ v2)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용. v1 납품물은 source/backup_v1/ 에 보존.
- 지정 치수(W x D x H): 1.40 x 0.80 x 1.80 m
- 실측 치수(W x D x H): 1.340 x 0.833 x 1.764 m
- 삼각형 LOD0: 8044 (목표 약 8,000), LOD1: 없음
- 메시 수: 26 (Body, BasePlinth, Baffle, RearPanel, Cone0, DustCap0, Surround0, BaffleRing0, GrillRing0, Cone1, DustCap1, Surround1, BaffleRing1, GrillRing1, Badge, Bracket, Arm0, Arm1, Bolt0, Bolt1, Bolt2, Bolt3, Vent0, Vent1, Vent2, Cable)
- 재질: PBR 이미지 텍스처 4종 사용 (rubber, metal_corr, shell, gold). 각 재질 base/rough/metal/normal 1024px, textures/ 폴더에 납품, FBX에도 내장. 꼭짓점 색 미사용.
- 소켓 (Unity 기준 위치 x, y, z): 없음
- 가동 각도/간섭 주의: 움직이는 부품 = 콘 2개 (아래 리깅 절 참조). 실제 사운드 없음. 원추 2개는 고정, 가운데로 기울어짐(하단 위로 10도, 상단 아래로 10도). 콘은 동심원 립 3개가 있는 lathe 곡면 + 돔 더스트캡 + 고무 서라운드 + 배플 링 + 그릴 링. 둥근 모서리 캐비닛(베벨 0.07), 전면 배플, 금색 배지, U자 상단 브래킷 + 측면 암, 후면 벤트 3개·케이블, 배플 볼트 4개. 스무스 셰이딩 + 베벨. FBX 재가져오기 검수 13/13 PASS (비매니폴드 0, 0면적 0, 음수 배율 없음, 중복 이름 없음, UV·텍스처 있음).
- 원점: 접지면 중앙 (지시서 §3 기준)
- 미리보기: Eevee (조명·그림자 있음), preview/ARN_Speaker_A.png 1200x800 (정면/측면/뒤 3/4/96px 축소)

## 리깅 정리 패스 (2026-12-17)

- 움직이는 파트 (Unity 로컬 기준, 원점 = 피벗):
  - Cone0 (+ 자식 DustCap0, Surround0): 피벗 Unity (0, 0.60, 0.345) = 콘 중심 (원래 원점 그대로, 진동축 위). 축 = 콘 로컬 Z (정면 축, 펌프 방향).
  - Cone1 (+ 자식 DustCap1, Surround1): 피벗 Unity (0, 1.14, 0.345). 축 = 콘 로컬 Z.
  - BaffleRing/GrillRing은 배플에 고정된 정적 파트로 남김 (콘 자식 아님).
- 이름 정리: 변경 없음 (기존 이름이 이미 부위별 역할명으로 명확하고 중복 없음).
- 겹침·부유물 정리:
  - Bracket: U자 손잡이 다리 끝이 캐비닛 상단(1.46m)에서 0.04m 떠 있었음 → 다리 끝을 z 1.50에서 1.44로 내려 상단에 0.02m 박히게 함 (재검증: 접촉 삼각형 0→16개, 미리보기에서 틈 사라짐 확인).
  - Cable: 후면 케이블 중간점이 캐비닛 뒷면(0.31m)에서 0.005m 떠 있었음 → 중간점을 y 0.33에서 0.318로 옮겨 뒷면에 박히게 함 (재검증: 접촉 삼각형 13→19개).
  - 그 외 부착 상태 정상 (콘–서라운드 118개, 배지–배플, 벤트–후면판, 볼트–배플, 측면 암–본체 접촉 확인).
- .blend·스크립트 정리: 오브젝트 전부를 `ARN_Speaker_A` 컬렉션으로 정리, .blend 안에 `RIG_NOTES` 텍스트 블록 추가. 사용하지 않던 `signal` 재질 로드를 제거해 .blend에 남아 있던 고아 텍스처 이미지 4장 정리. 생성 스크립트 source/build_ARN_Speaker_A.py에 rig() 함수와 BRACKET_POINTS/CABLE_POINTS 좌표 근거 주석 추가. source/jd_hq.py에 tidy_collection()/rig_notes() 헬퍼와 FBX 계층 보존 주석 추가 (4종 동일본).
- 치수·지면 재확인: FBX를 새 빈 씬에 다시 가져와 실측 1.340 x 0.833 x 1.764 m (지정 대비 W -4.3%, D +4.2%, H -2.0%, 모두 ±5% 이내), 최하단 z = 0. 삼각형 8044, 비매니폴드 0, 0면적 0. 검증 기록: source/ARN_Speaker_A_rig_verify.json.
