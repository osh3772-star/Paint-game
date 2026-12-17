# JellyDrift 3차 고퀄 보강 패치 — C조 (REPORT_patch_C)

- 발행: 2026-12-17 · 지시서 v1.0 기준 · REPORT_batch3.md는 건드리지 않음 (3개 조 병렬 작업 충돌 방지)
- 제작: Blender 4.2.16 LTS (헤드리스, bpy 스크립트, voice-vm-1) · 빌드 스크립트 `scripts/hq3_c.py` (각 ID `source/hq3_c.py`에도 사본)
- 원본 .blend 백업: 각 ID `source/backup_pre_hq/<ID>.blend`
- 검수: 내보낸 FBX를 새 빈 씬에 다시 가져와 실측 (`scripts/verify_hq3c.py`, 결과 `scripts/verify_hq3_C.json`) — 치수 ±5%, 삼각형 상한, 비매니폴드 간선 0개, 0면적 삼각형 0개, 중복 삼각형 0개, 부호 체적>0(뒤집힌 법선 없음), Paint(BYTE_COLOR/POINT, 알파 1), Team 흰 꼭짓점만, 소켓 개수·위치 동일, 부동 부품 없음(BVH 실측), 움직이는 부품 90° 회전 시 신규 충돌 없음.

## 전/후 삼각형 수

| ID | 보강 전 | 보강 후 | 상한 | 비율 | 실측 치수 전 (W x D x H m) | 실측 치수 후 (W x D x H m) | 소켓 |
|---|---|---|---|---|---|---|---|
| ARN_Zone_A | 80 | 288 | 340 | 84.7% | 0.460 x 0.460 x 0.900 | 0.475 x 0.475 x 0.910 | Signal (0.0, 0.9, -0.0) 유지 |
| ARN_Flag_A | 180 | 264 | 290 | 91.0% | 1.000 x 0.300 x 2.690 | 1.020 x 0.300 x 2.690 | 없음 (Vane 회전축 Y 유지) |
| KIT_Shield_A | 468 | 768 | 820 | 93.7% | 0.680 x 0.315 x 0.620 | 0.690 x 0.333 x 0.640 | Signal (0.0, 0.0, 0.35) 유지 |
| KIT_Pulse_A | 456 | 744 | 800 | 93.0% | 0.540 x 0.485 x 0.560 | 0.540 x 0.499 x 0.560 | Muzzle (0.0, 0.0, 0.45) 유지 |

## 바꾼 내용

| ID | 추가 부품 | 비고 |
|---|---|---|
| ARN_Zone_A | BasePlinth(베이스 플린스), BaseStep(시그널 스텝), PoleCollar + PoleCollarMid(기둥 칼라 2개), FlagBorder(깃판 테두리 삼각판), FlagRibC 2개 + FlagRibD 4개(깃판 중앙·대각 리브, 전/후면) | Team 삼각 깃판·Signal 상단 위치 유지. 플린스로 W/D +3.3%, 깃판 테두리로 H +1.1% (모두 ±5% 이내) |
| ARN_Flag_A | CollarBase(기둥 칼라), PivotBlock(피벗 블록), CapSeat(꼭대기 캡 시트), VaneFrameTop/Bottom/EndL/EndR(베인 프레임 4면, Vane에 결합) | 체커 구멍 2개 실제 절단 유지. Vane 원점(기둥 축)·회전축 Y 유지. 프레임이 Vane과 함께 회전하며, CapSeat은 회전 쓸림을 피해 0.005 띄움. W +2.0% |
| KIT_Shield_A | GrowthRing 2개(돔을 감는 성장 고리), RimBarTop/Bottom(림 트림), CoreBorder(Team 코어 테두리 디스크), HandleGrip + HandlePost 2개(뒤판 손잡이), Strap 2개(뒤판 스트랩), HingeLeaf 2개 + HingePin(힌지) | Signal 앞면 위치·뒤판 중앙 원점 유지. 뒤판 부품은 깊이 +5% 한도 안에 들도록 최대 돌출 0.018m로 설계 (D +4.1%) |
| KIT_Pulse_A | DrumRing 2개(동심원 드럼 링, Rotor에 결합), Grill 3개(전면 그릴, 0°/60°/120°), Vent 4개(측면 벤트), HandleBar + HandlePost 2개(뒤판 손잡이), Foot 2개(받침 다리) | Rotor 정면 Z 회전·Muzzle 끝 위치·뒤판 중앙 원점 유지. 드럼 링이 Rotor와 함께 회전하며 그릴과 충돌 없음 (90° 회전 실측) |

## 보강하지 않은 부분 (이유)

- **KIT_Pulse_A 받침 다리 — 아래로 긴 다리 대신 전방 스탠드 발**: 본체 하단(z -0.28) 아래 여유는 ±5% 높이 한도 기준 0.014m뿐이라, 아래로 뻗는 다리는 치수를 초과한다. 대신 하단 모서리에서 전방(-Y)으로 뻗는 스탠드 발 2개로 받침 기능을 표현했다 (치수 변화 없음).
- **KIT_Shield_A 뒤판 손잡이 — 낮은 프로파일**: 뒤판 뒤쪽 여유도 깊이 +5% 한도 기준 0.021m뿐이라, 손잡이·스트랩·힌지 모두 돌출 0.018m 이내의 낮은 프로파일로 만들었다.
- **ARN_Flag_A 꼭대기 캡 — 시트만 추가**: 금색 구체 캡 자체는 원본 그대로 두고, 회전하는 베인 프레임과 간섭하지 않는 위치에 캡 시트만 받쳤다.

## 검수 결과

- 4종 전부 PASS (0건 실패): 재임포트 치수 ±5% 이내, 삼각형 상한 이내, 소켓 위치 오차 0.002m 이내, 지면 접촉(Zone/Flag min_z = 0), 비매니폴드 간선 0개, 0면적·중복 삼각형 0개, 부호 체적 양수, Paint 누락 없음, Team 흰 꼭짓점만, 중복 이름·음수 배율 없음, 부동 부품 없음, Vane/Rotor 90° 회전 시 신규 충돌 없음.
- 미리보기: 각 ID `preview/<ID>.png` (1200x800, 정면/측면/뒤 3/4/96px 축소, 중간 명도 청회색 배경) 재생성.
