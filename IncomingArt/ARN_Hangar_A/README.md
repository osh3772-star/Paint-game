# ARN_Hangar_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트) — 전면 재설계 v2 (2026-12-17)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.
- 지정 치수(W x D x H): 9.00 x 6.00 x 6.50 m
- 실측 치수(W x D x H): 9.375 x 6.276 x 6.640 m
- 삼각형 LOD0: 23294 (목표 약 25000), LOD1: 7386
- 삼각형 v1: LOD0 1660, LOD1 544 (박스·원통 위주 — 전면 재설계로 교체, 원본은 source/backup_v1/ 보존)
- 메시 수: 154
- 움직이는 부품(COL_Parts, 원점=피벗): DoorMain [주름문 슬라이딩, 이동축=X(레일 방향), 원점=문 하단 중앙], HoseReel [호스 릴 회전, 회전축=Blender X(Unity X), 원점=릴 중심(4.55, -2.2, 1.6)], PersonDoor [출입문 경첩 회전, 회전축=Blender Z(Unity Y), 원점=경첩선(-2.75, 3.06)]
- 컬렉션: COL_Geo(고정) / COL_Parts(움직이는 부품). 리깅 노트는 .blend 내 RIG_NOTES 텍스트 참조.
- 재질(PBR, Principled BSDF + 이미지 텍스처): ConcreteBase, GlassTeal, GoldTrim, PaintShell, PaintTeal, RubberDark, SignalLime, SteelDark, TeamOrange
- 텍스처(textures/): concrete_base.png, glass_teal_base.png, gold_base.png, rubber_base.png, shell_base.png, signal_base.png, steel_base.png, teal_base.png, team_orange_base.png
- 소켓 (Unity 기준 위치 x, y, z): 없음
- 가동 각도/간섭 주의: 움직이는 부품: 큰 문 1(슬라이딩 X), 출입문 1(경첩 Z), 호스 릴 1(X 회전). 문은 닫힌 상태.
- 고퀄 재설계(v2): 아치 로프트 셸(반타원 지붕+게이블), 주름 문(14개 리브+횡바+힌지+상부 레일+문턱), 퍼린+리지 캡+게이블 리브, 호스 릴(3단 코일+노즐+드롭 호스), 루버+전후·측면 창, 홈통+다운스파우트 4개, 지붕 벤트 2, 모서리 기둥+베이스 플린스.
- 미리보기: Eevee(EEVEE) 조명·그림자, 1200x800 정면/측면/뒤 3/4 + 96px 축소
- 원점: 접지면 중앙 (지시서 §3 기준)
