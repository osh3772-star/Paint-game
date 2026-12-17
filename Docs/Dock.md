# 제작팀 모델 적용 기록

2026-12-17 인계된 모델 36종을 적용했다. 프로젝트의 IncomingArt를 원본으로 유지한다. 2차 최종본의 등대, 크레인, 여객선, 야자수, 난파선도 포함한다. 별도 플레이어 캐릭터와 무기는 이번 인계에 포함되지 않았다.

## 확인 위치

- 대전 4개 맵의 출격 링·조명·구조물, 전차역 왕복 열차, 거점 점령전의 깃발을 확인한다.
- 탐험 작업대에서 장비별 실제 렌더 이미지를 볼 수 있다. 피코의 청음기 접시와 파동 드럼은 작동 시 가동하고 방패는 앞으로 나온다.
- 첫 섬에서 회복 캡슐, 항로 조각, 회전 신호기와 금고를 확인한다. 여섯 번째 섬에서는 카리용의 공격 예고에 맞춰 팔과 종이 움직인다.
- Builds/Dock/Index.html에서 모델별로 양 팀 색과 거리별 메시를 비교한다. 실제 경기에 들어가는 색은 팀 설정에 따라 달라진다.
- Art/Dock의 Blender 원본 25개는 뼈에 부품을 고정한 방식이다. 1~97프레임에서 가동 범위를 확인할 수 있다. Blender에서 보이는 시연 동작과 게임 중의 반응은 구분된다. 예를 들어 통발과 드럼통은 게임에서 작게 흔들리며 수집 대상이 아니다.

## 렌더링과 가동축

Unity는 같은 피벗에 부품을 연결한다. 모델별 스킨 계산 또는 Animator 없이 Machine, Pico, HarborMotion, Expedition에서 시간·이동량·공격 상태를 사용한다. 포탑과 포구, 크레인과 고리, 부표의 신호점, 드럼통 손잡이는 부모의 움직임을 따른다. 금고의 경첩은 실측 높이 0.622m, 뒤쪽 0.40m로 옮겼다. 메시 자체와 충돌 판정은 기존 공간을 유지한다.

재질은 제공된 색상·금속·거칠기·노멀·발광 맵을 모델당 두 장으로 묶은 Drift/Dock URP 셰이더다. 타일 좌표와 팀색·발광 플래그는 두 번째 UV에 저장한다. 일부 반복·대칭 UV와 재질 및 기계 부품 경계의 중복 정점, 내부 맞댐면, 수선·부착점 기준 원점은 유지했다. 드럼통 원거리 메시의 면이 없는 간선 1개는 게임의 삼각형 렌더링에 사용되지 않는다. 겹친 면의 간격, 노멀 방향, 축소 시 떨어진 장식과 영면적 UV는 사본에서 정리했다. 바위 무리는 서로 독립된 돌이며 지면은 게임이 제공한다.

근거리 644,150개, 원거리 201,462개 삼각형은 각 모델을 한 번씩 합산한 값이다. 제작팀 경량본 8개와 새 경량본 28개를 쓴다. 먼 전차, 부표, 통발의 작은 가동부는 본체와 통합한다.

## 재현

원본의 export 폴더와 textures를 사용한다. 제작팀 스크립트는 실행하지 않는다. 기존 Art/Dock 파일을 직접 수정했다면 다시 생성하기 전 별도로 보관한다. 구형 ArtDelivery는 꼭짓점 색 납품용이다. 이번 PBR 모델은 아래 경로로 처리한다.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Dock.py -- IncomingArt --check
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Dock.py -- IncomingArt --rig
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/DockReview.py
python Tools/DockTextures.py IncomingArt --install
./Tools/Run.ps1 EditMode DockHinge
./Tools/Run.ps1 Build DockRelease
```

검사와 검토 시 로컬 blender-asset-qa 스킬이 필요하다. 텍스처 처리에는 Python, NumPy, Pillow가 필요하다. 실행본에 -batchmode -force-d3d11 -jdReview 5 -jdRound "절대경로/QA/ReviewDock"을 전달하면 도감용 72장을 촬영한다. 이후 python Tools/DockAlbum.py로 도감과 리그 ZIP을 생성한다. -jdReview 3은 탐험 전 구간 자동 플레이, 4는 대전 규칙별 확인용이다. 테스트는 개인 저장 기록과 분리된다.
