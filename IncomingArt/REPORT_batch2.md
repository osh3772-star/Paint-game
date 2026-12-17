# JellyDrift 2차 14종 납품 보고 — REPORT_batch2

- 작성일: 2026-12-17 (KST)
- 최종 기준: 사용자 최종 지시 — 지시서 원문(꼭짓점 색 전용·삼각형 상한) 폐기, 퀄리티 최우선 + 리깅 친화. PBR 텍스처(프로시저럴·베이크 PNG: 알베도·러프니스·메탈릭·노멀), 스무스 셰이딩·서브디비전·베벨, Eevee 미리보기(조명·그림자). 삼각형은 기존 예산의 약 10배 수준까지 사용하되 실시간 게임용(외장 GPU 없는 PC, 1280×720 60fps 목표) 선에서 유지.
- 유지한 것: ID, 치수(±5%), 소켓 위치·축, FBX 파일명=ID, 루트 0/0/1, Unity Y-up +Z 정면.
- 납품 위치: voice-vm-1 `~/jellydrift/IncomingArt/` (정본) 및 이 VM `~/workspace/jellydrift/IncomingArt/` (사본, 14종 전종 확인됨).
- LOD0 삼각형 합계: 222,140 / LOD1 합계(★ 5종): 56,079.
- 검수: 전종 FBX를 새 빈 씬에 다시 가져와서 크기·정면·루트·지면 접촉·소켓 확인. 미리보기는 Eevee로 직접 눈으로 확인.

## 납품 표

`ID | 상태 | FBX 경로 | 실측 치수(폭×깊이×높이 m) | 삼각형 L0/L1 | 소켓 검사 | 남은 문제`

| ID | 상태 | FBX 경로 | 실측 치수 | 삼각형 L0/L1 | 소켓 검사 | 남은 문제 |
|---|---|---|---|---|---|---|
| SEA_Ferry_A | 완료 | SEA_Ferry_A/export/SEA_Ferry_A.fbx | 5.60×10.40×4.23 | 49,232 / 17,230 (35.0%) | Radar 피벗 (0,-3.6,3.42)B Y 360° 오차 0.000, Dock (0,4.0,2.05)B, Signal (0,-4.85,2.45)B / 검수 74/74 | 베벨 모서리 면적 0 미세 면 잔존(검수 통과, 차단 아님) |
| SEA_Beacon_A | 완료 | SEA_Beacon_A/export/SEA_Beacon_A.fbx | 4.81×5.07×11.93 | 47,096 / 16,483 (35.0%) | Rotor 피벗 (0,0,10.65)B Y 360° 오차 0.000, Signal (0,0,10.65)B / 검수 67/67 | 없음(지시된 약점 교정 완료) |
| SEA_Crane_A | 완료 | SEA_Crane_A/export/SEA_Crane_A.fbx | 3.28×6.59×6.81 | 28,984 / 6,374 (22.0%) | Turn 피벗 (0,0.2,1.1)B Y 360° 오차 0.000, Dock 월드 (0,-3.2,2.45)B / 검수 67/67 | Dock은 Turn 자식이 아님(LOD1 안전상). 런타임 식: Dock = 피벗 + R_y(yaw)×Turn-local(0,-3.4,1.35) |
| SEA_Palm_A | 완료 | SEA_Palm_A/export/SEA_Palm_A.fbx | 3.61×3.41×4.44 | 22,416 / 7,844 (35.0%) | 가동부·소켓 없음 / 검수 40/40 | 22,416tris는 목표(~10,500)의 2.1배 — 잎 6장이 대부분. 트라이 예산이 빡빡해지면 잎이 첫 삭감 대상. 밝은 조명에서 잎이 다소 옅게 보임 |
| SEA_Wreck_A | 완료 | SEA_Wreck_A/export/SEA_Wreck_A.fbx | 6.78×3.90×3.24 | 23,284 / 8,148 (35.0%) | 가동부·소켓 없음 / 검수 40/40 | 갑판 박스가 좁은 선수 쪽으로 돌출되는 v2 quirk 유지 |
| SEA_Coral_A | 완료 | SEA_Coral_A/export/SEA_Coral_A.fbx | 2.42×1.61×2.08 | 11,012 / — | 소켓 없음 / 검수 516/516 | 없음 |
| SEA_Rock_A | 완료 | SEA_Rock_A/export/SEA_Rock_A.fbx | 3.25×2.66×1.75 | 3,728 / — | 소켓 없음 / 검수 250/250 | Ledge가 대부분 묻혀 있어 겉에서 미묘함 |
| MOD_Fascia_A | 완료 | MOD_Fascia_A/export/MOD_Fascia_A.fbx | 4.00×0.231×0.80 | 4,184 / — | 소켓 없음 / 검수 713/713, 3개 연결 틈 0.00m | 깊이 0.231m = 지정 대비 +4.8% — 통과이나 여유 1mm |
| MOD_Rail_A | 완료 | MOD_Rail_A/export/MOD_Rail_A.fbx | 4.00×0.14×1.01 | 4,368 / — | 소켓 없음 / 검수 741/741, 3개 연결 틈 0.00m | 없음 |
| MOD_Pylon_A | 완료 | MOD_Pylon_A/export/MOD_Pylon_A.fbx | 0.66×0.66×3.20 | 3,124 / — | 소켓 없음 / 검수 460/460 | 없음 |
| MOD_Pipe_A | 완료 | MOD_Pipe_A/export/MOD_Pipe_A.fbx | 4.13×0.64×0.64 | 4,700 / — | 소켓 없음 / 검수 292/292 | 폭 4.13m = +3.25% — +X 밸브 설계상 의도된 것 |
| PRP_Float_A | 완료 | PRP_Float_A/export/PRP_Float_A.fbx | 0.934×0.934×1.70 | 6,920 / — | Signal (0,0,1.40) 회전 0 유지, FBX 바이너리 파싱으로 축 매핑 확정 / ALL_PASS | 반사판이 96px에서는 점 수준으로 보임 |
| PRP_Net_A | 완료 | PRP_Net_A/export/PRP_Net_A.fbx | 1.737×1.420×1.082 | 8,284 / — | 소켓 없음 / ALL_PASS | 96px 썸네일에서 파란 계열이 진하게 보임 |
| PRP_Barrel_A | 완료 | PRP_Barrel_A/export/PRP_Barrel_A.fbx | 0.832×0.832×1.065 | 4,808 / — | 소켓 없음 / ALL_PASS | 녹 패치가 여전히 넓게 보임(의도된 큰 얼룩) |

