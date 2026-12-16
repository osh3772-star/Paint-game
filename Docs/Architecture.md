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
