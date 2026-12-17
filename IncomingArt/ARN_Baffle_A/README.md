# ARN_Baffle_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트) — 전면 재설계 v2 (2026-12-17)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.
- 지정 치수(W x D x H): 4.00 x 0.35 x 2.00 m
- 실측 치수(W x D x H): 4.020 x 0.350 x 2.030 m
- 삼각형 LOD0: 5580 (목표 약 6000), LOD1: 없음
- 삼각형 v1: LOD0 388, LOD1 없음 (박스·원통 위주 — 전면 재설계로 교체, 원본은 source/backup_v1/ 보존)
- 메시 수: 86
- 움직이는 부품: 없음 (전부 COL_Geo)
- 컬렉션: COL_Geo(고정). 리깅 노트는 .blend 내 RIG_NOTES 텍스트 참조.
- 재질(PBR, Principled BSDF + 이미지 텍스처): BaffleFace, RubberDark, SignalLime, SteelDark, TeamOrange
- 텍스처(textures/): baffle_base.png, rubber_base.png, signal_base.png, steel_base.png, teal_base.png, team_orange_base.png
- 소켓 (Unity 기준 위치 x, y, z): 없음
- 가동 각도/간섭 주의: X 4m 반복 모듈. 양 끝 x=±2.0면이 평평해 3개 연속 배치 시 틈 없음. 원점 하단 중앙. 움직이는 부품 없음.
- 고퀄 재설계(v2): 쐐기형 흡음 슬랫 20개(전후 10개씩, 2단 지그재그)+돔 스터드, 행간 섀도우 갭 스트립, 상단 홈(리세스 채널+트윈 레일), 베이스 트림+레일, 전후 신호 띠+팀색 언더라인, 끝 프레임 포스트(틈 없음)+발 3개, 천공 텍스처.
- 미리보기: Eevee(EEVEE) 조명·그림자, 1200x800 정면/측면/뒤 3/4 + 96px 축소
- 원점: 접지면 중앙 (지시서 §3 기준)
