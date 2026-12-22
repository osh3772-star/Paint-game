# 런처

바탕화면의 **JellyDrift** 바로가기나 `JellyDriftLauncher.exe`를 켠다.

- **게임 시작** (또는 Enter): `Builds/Windows`의 게임을 켜고 런처는 닫힌다.
- **친구용 압축 만들기**: 런처와 게임을 묶어 `Builds/JellyDrift_날짜.zip`을 만든다. 친구는 압축을 풀고 `JellyDriftLauncher.exe`를 켜면 된다. 온라인은 모두 같은 빌드여야 접속된다.
- **폴더 열기**: 게임 폴더를 연다.

런처를 고친 뒤에는 `powershell -ExecutionPolicy Bypass -File Tools/Launcher/build.ps1`로 다시 만든다. 게임만 새로 빌드했다면 런처는 다시 만들 필요가 없다.
