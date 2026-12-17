# ARN_Tram_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트) — 전면 재설계 v2 (2026-12-17)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.
- 지정 치수(W x D x H): 3.00 x 8.00 x 3.10 m
- 실측 치수(W x D x H): 3.140 x 8.316 x 3.100 m
- 삼각형 LOD0: 25024 (목표 약 30000), LOD1: 6966
- 삼각형 v1: LOD0 2004, LOD1 644 (박스·원통 위주 — 전면 재설계로 교체, 원본은 source/backup_v1/ 보존)
- 메시 수: 117
- 움직이는 부품(COL_Parts, 원점=피벗): Axle_B0 [차축 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Axle_B1 [차축 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Axle_F0 [차축 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Axle_F1 [차축 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Bogie_B [대차 요(yaw) 회전 가능, 회전축=Blender Z(Unity Y), 원점=대차 중심], Bogie_F [대차 요(yaw) 회전 가능, 회전축=Blender Z(Unity Y), 원점=대차 중심], Door_L_B [슬라이딩 문, 이동축=Y(옆으로 미끄러짐), 원점=문 중심], Door_L_F [슬라이딩 문, 이동축=Y(옆으로 미끄러짐), 원점=문 중심], Door_R_B [슬라이딩 문, 이동축=Y(옆으로 미끄러짐), 원점=문 중심], Door_R_F [슬라이딩 문, 이동축=Y(옆으로 미끄러짐), 원점=문 중심], FanRotor_B [AC 팬 회전, 회전축=Blender Z(Unity Y), 원점=팬 중심], FanRotor_F [AC 팬 회전, 회전축=Blender Z(Unity Y), 원점=팬 중심], Mirror_L [미러 접이, 회전축=Blender Z(Unity Y), 원점=팔 베이스], Mirror_R [미러 접이, 회전축=Blender Z(Unity Y), 원점=팔 베이스], Suspension_B0_L [현가 압축, 이동축=Z, 원점=댐퍼 중심], Suspension_B0_R [현가 압축, 이동축=Z, 원점=댐퍼 중심], Suspension_B1_L [현가 압축, 이동축=Z, 원점=댐퍼 중심], Suspension_B1_R [현가 압축, 이동축=Z, 원점=댐퍼 중심], Suspension_F0_L [현가 압축, 이동축=Z, 원점=댐퍼 중심], Suspension_F0_R [현가 압축, 이동축=Z, 원점=댐퍼 중심], Suspension_F1_L [현가 압축, 이동축=Z, 원점=댐퍼 중심], Suspension_F1_R [현가 압축, 이동축=Z, 원점=댐퍼 중심], Wheel_B0_L [바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Wheel_B0_R [바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Wheel_B1_L [바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Wheel_B1_R [바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Wheel_F0_L [바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Wheel_F0_R [바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Wheel_F1_L [바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심], Wheel_F1_R [바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심]
- 컬렉션: COL_Geo(고정) / COL_Parts(움직이는 부품). 리깅 노트는 .blend 내 RIG_NOTES 텍스트 참조.
- 재질(PBR, Principled BSDF + 이미지 텍스처): DarkGlass, GlassLit, GlassTeal, GoldTrim, LampWhite, PaintShell, PaintTeal, RubberDark, SignalLime, SteelDark, TailRed, TeamBlue, TeamOrange
- 텍스처(textures/): darkglass_base.png, glass_lit_base.png, glass_teal_base.png, gold_base.png, lamp_base.png, rubber_base.png, shell_base.png, signal_base.png, steel_base.png, tailred_base.png, teal_base.png, team_blue_base.png, team_orange_base.png
- 소켓 (Unity 기준 위치 x, y, z): 없음
- 가동 각도/간섭 주의: 움직이는 부품: 바퀴 8(차축 X 회전), 차축 4, 대차 2(요), AC 팬 2(Z 회전), 문 4(슬라이딩 Y), 미러 2(접이 Z), 현가 8(Z 압축). 선수 -Y(Blender) = +Z(Unity).
- 고퀄 재설계(v2): 로프트 곡선 차체(테이퍼 노즈·테일), 곡면 윈드실드+와이퍼, 래핑 윈도우 밴드+멀리언, 문짝+유리+손잡이+스텝, 물결 띠 2단+셰브론, 지붕 AC 2+팬+벤트+레일+페어링+비컨, 대차+토러스 타이어+스포크 휠+차축+현가, 헤드/테일램프+범퍼, 팀 플레이트 양면.
- 미리보기: Eevee(EEVEE) 조명·그림자, 1200x800 정면/측면/뒤 3/4 + 96px 축소
- 원점: 접지면 중앙 (지시서 §3 기준)
