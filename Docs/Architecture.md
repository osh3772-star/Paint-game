# 잉크 설계와 출처

제공된 REFERENCE.md와 mixandjam.zip을 읽기 전용으로 사용했다. 배포 폴더에는 조사 이미지나 원본 프로젝트 파일을 넣지 않는다.

| 참고한 자료 | 확인 범위 | JellyDrift 구현 |
|---|---|---|
| [Mix and Jam](https://github.com/mixandjam/Splatoon-Ink) | ZIP 내 Assets/Scripts/PaintManager.cs의 initTextures와 paint, ShootingSystem.cs의 Update와 VisualPolish | Assets/Ink/InkField.cs의 Add와 Splat, Drift.Spray에서 표면 선택과 발사를 분리한다. 원본의 GPU별 텍스처 초기화 및 렌더러 피처는 복사하지 않았다. |
| [Michael Szolowicz](https://www.michaelszolowicz.com/splatoon.html) | 제공 문서 2절의 DrawSplat, ReadPixel, UpdateMovementState, FinishUpdateMovementState 설명. 전체 소스 미제공 | InkField.Read와 Pilot.Move에서 발밑과 앞을 검사한다. Glaze.shader의 frag에서 RG 두 채널에 선택한 팀 색을 적용한다. |
| [Inkwave](https://github.com/jaydendavisnc/inkwave) | 제공 문서 3절의 공유 아틀라스와 CPU 격자 개념. 파일명과 함수명은 자료에 없음 | InkField.Add에서 표면별 UV2를 묶고 Apply가 정수 좌표를 기록한다. Flush는 변경이 있는 프레임에 한 번만 GPU로 전송한다. |

## 설계 결정

- CPU의 1024×1024 소유권 배열이 유일한 판정 원본이다. 1m는 12칸이다. 색을 GPU에서 읽어 오는 단계가 없어 ReadPixels나 비동기 GPU 판정 요청이 필요 없다.
- 경사·평지·상자 위는 점수에 들어간다. 벽, 철제 차단물, 구조물 아래 바닥은 제외한다. 255는 가려진 칸이고 0은 빈칸이다. 점유율 분모는 칠할 수 있는 전체 바닥이다.
- 점수는 한 칸의 소유자가 바뀔 때 증감한다. 비어 있는 비율이 있어 두 팀 수치의 합은 100%보다 작을 수 있다. 개인 점수에는 새로 칠한 칸과 상대 색을 덮은 칸이 누적된다.
- 3인칭 카메라는 Shoulder.Follow에서 벽과 구 충돌 거리를 재고 잠수 높이를 시간에 따라 보간한다. 입력은 Controls.Sample에서 Orders로 변환한다. 속도와 장비 수치는 Assets/Resources/Rules.json에 있다.

## 세션과 신뢰 경계

Unity Multiplayer Services의 WithRelayNetwork가 비공개 방과 참가 코드를 관리한다. 같은 네트워크에서는 호스트 IPv4로 Unity Transport에 직접 연결할 수도 있다. 로컬 게임은 서비스 인증을 기다리지 않는다. 게임 도중에는 NGO의 사용자 지정 메시지로 좌석과 경기 상태를 교환한다. 경쟁 순위를 위한 전용 서버나 조작 방지 시스템은 범위에 없다.

- Link가 실제 발신 클라이언트에 좌석을 배정한다. 대기실에서만 장비와 팀을 바꾼다. 최대 4명씩 두 팀과 관전 두 자리다.
- 자기 이동은 로컬에서 처리한다. 방장은 이동 거리와 경계, 표면·충돌을 확인한다. 다른 캐릭터의 움직임은 프레임 시간에 따라 보간한다.
- 방장이 경기 시간, 잉크 소비, 명중과 결과를 결정한다. 움직임과 상태는 오래된 패킷을 버릴 수 있다. 칠의 정수 좌표·반경·팀은 순서 보장 채널로 묶어 보내며 최종 상태는 마지막 칠 메시지 뒤에 보낸다.
- 지연 옵션은 메시지 큐에 편도 지연을 지정한 왕복 시간의 절반씩 추가한다. 손실 옵션은 비신뢰 채널에 적용한다. 화면의 통신량은 송수신 앱 데이터 합계로 하위 프로토콜 헤더는 포함하지 않는다.
