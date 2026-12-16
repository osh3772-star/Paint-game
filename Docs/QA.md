# 검증 기록

## 기준 환경

Windows x64, AMD Radeon 780M, 메모리 16GB. Unity 6000.3.29f1, URP 17.3.0, Input System 1.20.1, NGO 2.14.0, Multiplayer Services 2.5.1. Unity 6.7 대신 개발 지시서가 허용한 설치 버전을 썼다. 헤드리스 프로세스의 프레임 수는 화면 성능 측정에 포함하지 않는다.

| 단계 | 실행 | 관찰 |
|---|---|---|
| M0 | EditMode, PlayMode | 초기 씬 진입과 설정 데이터 로드 각각 1건 통과. PC_RPAsset tier 1 및 후처리 프로필 확인 |
| M1a | PlayMode Paint | 처음 396칸과 0.14%, 같은 색 재입력 0칸, 덮어쓰기 396칸 확인 |
| M1 | PlayMode Climb | 279,300칸, 벽 오르기 최고 2.14m, 충전 5 → 20.48 |
| M2 | PlayMode Round | 2건 통과. 카운트다운 잠금, 낙사와 복귀, 최종 판정 고정, 등반 재시험 |

## 원본 보존과 도구

기존 지시서와 자료 폴더는 저장소 바깥에 유지한다. Tools/Run.ps1은 Unity 에디터를 별도 배치로 열고 로그를 QA에 쓴다. Unity 프로젝트 생성과 빌드, 패키지 관리, CLI, craft-game-floors, UI와 uGUI, URP 후처리, 입력과 카메라, 오디오 설계, build-multiplayer-game의 SKILL.md를 참고했다. 새 프로젝트의 visual-baseline, packages-and-identity, join-and-terms, checklist, common-mistakes와 게임 제작의 art-direction, playable-loop, visual-scorecard, NGO 2.14의 custom-messages, network-topologies, client-anticipation, dealing-with-latency를 검토했다. 서비스 쪽은 [방 만들기](https://docs.unity.com/en-us/mps-sdk/create-session), [참가](https://docs.unity.com/en-us/mps-sdk/join-session), [연결](https://docs.unity.com/en-us/mps-sdk/session-networking)과 설치본 SessionHandler.cs 및 SessionOptionsExtensions.cs를 대조했다.
| M2 | Prototype 실행본 180초 | 77,379 대 114,138칸. 숨긴 창의 루프 평균 118.8fps, 캡처 실패로 화면 성능 판정에서 제외 |
| M3 | 2인 로컬 및 실제 Relay | 100ms와 150ms 모의 지연, 각각 이동 메시지 3% 손실. 양방향 수신 확인 |
| M4 | 2인 직접 연결 | 14초 단축 경기, 지연 100ms·손실 3%, 해시 E41D71EB 일치 |
| M4 | 8개 Windows 실행본, 한 PC | 180초 실제 Relay, 비신뢰 메시지 손실 2%. 95,301 대 87,462칸, 4CF0A7A1 및 개인별 점수와 처치 모두 8/8 일치. 앱 데이터 최대 호스트 111,270 B/s, 다른 참가자 15,914 B/s. 게스트 세션 정리 경고 발생 |
| M4 | 별도 에디터 2개 | 지연 150ms 적용, 게스트 158ms 관찰. 18초 게임, 15,730 대 10,328칸, 1098CC8E 일치. 초기 임포트 때 UnityEditor.Search 내부 예외 1건, 클라이언트 재실행 후 종료 확인 |
| M4 | EditMode Grid, PlayMode Gameplay | 독립 메시로 고친 두 복제본에 240회 전송·중복 시험 포함 2/2, 이동 및 라운드 2/2 통과 |
| M5 | PlayMode Pad | 3/3. 가상 Gamepad의 단추 이벤트로 타이틀, 이름 편집, 설정, 연습, 일시정지, 장비 변경 및 복귀 |
| M5 | 2인 Relay 재경기 | 두 게임 모두 결과 일치. 733ECB48 → E5252A26, 대기실 복귀와 준비 초기화 확인 |
| M6 | PlayMode Kits2 | 4/4. 실제 연습장 진입, 8개 세트 잉크 소모, 특수 사용, 출발점 도약 후 착지 |
| M6 | SDL3 3.4.22 x64 | 패키지 제공자 SHA-256 일치. 초기화 성공. 연결된 패드 0개로 실제 자이로 동작 미확인 |