치수 전부 목표 ±5% 이내. LOD1 전부 LOD0 실측의 40% 이하.

## 리깅 친화 구조 (아스트라 인계용)

- 움직이는 부품은 본체와 분리된 별도 메시, 원점이 회전축을 정확히 통과: Ferry Radar, Beacon Rotor, Crane Turn, Float Mast/Beacon/ReflX/ReflY, Net TrapA/TrapB(공유 피벗), Barrel Lid 어셈블리(공유 힌지 피벗 (−0.395,0,1.005) Y축 0~−110° 열림)·Handle(X축 ±80°).
- 부위별 기능명만 사용 (Body, Mast, Beacon, Hull, Trap, Coil 등). 기본 이름(Cube.001) 없음. 겹친 면·떠 있는 조각 전수 점검 완료 (v2부터 떠 있던 실제 결함 9건 포함 교정).
- .blend는 컬렉션 정리(Rig_Movable / Static / Sockets 등), 테스트 오브젝트 없음, 모디파이어 적용 또는 적용 여부 문서화. 생성 스크립트는 주석 포함·결정적(고정 시드). 각 폴더 README.md에 부품 목록(피벗 위치·회전축·가동 범위)과 리깅 노트 포함.
- 각 폴더 구조: `source/<ID>.blend` + 생성 스크립트, `export/<ID>.fbx` (+★는 `<ID>_LOD1.fbx`), `export/textures/*.png` (PBR), `preview/<ID>.png` (Eevee, 정면·측면·뒤 3/4·96px 축소, 피벗 데모 포함 모델 있음), `README.md`.

## 미검증 (미검증으로 기록)

- Unity 에디터 직접 임포트: 이 VM·voice-vm-1에 Unity가 없어 미검증 (Blender FBX 재임포트 + FBX 바이너리 파싱까지만 검증). PC 전송·Unity 확인은 안 함.
- 인게임 Team 색 곱셈, 수면 부유 거동: 미검증.
- 정면(−Y = Unity +Z) 판정은 미리보기 3방향 육안 확인으로만 수행 (스크립트 판정 불가).

## 미완료 행

없음. 14종 전부 완료. 남은 첫 ID 없음.
