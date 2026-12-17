# ARN_Mast_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트, 전면 재설계 HQ v2)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용. v1 납품물은 source/backup_v1/ 에 보존.
- 지정 치수(W x D x H): 1.40 x 1.00 x 5.20 m
- 실측 치수(W x D x H): 1.400 x 1.039 x 5.095 m
- 삼각형 LOD0: 9908 (목표 약 10,000), LOD1: 없음
- 메시 수: 25 (Body, BaseStep, BaseDome, Pole, CollarLow, CollarMid, CollarHigh, HeadBar, Head0, Lens0, HeadRim0, HeadArm0, Head1, Lens1, HeadRim1, HeadArm1, Head2, Lens2, HeadRim2, HeadArm2, Cable, BaseBolt0, BaseBolt1, BaseBolt2, BaseBolt3)
- 재질: PBR 이미지 텍스처 5종 (rubber, metal_corr, shell, signal, gold). 각 재질 base/rough/metal/normal 1024px, textures/ 폴더에 납품, FBX에도 내장. 꼭짓점 색 미사용.
- 소켓 (Unity 기준 위치 x, y, z): 없음
- 가동 각도/간섭 주의: 움직이는 부품 = 램프 헤드 3개 (아래 리깅 절 참조). 실제 라이트 없음. 기둥은 베지어 곡선 튜브(테이퍼 0.15→0.09m)로 앞으로 휘며 상단 크로스바·헤드와 끊기지 않게 연결. 헤드 3개는 lathe 솔리드 하우징+돔 렌즈, 아래쪽으로 12도 기울고 양쪽 헤드는 바깥으로 20도. 칼라 3개·전면 케이블·육각 앵커 볼트 4개. 스무스 셰이딩 + 베벨. FBX 재가져오기 검수 13/13 PASS (비매니폴드 0, 0면적 0, 음수 배율 없음, 중복 이름 없음, UV·텍스처 있음).
- 원점: 접지면 중앙 (지시서 §3 기준)
- 미리보기: Eevee (조명·그림자 있음), preview/ARN_Mast_A.png 1200x800 (정면/측면/뒤 3/4/96px 축소)

## 리깅 정리 패스 (2026-12-17)

- 움직이는 파트 (Unity 로컬 기준, 원점 = 피벗):
  - Head0 (+ 자식 Lens0, HeadRim0, HeadArm0): 피벗 Unity (-0.470, 4.913, 0.305) = 암/크로스바 접합점. 축 = 헤드 로컬 X (좌우 경첩, 상하 틸트).
  - Head1 (+ 자식 Lens1, HeadRim1, HeadArm1): 피벗 Unity (0, 4.933, 0.311). 축 = 헤드 로컬 X.
  - Head2 (+ 자식 Lens2, HeadRim2, HeadArm2): 피벗 Unity (0.470, 4.913, 0.305). 축 = 헤드 로컬 X.
  - FBX에 부모-자식 계층과 피벗이 그대로 보존됨 (재가져오기 확인). 헤드 원점을 하우징 중심에서 암 중심으로 옮김. 양쪽 헤드의 정적 20도 요(yaw)는 유지.
- 이름 정리: 변경 없음 (기존 이름이 이미 부위별 역할명으로 명확하고 중복 없음).
- 겹침·부유물 정리: 전면 케이블이 기둥 표면에서 중간 높이 기준 20~80mm 떠 있었음 → 케이블 제어점을 기둥 중심선 − (기둥 반경 + 0.012m)로 다시 계산해 기둥에 밀착 (재검증: 접촉 삼각형 27→198개). 그 외 부착 상태 정상 (HeadArm–HeadBar, 칼라–기둥 접촉 확인).
- .blend·스크립트 정리: 오브젝트 전부를 `ARN_Mast_A` 컬렉션으로 정리, .blend 안에 `RIG_NOTES` 텍스트 블록 추가. 생성 스크립트 source/build_ARN_Mast_A.py에 rig() 함수(원점·부모 설정)와 케이블 좌표 산출 근거 주석 추가. source/jd_hq.py에 tidy_collection()/rig_notes() 헬퍼와 FBX 계층 보존 주석 추가 (4종 동일본).
- 치수·지면 재확인: FBX를 새 빈 씬에 다시 가져와 실측 1.400 x 1.039 x 5.095 m (지정 대비 W 0%, D +3.9%, H -2.0%, 모두 ±5% 이내), 최하단 z = 0. 삼각형 9908, 비매니폴드 0, 0면적 0. 검증 기록: source/ARN_Mast_A_rig_verify.json.
