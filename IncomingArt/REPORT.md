# JellyDrift 1차 10종 납품 보고서 (REPORT.md)

- 작성: 2026-12-17 (KST), 코디네이터 조립
- 적용 규칙: 사용자 최종 지시 — 지시서 무시, 퀄리티 최우선 + 리깅 친화. 삼각형 예산 상한 폐기(약 10~20배 수준), 꼭짓점 색 규칙 폐기(PBR 텍스처, 메탈릭·러프니스), 스무스 셰이딩·서브디비전·베벨 적극 사용. 유지: ID, 치수 ±5%, 소켓 위치·축, FBX 파일명=ID, 루트 0/0/1, Unity Y-up +Z 정면. 미리보기는 Eevee(조명·그림자)로 촬영, 코디네이터가 직접 눈으로 확인.
- 검수: 각 모델 FBX를 새 빈 씬에 재임포트해 크기·정면·루트·중립 자세·지면 접촉·법선·면적 0 삼각형·떠 있는 부품·중복 이름·소켓·Team 전환·96px 식별을 확인. Unity 에디터 내 실제 가져오기·실기동은 전 모델 미검증(README에 명시).
- 총 삼각형 수: 276,738 (10종 합계)

| ID | 상태 | FBX 경로 | 실측 치수 (m) | 삼각형 수 | 소켓 검사 | 남은 문제 |
|---|---|---|---|---|---|---|
| ENM_Skater_A | 완료 (v2.1) | export/ENM_Skater_A.fbx | 1.240×1.141×1.053 | 31,188 | Muzzle Unity (0, 0.095, 0.5); WheelL/R 피벗 (±0.50, 0, 0.22) X축, 정지 회전 0으로 베이크; 재임포트 issues 0 | 휠웰 백월 디스크 하단 모서리가 Body 최저점 z 0.0(바퀴 뒤에 가려짐, 지면 관통 없음); 림 토러스-타이어 내부 겹침(외부 불가시); Team 측면 플레이트가 측면에서 큰 흰 타원(v2 설계 의도) |
| OBJ_Relay_A | 완료 (v2.1) | export/OBJ_Relay_A.fbx | 1.300×1.310×2.420 | 22,092 | Rotor 피벗 (0, 0, 2.28) Y축, 블레이드 뿌리 허브 연장; Signal Unity (0, 2.2, 0); 재임포트 issues 0 | 정면에서 로터 블레이드가 피치 때문에 얇은 막대처럼 보임(설계 특성) |
| ENM_Puffer_A | 완료 (v2.1) | export/ENM_Puffer_A.fbx | 1.397×1.490×1.588 | 42,672 | Turret 피벗 Blender (0, 0.02, 1.28), Unity Y yaw ±120°; Muzzle Unity (0, 1.44, 0.69); 재임포트 49/49 통과 | 몸통이 넓은 흰 면 + 반점 텍스처라 추가 개선은 텍스처 재작업 필요 |
| ENM_Ray_A | 완료 (v2.1) | export/ENM_Ray_A.fbx | 2.253×1.253×0.686 | 30,176 | WingL/R 피벗 Blender (±0.30, 0, 0.42), Unity Z flap ±35°; Muzzle Unity y 실측 0.011(목표 0.03, 허용 내); 재임포트 59/59 통과 | Muzzle y가 목표보다 0.019 낮음(허용 내로 기록) |
| BOS_Carillon_A | 완료 (v2.1) | export/BOS_Carillon_A.fbx | 4.591×3.745×3.802 | 95,810 | Bell 피벗 Blender (0, -1.55, 3.35) Unity X +25°; ArmL/R (±1.55, 0, 2.95) Unity X -60°; Core Unity (0, 2.3, 0.68); Muzzle (0, 2.52, 1.2); 재임포트 73/73 통과 | 최대 자세에서 팔 집게가 종에 매우 근접 — Unity에서 중간 각도(-30° 부근) 다시 눈으로 확인할 것; LOD1 없음(신규 규칙에서 요구 안 함) |
| COL_Star_A | 완료 (v2) | export/COL_Star_A.fbx | 0.460×0.324×0.540 | 5,496 | 회전 중심 = 시각적 무게중심; 재임포트 43/43 통과 | 없음(측면은 두꺼운 돌출 별 형태) |
| OBJ_Coffer_A | 완료 (v2) | export/OBJ_Coffer_A.fbx | 1.196×0.857×0.922 | 17,490 | Lid 힌지 Blender (0, 0.40, 0.90) X축 -105°; Dock Unity (0, 0.31, 0); Lid 스윙 0/-35/-70/-105° 겹침 0쌍; 재임포트 74/74 통과 | 깊이가 +5% 한계 근처 — 확대 금지 |
| OBJ_Exit_A | 완료 (v2) | export/OBJ_Exit_A.fbx | 2.857×2.857×0.493 | 12,634 | Rotor 원점 Blender (0, 0, 0.155) Z축, 360° 회전 겹침 0(베어링 간격 3mm); Signal Unity (0, 0.48, 0); 안쪽 지름 1.9m; 재임포트 88/88 통과 | 정면·측면은 평평한 플랫폼이라 식별은 3/4 뷰가 담당 |
| OBJ_Cell_A | 완료 (v2) | export/OBJ_Cell_A.fbx | 0.676×0.690×0.840 | 8,432 | 소켓 없음(회복 캡슐); 지면 접촉·뒤판 원점 확인; 재임포트 전 항목 통과(ok: true) | 잎 손잡이가 흰 바탕에 흰색이라 베벨 음영+금색 다이아몬드로 구분되는 정도(Team 흰색 의도) |
| KIT_Sonar_A | 완료 (v2) | export/KIT_Sonar_A.fbx | 0.636×0.403×0.545 | 10,748 | Dish 원점 Blender (0, -0.27, 0.05), Unity Y ±40°; Signal Unity (0, 0.05, 0.348); 0°·±40° 정점 BVH 관통 0개; 재임포트 전 항목 통과(ok: true) | DishHub(피드)가 Dish와 함께 움직이지 않음 — Unity에서 Dish와 함께 움직여야 하면 Hub를 Dish 자식으로 붙일 것; Dish 60°에서는 하우징과 겹침(설계 한계, 가동 범위 ±40° 이내 사용) |

## 공통 사항
- 각 ID 폴더: `source/<ID>.blend` + 빌드 스크립트, `export/<ID>.fbx` + PBR 텍스처 PNG(BaseColor/Roughness/Metallic, Skater·Relay 21장, Puffer·Ray·Carillon·Cell·Sonar 18장, Star·Coffer 16장, Exit 20장), `preview/<ID>.png`(Eevee, 1200×800 이상), `README.md`(실측 치수·삼각형 수·재질/텍스처 목록·소켓 Unity 위치·가동 범위·리깅 노트 포함).
- 리깅 인계: 움직이는 부품은 본체와 분리된 별도 메시, 원점·축 정확, 부위별 명확한 이름, ID 이름 컬렉션 정리, .blend·스크립트에 피벗 표·가동 범위 주석 포함. 구버전(v1)은 `source/<ID>_v1_old.blend` 또는 `_old_20261217/`에 백업.
- 미검증(전 모델 공통): Unity 에디터 내 실제 가져오기·팀 틴트 표시·애니메이션 실기동. Blender 재임포트 + FBX 이진 파싱 + Eevee 미리보기 육안 검수까지만 완료.
- PC(H255)로는 보내지 않음. Muse VM 사본: `~/workspace/jellydrift/IncomingArt/` (동일 구조).
