# 젤리드리프트 미술과 사운드

## 피코

헬멧을 쓴 젤리 정비사 피코는 둥근 벨, 수면을 닮은 두 갈래 볏, 발광 렌즈와 잉크가 담긴 등짐으로 알아볼 수 있다. 잠수하면 꼬리지느러미가 달린 작은 스키퍼로 바뀐다. 팀 색과 렌즈 색은 서로 독립해 있다. 어두운 바이저는 두 팀에 공통으로 사용한다.

* 원본은 `Art/JellyDrift.blend`다. 1 단위가 1m이며 Blender에서 Z가 위, −Y가 정면이다. Unity에서는 Y가 위, +Z가 정면이다. 캐릭터 컨트롤러가 사용하는 높이는 1.62m다. 볏은 해당 높이 위로도 돌출된다.
* Blender의 CHR_Pico_A 컬렉션에서 Crest0~3 중 하나만 보이게 한다. 네 머리 장식과 두 체형, 네 눈 색을 플레이 중에 조립한다. 네 장식을 모두 포함한 원본은 삼각형 15,728개, 잠수 형태는 2,104개다. 장식별 수치는 `Art/MeshCounts.json`에 있다.
* Unity의 `Assets/Player/Pico.cs`가 FBX의 파트별 피벗으로 대기, 이동 속도, 점프, 착지 압축, 발사 반동과 회전, 잠수 전환, 수영, 등반, 피격, 복귀와 승패 동작을 구동한다. 쓰러질 때는 `Splashes.cs`가 파티클을 생성하고 비활성화한 본체는 복귀 직후 제자리에서 커진다. 애니메이션은 런타임 방식이다. FBX에 본과 키프레임 클립은 없다.
* WPN_Coral, Picnic, Prism, Bubble, Rhythm, Fanfare가 여섯 계열이다. 파생 세트 두 종은 기존 형태의 작은 크기와 별도 수치를 쓴다. Seed와 Shower가 보조·특수 도구다.
* Enamel은 꼭짓점 색, Team은 현재 팀의 색, Lens는 설정에 저장하는 눈 색을 사용한다. Coat 셰이더가 색 단계와 테두리 광택을 그린다. Echo는 벽 뒤의 동료 메시만 가려진 깊이에서 그린다.

## 두 경기장과 로비

해빛 부두에는 낮의 노란 신호등과 관람차, 자정 온실에는 조명 아치와 산호꽃이 있다. 각각 56,564개와 78,412개의 장식 삼각형으로 이루어진다. 두 경기장은 같은 36 × 54m 코트와 3갈래 길, 계단과 경사, 팀별 출발선 및 낙사 경계를 쓴다. 충돌과 칠하기가 가능한 표면은 `Court.cs`와 `InkField.Add`에서 메시와 겹치지 않는 UV2를 함께 만든다. 별도 표면을 겹쳐 렌더하지 않는다. 외곽 장식의 FBX에는 충돌과 칠하기가 없다. 로비와 결과에는 별도 원형 승강장이 있다.

## 음향

`Tools/Soundtrack.py`가 직접 작곡한 구간을 파형으로 합성한다. 다섯 Ogg Vorbis 파일은 메뉴 Foam, 대기실 Jetty, 대전 Splash, 마지막 1분 Surge, 결과 Finish 순서로 사용한다. Music.cs가 곡을 전환한다. 11종의 효과음은 Chirps.cs가 생성한다. 발소리, 헤엄 소리와 주변의 발사·충돌 소리는 월드 좌표와 거리 감쇠를 적용한다.

## 다시 만들기

Blender 5.3에서 아래 순서로 만든다. 제작용 스크립트는 새 세션에서 작업해 기존 마스터와 FBX를 다시 내보낸다. 손으로 수정한 마스터가 있다면 다른 파일로 보관하고 실행한다. 플레이에는 이 작업이 필요 없다.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Atelier.py
& $blender -b Art/JellyDrift.blend --python-exit-code 1 -P Tools/MeshReview.py
./Tools/Run.ps1 Models
./Tools/Run.ps1 Icon
```

MeshReview는 제작 PC의 blender-asset-qa 스킬에 포함된 검사기와 검토 화면 생성기를 참조한다. game 프로필로 평면 겹침 허용치 0.00012, 파트 간격 허용치 0.04m를 썼다. 다수의 떨어진 섬을 묶은 경기장·로비 컬렉션은 2.6m를 썼다. 모델 위치와 별개인 소품의 원점과 해수면 아래의 지형은 바닥 높이 경고가 남는다. 자정 온실의 내부에서 서로 맞닿는 면도 비용 절감 후보로 기록돼 있다.

`Workshop.Icon`이 Unity 프리뷰 씬에서 피코를 직접 렌더해 아이콘을 생성한다. 임포트 스케일과 회전은 `Workshop.Models`로 확인할 수 있다. 외부 모델·상용 음원·힉스필드 크레딧을 사용하지 않았다.
