# RIPTIDE · Final Stage

**99초 동안 게임 한 편을 완주하는 메가드라이브 음악 데모**

A 4 MiB Mega Drive / Genesis music demo with twelve scenes, an original score and a proper ending.

[**ROM 바로 받기**](https://github.com/nonunsaram/riptide-md/releases/download/v1.0.0/FinalStage.bin) · [릴리스와 체크섬](https://github.com/nonunsaram/riptide-md/releases/tag/v1.0.0) · [제작기](docs/making-of.md) · [소스 빌드](docs/build.md) · [음악 해설](music/README.md)

![실제 ROM에서 녹화한 바다, 커브 길, 터널, 보스전과 지구 장면](docs/riptide.gif)

> 1994년의 개발자가 자신이 가진 기술을 전부 동원해서 미래의 게임을 보여주려 한다면, 그 카트리지에는 무엇이 들어갔을까?

네 명이 섬을 지나 용암 지대에서 보스를 만납니다. 보스 이름은 PREDICTOR. 탑승자는 얀 르쿤입니다. 로봇은 잠깐 생각하고 **WORLD MODEL NOT FOUND**라고 판정합니다. 맞는 예측이었는지는 끝까지 보시면 됩니다.

## 지금 확인해 보기

1. 위 링크나 [저장소 안의 같은 ROM](release/FinalStage.bin)에서 `FinalStage.bin`을 받습니다. 파일 크기는 정확히 4,194,304바이트입니다.
2. 메가드라이브 / Genesis 에뮬레이터에서 ROM을 엽니다. RetroArch에서는 Genesis Plus GX 코어를 선택하고 콘텐츠 불러오기로 파일을 여세요. 지역을 수동 지정할 때는 **NTSC / USA**를 권장합니다.
3. 첫 감상은 버튼을 누르지 않고 그대로 두세요. 보스전까지 악보에 맞춰 자동으로 진행됩니다. 엔딩은 멈춘 채 기다립니다.

| 메가드라이브 패드 | 동작 |
|---|---|
| START | 엔딩에서 처음부터 다시 시작 |
| B | 배경 감상 모드. 누를 때마다 다음 장면을 선택하고 12번째 다음에 자동 모드로 복귀 |
| C | 주인공 네 명 숨기기 / 다시 표시 |

**한 번 더 보신다면** 16초쯤 C를 눌러 보세요. 꽃과 기둥이 커브를 따라 지나가는 게 또렷하게 보입니다. B로 장면을 고정해도 음악은 원래 순서대로 진행됩니다. 터널과 보스전, 변신 구간에는 빠른 화면 이동과 밝기 변화가 있습니다.

Genesis Plus GX와 BlastEm에서 자동 진행, 엔딩 무음, 재시작과 버튼 동작을 확인했습니다. 실기와 PAL 환경은 미검증입니다. 전용 플레이어, 외부 음원, 원작 게임 파일은 필요 없습니다.

## 화면 밖에서 일어나는 일

[![해설판 예시. 중앙은 ROM 출력, 왼쪽은 열 개의 음원 파형, 오른쪽은 두 배경과 스프라이트, 색상 메모리](docs/scope.png)](docs/scope.png)

가운데 320×224픽셀이 메가드라이브의 출력입니다. 좌우 계기판과 아래 한국어 해설은 PC에서 같은 프레임에 맞춰 합성했습니다. ROM을 열면 가운데의 본편만 나옵니다.

| 시간 | 눈여겨볼 곳 |
|---|---|
| 00:16 | 도로 104줄을 제각기 옆으로 밀어 커브를 만듭니다. 기둥의 발밑과 꽃도 같은 좌표 데이터를 읽습니다. |
| 00:52 | 두 배경을 서로 다른 위상으로 비틉니다. 2초가 지나면 터널은 사라집니다. |
| 00:54 | 보스가 들어오면 한 줄의 스프라이트 예산 320픽셀 중 최대 312픽셀을 씁니다. 투명한 가장자리도 비용이 듭니다. |
| 01:04 | FM 1번과 5번이 기타 솔로를 주고받습니다. 짧은 속주 구간에서는 초당 약 24음이 지나갑니다. |
| 01:12 | 보석과 배경의 회전을 한 프레임씩 번갈아 갱신합니다. |
| 01:18 | 지구를 두 개의 메모리 영역에 번갈아 그리며 바다와 대륙, 구름의 색을 돌려놓습니다. |

[그림과 음악을 4 MiB에 넣은 방법](docs/making-of.md) · [계기판을 만든 방법과 검증 결과](docs/scope.md) · [ROM 재현 절차](docs/build.md)

## Quick start in English

Download [FinalStage.bin](https://github.com/nonunsaram/riptide-md/releases/download/v1.0.0/FinalStage.bin), open it in an NTSC Mega Drive / Genesis emulator, and let it run for 99 seconds. START replays after the ending. B steps through scenes and C toggles the four flyers. Fast motion and flashes occur. Tested with Genesis Plus GX and BlastEm. The side monitors in the second image are an offline analysis of the same frames. For a reference build on Windows x64 with Python 3.12 and Git, run `python bootstrap.py` and then `python build.py`. Compare the result with [SHA256SUMS.txt](release/SHA256SUMS.txt).

## 제작과 출처

nonunsaram이 콘셉트, 음악 취향, 장면 연출과 수정 방향을 정하고 OpenAI Codex와 대화하며 만들었습니다. Codex는 코드, 도트 생성기, 작곡과 음색 설계, 빌드와 에뮬레이터 검증을 맡았습니다. [제작 크레딧과 참고 자료](CREDITS.md)에 캐릭터 출처, 패러디 및 도구 정보를 기록했습니다.

비공식 팬 데모입니다. SEGA, 등장 인물 본인이나 각 브랜드의 공식 제작물과 무관합니다.
