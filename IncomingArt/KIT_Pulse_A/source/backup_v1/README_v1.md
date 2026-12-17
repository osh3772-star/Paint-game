# KIT_Pulse_A

- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트)
- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.
- 지정 치수(W x D x H): 0.54 x 0.48 x 0.56 m
- 실측 치수(W x D x H): 0.540 x 0.499 x 0.560 m
- 삼각형 LOD0: 744 (상한 800), LOD1: 없음
- 메시 수: 19 (Body, Rotor, Ring, Core, Nozzle, Grip0, Grip1, Grill0, Grill1, Grill2, Vent0, Vent1, Vent2, Vent3, HandleBar, HandlePost0, HandlePost1, Foot0, Foot1)
- 재질: Enamel, Team (최대 2개). 꼭짓점 색 Paint(BYTE_COLOR, POINT, 알파 1).
- 소켓 (Unity 기준 위치 x, y, z): {"Muzzle": [0.0, 0.0, 0.45]}
- 가동 각도/간섭 주의: Rotor는 정면 Z(Unity) 축 회전. Muzzle은 드럼 끝. 회전 시 본체 관통 없음. HQ 보강: 동심원 드럼 링 2개(Rotor에 결합·함께 회전), 전면 그릴, 측면 벤트, 뒤판 손잡이, 받침 다리(전방 스탠드 발).
- 원점: 뒤판 중앙 (정면 -Y 방향으로 돌출)
