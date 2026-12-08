# Changelog

`ask-cli`의 릴리스 노트. 형식은 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/)를 따르고,
버전은 [유의적 버전](https://semver.org/lang/ko/)을 씁니다.

## [1.3.8] — 2026-12-08

재현으로 확인한 버그 21건을 고쳤습니다. v1.3.7과 병합했습니다.

### Fixed — 위험 명령 가드 우회·오탐

- `rm -rf ~/`, `rm -rf $HOME/`, `rm -rf //` 등 대상 표기 변형과 분리 플래그(`-r -f`)·긴 옵션(`--recursive --force`)이 가드를 빠져나가던 문제를 고쳤습니다.
- `chmod 777 -R /`처럼 플래그 순서가 바뀐 경우, `0777`·`a+rwx` 표기를 잡지 못하던 문제를 고쳤습니다.
- `mke2fs`를 포맷 도구 패턴에 추가하고, 포크 폭탄 탐지를 임의의 함수 이름까지 일반화했습니다.
- 오탐 제거: `dd of=/dev/null` 같은 무해한 스크래치 장치는 더 이상 막지 않고, macOS 디스크(`/dev/disk*`) 리다이렉트는 새로 막습니다.

### Fixed — 보안

- 파싱 불가 URL의 `user:비밀번호@`가 오류 메시지에 그대로 노출되던 문제를 마스킹으로 고쳤습니다.
- `PGPASSWORD`·`MYSQL_PWD`·`*_PASS` 계열 비밀번호 환경변수가 모델이 만든 명령으로 새던 것을 차단했습니다.
- 서버 오류 본문의 제어문자·양방향 제어문자가 터미널에 그대로 통과하던 문제를 고쳤습니다.

### Fixed — 동작

- 토큰 사용량이 float로 오면 0으로 버려지던 문제, Ollama 로컬 주소에 잘못된 힌트가 붙던 문제, LAN 커스텀 엔드포인트에 원격용 30초 타임아웃이 걸리던 문제를 고쳤습니다.
- 채팅 첫 입력이 `/help` 같은 명령이면 API로 전송하지 않고 명령으로 처리합니다. 탭으로 구분한 명령도 인식합니다.
- 세션 목록에서 손상 파일이 슬롯을 먹어 멀쩡한 세션이 사라지던 문제 등 세션·설정 관련 5건을 고쳤습니다.
- README의 메뉴 번호 안내 2곳(5번→6번, 6번→9번)을 실제와 맞췄습니다.

## [1.3.7] — 2026-12-04

v1.3.6 감사에서 나온 High 3건과 NeoOS 연동 보완을 담았습니다.

### Fixed — 리다이렉트에서 POST가 깨지던 문제

- `301`/`302`/`303`에서 두 번째 요청이 `GET`(본문 없음)으로 바뀌고, `307`/`308`은
  `HTTP Error 307`로 재요청조차 하지 않던 문제를 고쳤습니다. 이제 메서드와 본문을 그대로
  다시 보냅니다.
- 키 보호 규칙은 유지합니다: 같은 `host:port`면 `Authorization`을 유지하고, 다른 호스트·포트로
  가거나 `https`→`http`로 내려가면 `Authorization`/`Cookie`를 떼고 따라갑니다.

### Fixed — 위험 명령 가드 우회 (High)

- 정규식 누적 대신 **단어 단위 정규화**로 판정합니다: 따옴표 제거, `sudo`/`env`/`command`/
  `xargs` 같은 래퍼 건너뛰기, `-r -f`와 `-rf` 동일 취급, 후행 슬래시 제거.
- 이제 `-y`에서도 항상 확인을 받는 경우:
  `rm -rf "/"`, `rm -rf '/'`, `rm -rf ~/`, `rm -rf $HOME/`, `rm -r -f /`, `cd / && rm -rf *`,
  `chmod -R 777 /*`, `sudo rm -rf /usr`, `rm -rf /etc`, `rm -rf --no-preserve-root /`,
  최상위 시스템 경로(`/usr`·`/etc`·`/var`·`/bin`·`/sbin`·`/boot`·`/lib`·`/opt`·`/root` 등) 대상 삭제.
- `rm -rf ./build`, `rm -rf /home/user/tmp/x` 같은 특정 폴더 정리는 계속 통과합니다.
- 줄바꿈으로 여러 명령을 담은 명령은 `-y`여도 확인을 받습니다 (경고만 하고 실행하던 문제).

### Changed — 모델 표 (2026-12-04 기준)

- `openai` 기본값 `gpt-6.1-sol` → **`gpt-6.2-sol`** (2026-11-17 GPT-6.2가 6.1을 대체).
- 자동 이전 표:
  | 이전 | 새 모델 |
  | --- | --- |
  | `gpt-5` | `gpt-6.2-sol` |
  | `gpt-5-mini` | `gpt-6.1-terra` |
  | `gpt-5-nano`, `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini` | `gpt-6-luna` |
  | `gemini-2.5-pro` | `gemini-3.8-flash` |
  | `gemini-2.5-flash` | `gemini-3.5-flash-lite` |
  | `gemini-4-argon` | `gemini-4-carbon` |
- README의 대안 표기 정정: `gpt-6.2-astra`(최상위) · `gpt-6.1-terra`(빠름) · `gemini-4-neon`,
  `gemini-4-argon` 삭제, 확인 날짜 2026-12-04로 갱신.
- Gemini `daily_limit: 1000`은 근거 없는 숫자였습니다. Google은 무료 티어 RPD를 공개하지
  않으므로 `None`으로 두고 `--limits`에 "숫자 미공개 — 제공자 콘솔에서 확인"으로 표시합니다.

### Fixed — 게이트웨이 오류 본문

- `extract_error_message`가 `error` 코드보다 `message`/`detail`/`msg`를 먼저 보여 줍니다.
  NeoOS의 `502 {"error":"UPSTREAM_ERROR","upstreamStatus":429,"message":"..."}`에서
  한국어 안내와 업스트림 429가 사라지던 문제가 해결됩니다.
- `upstreamStatus`를 `(UPSTREAM_ERROR, 업스트림 429)`처럼 함께 표시합니다.
- `429`에 `window`/`reset_at`이 있으면 `주간 한도, 12-07 00:00Z 리셋`처럼 표시합니다
  (NeoOS는 `Retry-After`를 보내지 않습니다).
- 서버가 준 오류 텍스트의 제어문자도 출력 전에 제거합니다.

### Added — NeoOS `/api/chat` · OpenRouter

- `neoos` 제공자: `POST /api/chat`에 `{mode, messages}`(+선택 `model`)를 보내고
  `{"reply": "..."}` 응답을 읽습니다. 모델 이름은 비워 둘 수 있고(서버가 고름),
  타임아웃 60초(업스트림 45초 · Vercel 60초), 선택 토큰 `NEOOS_TOKEN`.
- `openrouter` 제공자: `https://openrouter.ai/api/v1/chat/completions`,
  기본 모델 `google/gemma-4-31b-it:free`(무료 모델 하루 50회).
- 설정 마법사 10/11번, `/model neoos` 전환, 키 없이도 동작하는 제공자 목록 정리.

### Fixed — 그 밖

- 채팅 답변 출력의 ANSI/터미널 제어문자(CSI·OSC) 제거 — 화면 덮어쓰기, OSC 52 클립보드
  쓰기를 막습니다. 줄바꿈·탭은 유지합니다.
- 스킴이 빠진 엔드포인트 오류 메시지에 `?key=sk-...`가 찍히던 문제 수정 (`redact_url` 적용).
- 실패한 턴의 사용자 메시지가 세션에 남지 않던 문제 수정 — 다음 메시지에서 문맥이 사라지지
  않습니다 (사용자가 취소한 요청은 제외).
- Claude 기본 타임아웃 30초 → 90초 (`claude-fable-5-2`는 thinking이 항상 켜져 있음).
  `config.json`의 `timeout`이 여전히 우선합니다.
- `install.sh`가 `awk` 없이 체크섬을 읽습니다 (bash 내장 `read` + 파라미터 확장,
  `sha256sum`/`shasum` 출력도 셸로 자름). 읽지 못하면 명확한 오류로 멈춥니다.

### Added — 자동 회귀 테스트

- `tests/mock_server.py`: 표준 라이브러리만 쓰는 모의 OpenAI 호환/NeoOS 서버.
- `tests/test_ask_cli.py`: 24개 회귀 테스트 — 리다이렉트 5종, 위험 명령 우회 24건/정상 9건,
  오류 본문 3형태, 429 리셋 표시, NeoOS `reply`/`mode`, ANSI 제거, 실패 턴 세션 보존,
  모델 이전, `awk` 없는 설치.
- 실행: `python3 -m unittest discover -s tests -v`

## [1.3.6] — 2026-12-02

버그·보안 수정 27건. 자세한 내용은 README의 "변경 내역"을 참고하세요.

## [1.3.5] — 2026-12-02

버그·보안 수정 20건.

## [1.3.4] — 2026-11-29

content-parts 응답을 텍스트로 합치고, `/model` 전환에서도 `ASK_API_KEY` 폴백을 유지.

## [1.3.3] — 2026-11-29

제공자 기본 모델 폴백, 커스텀 엔드포인트 보존, 설정 마법사 유지 항목 수정.

## [1.3.2] — 2026-11-21

`neo-1-plus` 제공자 추가 (2회차 파인튜닝, 로컬 Ollama).

## [1.3.1] — 2026-11-20

`neo-1` 제공자 추가 (직접 파인튜닝, 로컬 Ollama).

## [1.3.0] — 2026-11-15

`claude` 제공자(`claude-fable-5-2`) 추가, 모델 라인업 재확인.

## [1.2.0] — 2026-11-14

`ask chat` 대화형 채팅 · 세션 저장 · `--limits` 사용량 게이지 · 로컬 Ollama 우선 지원.
