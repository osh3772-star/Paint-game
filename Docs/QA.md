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
