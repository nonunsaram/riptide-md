# 제작과 출처

## RIPTIDE · Final Stage

- **nonunsaram** — 콘셉트, 연출 방향, 청감과 플레이백 검토, 반복 수정 및 최종 선택
- **OpenAI Codex** — 68000 · Z80 구현, 픽셀 그래픽 생성 코드, 작곡과 음색 설계, 에뮬레이터 검증 및 해설 영상 제작
- [한국 AI 캐릭터 시트](https://github.com/nonunsaram/ai-chan-sheets-kr/tree/414d2538895559a8115a303a0ce03f4176ad9480)의 지피쨩, 제미나이쨩, 클로드쨩, 그록쨩을 참고해 24×24픽셀 동작을 그렸습니다. 원작 캐릭터, 커뮤니티 자료, 이름과 상표의 출처 및 권리 범위는 [원 저장소의 기록](https://github.com/nonunsaram/ai-chan-sheets-kr/blob/main/CREDITS.md)을 참조하세요.
- 얀 르쿤의 모습은 제작자가 제공한 사진을 바탕으로 픽셀 캐리커처로 그렸습니다. PREDICTOR와 사건, 화면에 나오는 판정 문구는 모두 창작한 풍자입니다. 조종석이 분리된 후 빈 기체가 부서집니다. 원본 사진은 포함하지 않았습니다.
- FM 악보와 PCM 샘플은 이 프로젝트에서 만들었습니다. 다른 게임의 ROM, 음악 파일, 드럼 샘플은 포함하지 않습니다.

## 개발 도구

- [SGDK](https://github.com/Stephane-D/SGDK/tree/d63c5bd24088bf4ef0cdb8ff371e0399ad6023fb)의 68000용 GCC, 링커 스크립트와 libgcc를 사용했습니다. [SGDK 라이선스](licenses/license.txt)와 [GCC Runtime Library Exception](licenses/COPYING.RUNTIME)을 함께 기록합니다.
- 검증에는 [Genesis Plus GX](https://github.com/libretro/Genesis-Plus-GX)와 [BlastEm](https://github.com/libretro/blastem)을 사용했습니다. 에뮬레이터와 도구 실행 파일은 이 저장소에서 배포하지 않습니다.
- 제작에는 [NumPy](https://numpy.org/), [Pillow](https://python-pillow.org/), [FFmpeg](https://ffmpeg.org/), PC 플레이어에는 [pygame-ce](https://pyga.me/)를 사용했습니다.
- 구현 참고 자료는 [Plutiedev의 Z80 초기화와 버스 제어](https://www.plutiedev.com/using-the-z80), [YM2612 DAC 레지스터 자료](https://www.plutiedev.com/ym2612-operations)입니다.

이 프로젝트는 비공식 팬 데모입니다. 소스와 ROM을 공개하며, 참조 저장소나 도구의 라이선스가 이 프로젝트 전체에 적용된다고 표방하지 않습니다.
