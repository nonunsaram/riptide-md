# 같은 ROM을 직접 만들기

[첫 화면으로](../README.md) · [제작기](making-of.md) · [해설판 만들기](scope.md)

**실행만 하려면** [FinalStage.bin](../release/FinalStage.bin)을 메가드라이브 에뮬레이터에 넣으면 됩니다. 아래 절차는 소스부터 빌드하거나 측정값을 다시 확인할 때 사용합니다.

## Windows x64 기준 빌드

64비트 Python 3.12와 Git이 있는 Windows에서 PowerShell을 엽니다. 빌드 도구를 받으려면 첫 실행에 인터넷 연결이 필요합니다.

```powershell
git clone --branch v1.0.0 https://github.com/nonunsaram/riptide-md.git
Set-Location riptide-md
python bootstrap.py
python build.py
Get-FileHash release/FinalStage.bin -Algorithm SHA256
```

기준 ROM의 SHA-256은 다음과 같습니다.

```text
66be39aa10dbdac31e74f354494511912b2b4755ea6a7f7d4978d523f53dbc85
```

`bootstrap.py`가 [SGDK의 지정 커밋](https://github.com/Stephane-D/SGDK/tree/d63c5bd24088bf4ef0cdb8ff371e0399ad6023fb)에서 bin과 lib를 받아 `tools/sgdk`에 둡니다. [버전을 고정한 Python 패키지](../requirements.txt)는 `tools/pydeps`에만 설치합니다. ROM을 만들 때 에뮬레이터나 FFmpeg는 필요 없습니다.

`build.py`가 생성한 악보는 `music/score.h`, 타일과 패턴, 스프라이트, 음원 데이터는 `build`, 실행할 ROM은 `release/FinalStage.bin`에 놓입니다. 같은 이름의 기존 출력은 덮어씁니다. 수정 전후 크기와 해시를 비교하려면 `git diff --stat`과 `Get-FileHash`를 사용하세요.

## 직접 해 볼 실험

- [art/road.py](../art/road.py)의 `course`에서 첫 번째 사인파의 진폭을 줄이고 빌드해 보세요. 16초에 커브가 완만해집니다. 길가의 기둥도 따라옵니다.
- [music/compose.py](../music/compose.py)에서 마지막 두 마디의 음을 바꿔 보세요. 악기의 음색은 [music/voices.py](../music/voices.py)에서 찾을 수 있습니다.
- `python build.py --studies`로 빌드하면 `build/studies`에 한 장면씩 고정한 테스트용 ROM도 생깁니다. 음악은 원래의 시간대로 전진합니다.

## 검증과 PC 플레이어

기준 ROM을 빌드한 뒤 저장소 루트에서 실행합니다.

```powershell
python tools/emu/restore.py
python tools/checkroad.py
python tools/check.py
```

- `restore.py`는 [Libretro Windows x64 빌드](https://buildbot.libretro.com/nightly/windows/x86_64/latest/)를 받습니다. 이미 같은 파일이 있으면 재사용합니다. [고정한 SHA-256](../tools/emu/capture.py)과 일치할 때만 설치됩니다. 배포처의 nightly가 바뀌면 이 단계가 중단될 수 있습니다. 보관 중인 같은 버전의 공식 ZIP을 `tools/emu`에 두고 다시 실행할 수 있습니다. 저장 상태의 배치가 달라질 수 있어 코어 해시를 바꾼 것만으로 해설판을 재현할 수는 없습니다.
- `checkroad.py`는 Genesis Plus GX의 도로 466프레임과 원근 계산 결과를 대조합니다.
- `check.py`는 두 코어에서 각각 6,250프레임과 별도의 입력 실험 720프레임을 확인합니다. ROM 해시, 해상도, 연속 중복 화면, 오디오 클리핑, 엔딩 무음, START 재시작과 B/C 입력을 검사합니다. 결과는 [검증 기록](verification)에 있습니다.
- PC에서 직접 재생하려면 `python bootstrap.py --player`로 pygame-ce를 추가하고 `.\Play.cmd`를 실행하세요. Enter가 START이며 B, C는 같은 이름의 버튼입니다. Esc로 닫습니다.
- FFmpeg가 PATH에 있다면 `python tools/record.py`로 1280×896 도트 영상과 `captures/master/audio.wav`를 만들 수 있습니다. [해설판](scope.md)은 별도 절차를 사용합니다.

다른 에뮬레이터에서 이상을 발견하면 코어와 버전, 지역 설정, 문제가 생긴 시각이나 프레임, ROM의 SHA-256을 함께 남겨 주세요.
