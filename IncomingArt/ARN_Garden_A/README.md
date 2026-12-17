# ARN_Garden_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트) — 전면 재설계 v2 (2026-12-17)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.
- 지정 치수(W x D x H): 7.60 x 5.60 x 7.00 m
- 실측 치수(W x D x H): 7.900 x 5.840 x 7.320 m
- 삼각형 LOD0: 31206 (목표 약 30000), LOD1: 7610
- 삼각형 v1: LOD0 1824, LOD1 588 (박스·원통 위주 — 전면 재설계로 교체, 원본은 source/backup_v1/ 보존)
- 메시 수: 310
- 움직이는 부품(COL_Parts, 원점=피벗): DoorLeaf_L [이중문 경첩 회전, 회전축=Blender Z(Unity Y), 원점=경첩선(x=-0.72, y=-2.86)], DoorLeaf_R [이중문 경첩 회전, 회전축=Blender Z(Unity Y), 원점=경첩선(x=0.72, y=-2.86)]
- 컬렉션: COL_Geo(고정) / COL_Parts(움직이는 부품). 리깅 노트는 .blend 내 RIG_NOTES 텍스트 참조.
- 재질(PBR, Principled BSDF + 이미지 텍스처): ConcreteBase, GlassLit, GlassTeal, GoldTrim, LeafGreen, PaintShell, PaintTeal, RubberDark, SoilDark, SteelDark
- 텍스처(textures/): concrete_base.png, glass_lit_base.png, glass_teal_base.png, gold_base.png, leaf_base.png, rubber_base.png, shell_base.png, soil_base.png, steel_base.png, teal_base.png
- 소켓 (Unity 기준 위치 x, y, z): 없음
- 가동 각도/간섭 주의: 움직이는 부품: 이중문 2(경첩 Z 회전). 창은 불투명 청록, 밝은 창 4개 금색(발광).
- 고퀄 재설계(v2): 피치 지붕 글라스하우스 로프트, 잎맥형 메인 리브+대각 베인+퍼린(튜브), 밝은 창 4개+전후·측면 창 멀리언, 문틀+이중문+계단 2단, 리지 벤트 3+피니얼, 화단 4+흙+잎 식물 12그루, 홈통+다운스파우트.
- 미리보기: Eevee(EEVEE) 조명·그림자, 1200x800 정면/측면/뒤 3/4 + 96px 축소
- 원점: 접지면 중앙 (지시서 §3 기준)
