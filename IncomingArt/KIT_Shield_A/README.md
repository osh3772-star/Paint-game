# KIT_Shield_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.
- 생성 스크립트: source/hq4_build.py + source/hq4_lib.py (HQ4 생성기, rigpass 2026-12-17 반영). source/batch3_c.py·hq3_c.py는 구버전 기록용이며 현 .blend를 만들지 않는다. hq3_c.py의 "Signal 앞면(Unity z -0.35)" 주석은 오기라 +0.35로 정정됨.
- 지정 치수(W x D x H): 0.68 x 0.32 x 0.62 m
- 실측 치수(W x D x H): 0.700 x 0.304 x 0.642 m (허용 0.646~0.714 / 0.304~0.336 / 0.589~0.651 이내, 상한 여유 W 14mm / D 32mm / H 9mm)
- 삼각형 LOD0: 11144 (목표 약 10000, 상한 폐기·고퀄 재설계), LOD1: 없음
- 메시 수: 19 (Body, ShellL, ShellR, ShellTrimL, ShellTrimR, GrowthRingL_0, GrowthRingL_1, GrowthRingR_0, GrowthRingR_1, Rim, TeamCore, CoreBorder, CoreStud, HandleGrip, StrapBottom, StrapTop, HingeLeafL, HingeLeafR, HingePin) + Empty Signal 1개. Ground 평면은 미리보기 전용으로 .blend·FBX에 없음.
- 컬렉션: Body (위 19개 메시), Sockets (Signal)
- 재질: PBR 텍스처 (shell, rubber, metal_teal, metal_dark, signal, gold, team_orange, team_blue 중 사용). 스무스 셰이딩 + 서브디비전/베벨.
- 텍스처: textures/ (gold_basecolor.png, gold_metallic.png, gold_roughness.png, metal_dark_basecolor.png, metal_dark_metallic.png, metal_dark_roughness.png, metal_teal_basecolor.png, metal_teal_metallic.png, metal_teal_roughness.png, rubber_basecolor.png, rubber_metallic.png, rubber_roughness.png, shell_basecolor.png, shell_metallic.png, shell_roughness.png, signal_basecolor.png, signal_metallic.png, signal_roughness.png, team_blue_basecolor.png, team_blue_metallic.png, team_blue_roughness.png, team_orange_basecolor.png, team_orange_metallic.png, team_orange_roughness.png)
- 소켓 (Unity 기준 위치 x, y, z): {"Signal": [0.0, 0.0, 0.35]}
- 움직이는 부품: 없음
- 가동 각도/간섭 주의: 움직이는 부품 없음. Signal 앞면(Unity z 0.35). 겹친 두 조개판은 성장 고리가 있는 곡면 껍데기, Team 중심 돔 + 블루 테두리. 전면 재설계(HQ4).
- 원점: 뒤판 중앙 (정면 -Y 방향으로 돌출)
- 뒤판 기준 뻗음(Unity 기준): 정면 +Z 0.272 m(CoreStud 끝) / 후방 -Z 0.032 m(HingeLeaf 끝), 뒤판(Body) Z -0.020~+0.040 m. 수직(Unity Y) ±0.321 m. 원점을 지면에 두면 하단이 0.321 m 박히므로, 배치 시 원점 높이를 0.321 m로 하면 하단이 지면에 닿고 그보다 높이면 뒤판이 땅에서 뜸. minY<0은 원점이 뒤판 중앙이라 설계상 정상(지면 침하 아님).
- 정리 내역 (rigpass 2026-12-17): 부유물 수정 — TeamCore 조립체(TeamCore+CoreBorder+CoreStud)가 조개판 앞면에서 28mm 떠 있었고 측면 미리보기에서 틈이 보였음. TeamCore 프로파일을 스템 고정형으로 교체(뒤쪽 r=0.13 스템이 y -0.03까지 들어가 Body 안에 박히고 양쪽 조개판을 관통, BVH 교차 Body 40쌍 확인)해 뒤판에 고정했고, 돔 앞면은 -0.30→-0.27이 됨. 치수 여유 확보 — Rim major 0.31→0.307·x스케일 1.10→1.09 (너비 0.713→0.700, 높이 0.648→0.642), 깊이는 돔 고정으로 0.334→0.304. 이름 정리 — Plate0/1→ShellL/ShellR, PlateTrim→ShellTrimL/R, GrowthRing→GrowthRingL/R_*, Strap0/1→StrapBottom/StrapTop, HingeLeaf0/1→HingeLeafL/R. 전 메시가 최소 1개 타 메시와 교차(BVH 실측)하며, 비매니폴드 엣지 0, 0면적 삼각형 0. 소켓 위치 미변경. 수정 전 .blend/.fbx는 source/backup_pre_rigpass/에 보관.
- 검증 2026-12-17: FBX를 새 빈 씬에 다시 가져와 실측 0.700 x 0.304 x 0.642 m, 삼각형 11144, 비매니폴드 엣지 0, 0면적 삼각형 0, 전 재질 PBR 텍스처 연결. Signal 소켓 Unity (0, 0, 0.35) 확인. FBX 내 메시 19개 + Empty 1개, 이름 중복 없음.
- 미리보기: Eevee (조명·그림자), 1200x800 시트 + 정면/측면/뒤 3/4/96px 축소.
