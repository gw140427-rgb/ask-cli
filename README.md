# ⚡ ask-cli

> **The Zero-Dependency Terminal AI Copilot**  
> 터미널에서 한국어로 묻고, 바로 실행하는 가장 가벼운 AI 도구.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version: 1.4.0](https://img.shields.io/badge/version-1.4.0-blue.svg)](#)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-brightgreen.svg)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-success.svg)](#)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Termux%20%7C%20macOS%20%7C%20WSL-orange.svg)](#)

---

## 📸 미리보기

**① 한 번 묻고 바로 실행**

```bash
$ ask -e "도커 안 쓰는 컨테이너랑 이미지 싹 청소해줘"

╭───────────────────────────────────────────────────╮
│ 질문: 도커 안 쓰는 컨테이너랑 이미지 싹 청소해줘
╰───────────────────────────────────────────────────╯
  ▶ 명령어: docker system prune -a --volumes
  ℹ️  설명: 중지된 모든 컨테이너와 미사용 이미지, 볼륨을 완전히 삭제합니다.

  [옵션 상세 해설]
    • system prune: 미사용 도커 리소스 일괄 정리
    • -a (--all): 태그 없는 이미지뿐 아니라 모든 미사용 이미지 포함
    • --volumes: 컨테이너와 연결되지 않은 미사용 볼륨까지 삭제

🚀 바로 실행할까요? [y/N]: y
```

**② 대화형 채팅 (v1.2 신기능)**

```bash
$ ask chat
╭ ask chat ─ ollama · qwen3.5:9b
╰  /help 도움말 · /limits 사용량 · /exit 종료

ask› 방금 만든 스크립트에 실행 권한 주는 명령어 뭐야?
  chmod +x 파일이름.sh  ← 이 한 줄이면 됩니다.
  · 214 tokens

ask› /limits
──────────────────────────────────────────────────────
 ⚡ ask-cli 사용량 · 2026-11-14 (토)
──────────────────────────────────────────────────────
  제공자   ollama · qwen3.5:9b
  오늘 요청 4회  (성공 4 / 실패 0)
  한도     무제한 (로컬 모델) — 내 기기에서 돌아갑니다
  토큰     입력 2,410 / 출력 380  (API 보고값)
──────────────────────────────────────────────────────
```

**③ 실시간 웹 검색 (v1.4 신기능)**

```bash
$ ask -w "최신 리눅스 커널 버전이 뭐야?"
  🌐 웹 검색: 최신 리눅스 커널 버전
  📄 페이지 열기: https://ko.wikipedia.org/wiki/리눅스_커널

2026년 12월 기준 최신 안정판은 6.18 계열입니다. …
  · 도구 2회

$ ask -q 리눅스 커널          # 모델 없이 검색 결과만 (키 불필요)
```

---

## ✨ 왜 `ask` 인가요?

- 🪶 **의존성 0개 (Zero Dependencies):** 외부 라이브러리(`pip`) 없이 파이썬 기본 모듈만으로 동작합니다.
- 🏠 **로컬 우선 (Local-First):** `ollama`만 있으면 API 키도, 요금도, 한도도 없습니다. 폰에서도 돕니다.
- 📱 **안드로이드 Termux 공식 지원:** 설치 스크립트가 Termux의 `$PREFIX/bin`에 바로 넣습니다.
- 💬 **대화형 채팅 (`ask chat`):** 여러 턴으로 이어 묻고, 세션은 `~/.config/ask/sessions/`에 저장됩니다.
- 🌐 **실시간 웹 검색·툴 실행 (`ask -w`):** 모델이 필요하면 직접 검색하고 페이지를 읽습니다. 검색 API 키·카드 없이 무료로.
- 🎄 **크리스마스 이스터에그:** `ask --christmas` — 12월엔 채팅 배너에 D-day가 같이 뜹니다.
- 📊 **사용량·한도 게이지 (`--limits`):** 오늘 몇 번 불렀는지, 토큰은 얼마나 썼는지 한눈에.
- 🧠 **2026 현역 모델 기본값:** 폐기된 모델이 걸려 있으면 새 기본값으로 자동 갱신합니다.
- ⚡️ **빠른 응답:** Groq, Gemini 무료 티어에서 1초 안쪽 응답.
- 🔍 **옵션 상세 해설 (`-e`) · 클립보드 복사 (`-k`) · 확인 후 실행 (`[y/N]`)** 은 그대로.

---

## 🚀 빠른 시작 (1초 설치)

```bash
curl -fsSL https://raw.githubusercontent.com/gw140427-rgb/ask-cli/main/install.sh | bash
```

### 최초 설정

```bash
ask --config
```

```
1) Groq       — 초고속·무료 티어 (openai/gpt-oss-120b)  추천
2) Gemini     — 구글 무료 티어 (gemini-4-hydrogen)
3) OpenAI     — 유료 (gpt-6.2-sol)
4) Claude     — 유료 (claude-fable-5-2)
5) DeepSeek   — 유료·저렴 (deepseek-flash)
6) Ollama     — 로컬 모델, API 키 불필요 (qwen3.5:9b)  로컬 우선
7) Neo-1      — 내 모델 (로컬 Ollama)
8) Neo-1 Plus — 내 모델 2회차 (로컬 Ollama)
9) 사용자 지정 — OpenAI 호환 엔드포인트 직접 입력
10) NeoOS     — 내 서버 /api/chat (무료, 토큰 선택)
11) OpenRouter — 무료 모델 하루 50회
```

> **꿀팁:** [Groq](https://console.groq.com/keys) 무료 키나 Gemini 무료 키로 시작하고, 기기에서 돌릴 수 있으면 6번 Ollama를 고르세요. 한도·요금이 아예 없습니다.

### 설정 파일

`~/.config/ask/config.json` (권한 `600`) — 마법사 없이 직접 고쳐도 됩니다.

```json
{
  "provider": "ollama",
  "model": "qwen3.5:9b",
  "endpoint": "http://localhost:11434/v1/chat/completions",
  "api_key": "",
  "keys": { "groq": "gsk_...", "gemini": "AIza..." },
  "timeout": 180,
  "daily_limit": 1000
}
```

| 키 | 뜻 |
| --- | --- |
| `keys` | 제공자별 API 키. `/model` 로 제공자를 바꿔도 키가 유지됩니다 |
| `timeout` | 요청 제한 시간(초). `config.json`에 넣으면 최우선. 기본 30초, Claude 90초, NeoOS 60초, 로컬 Ollama 180초 |
| `daily_limit` | `--limits` 게이지의 **참고** 하루 한도 (실제 제공자 정책과 다를 수 있음) |
| `temperature` | 직접 넣을 때만 전송합니다 (추론 모델은 이 값을 거부하는 경우가 있음) |
| `extra` | 엔드포인트별 추가 파라미터를 직접 넣을 때 |
| `web_tools` | `true` 면 채팅을 켜자마자 웹 검색·툴 실행 모드로 시작합니다 (`/web on` 이 저장) |

환경변수도 됩니다.

```bash
export ASK_API_KEY="gsk_..."        # 기본 제공자(Groq) 전용 이름입니다. 다른 제공자의 키가 엉뚱한 API로 새지 않게, 다른 제공자는 아래 제공자별 이름을 쓰세요
# export GROQ_API_KEY=... / GEMINI_API_KEY=... / OPENAI_API_KEY=... / ANTHROPIC_API_KEY=... / DEEPSEEK_API_KEY=... / OPENROUTER_API_KEY=...
export NEOOS_TOKEN="..."            # 선택: NeoOS 로그인 토큰 (없으면 익명 10분에 30회)
export ASK_HOME="$HOME/.config/ask" # 설정 폴더를 옮길 때 (기본값 그대로면 불필요)
```

---

## 🔒 보안

- **https 전용**: `http://` 엔드포인트는 `localhost`·`127.0.0.1`·`::1`·사설 LAN 대역에만 허용합니다. 원격 호스트로 평문 전송하면 중간 경로에 키가 그대로 노출되기 때문에 요청 전에 거부합니다.
- **리다이렉트에서 키 보호**: 리다이렉트가 다른 호스트·포트로 가거나 `https` → `http`로 내려가면 `Authorization` 헤더를 떼고 따라갑니다. 같은 출처면 `POST` 본문까지 그대로 다시 보내므로 `http→https`·버전 경로·후행 슬래시 리다이렉트에서도 요청이 깨지지 않습니다.
- **위험한 명령은 `-y`여도 확인**: 따옴표, `sudo`/`env` 같은 래퍼, `-r -f` 분리 플래그, 후행 슬래시, `cd / && rm -rf *`, 최상위 시스템 경로(`/usr`·`/etc`·`/var`…)를 단어 단위로 정규화해 판정합니다. 줄바꿈으로 여러 명령을 담은 경우도 `-y`로 무확인 실행되지 않습니다.
- **답변의 제어문자 제거**: 채팅 답변은 출력 전에 ANSI/OSC 시퀀스를 걷어냅니다(화면 덮어쓰기·OSC 52 클립보드 쓰기 방지).
- **키는 화면에 남지 않음**: `ask --config`의 API 키 입력은 `getpass`로 에코 없이 받습니다(파이프 입력이면 일반 입력으로 대체). `config.json`은 0600, `sessions/`는 0700.
- **명령 실행 시 키 격리**: 모델이 만든 명령을 실행할 때 `*_API_KEY`·`ASK_API_KEY` 같은 키 환경변수를 빼고 넘깁니다. 명령이 `env`를 찍어도 키가 나오지 않습니다.

---

## 🧠 2026 기본 모델 (2026-12-11 확인)

| 제공자 | 기본 모델 | 무료 | 메모 |
| --- | --- | --- | --- |
| `ollama` | `qwen3.5:9b` | 로컬·무제한 | 키 불필요. `qwen3.5:2b`/`0.8b`는 폰에서 더 가볍습니다 |
| `neo-1` | `neo-1` | 로컬·무제한 | 직접 학습한 내 모델 (EXAONE 4.0 1.2B LoRA). 로컬 Ollama에 `neo-1`로 등록해 두면 됨 |
| `neo-1-plus` | `neo-1-plus` | 로컬·무제한 | 2회차 파인튜닝 (kullm-v2 12,000 + abstain). `ollama create neo-1-plus` |
| `gemini` | `gemini-4-hydrogen` | 무료 티어 | 2026-11-12 공개. 대안 `gemini-4-carbon`, `gemini-4-neon`. 무료 한도 숫자는 미공개 — AI Studio 프로젝트 화면에서 확인 |
| `groq` | `openai/gpt-oss-120b` | 무료 티어 (1,000 RPD) | 대안 `openai/gpt-oss-20b`(더 빠름), `qwen/qwen3.8-27b` |
| `openai` | `gpt-6.2-sol` | 유료 | 2026-11-17 공개. 대안 `gpt-6.2-astra`(최상위), `gpt-6.1-terra`(빠름), `gpt-6-luna`(저렴) |
| `deepseek` | `deepseek-flash` | 유료 | thinking은 기본 OFF로 요청합니다(구 `deepseek-chat`과 같은 지연) |
| `claude` | `claude-fable-5-2` | 유료 | 2026-11-09 공개. Anthropic의 OpenAI 호환 엔드포인트. 타임아웃 기본 90초 |
| `neoos` | 서버가 고름 | 무료 (주간 40회) | 내 서버 `POST /api/chat`. 토큰 없이 익명(10분 30회), `NEOOS_TOKEN`을 넣으면 주간 40회 |
| `openrouter` | `google/gemma-4-31b-it:free` | 무료 모델 하루 50회 | `OPENROUTER_API_KEY` 필요 |

**폐기된 모델은 자동으로 바뀝니다.** v1.1.1 이하 설정에 남아 있던 값은 첫 실행 때 새 기본값으로 갱신되고 한 줄로 알려줍니다. 날짜가 붙은 스냅샷(`gpt-5-2025-08-07` 등)도 원래 모델과 같이 이전합니다.

| 폐기된 모델 | 상태 | 대체 |
| --- | --- | --- |
| `gpt-5`, `gpt-5-pro` | 2026-12-11 종료 | `gpt-6.2-sol` |
| `gpt-5-mini` | 2026-12-11 종료 | `gpt-6.1-terra` |
| `gpt-5-nano` | 2026-12-11 종료 | `gpt-6-luna` |
| `o3`, `o3-pro` | 2026-12-11 종료 | `gpt-6.2-sol` |
| `o3-mini`, `o1`, `o1-mini`, `o4-mini` | 구세대 o-시리즈 | `gpt-6-luna` / `gpt-6.2-sol` |
| `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini` | 2027-01-14 종료 예정 | `gpt-6-luna` |
| `gemini-2.5-pro` | 2026-12-01부터 3.8-flash로 라우팅 | `gemini-3.8-flash` |
| `gemini-2.5-flash` | 2026-12-01부터 3.5-flash-lite로 라우팅 | `gemini-3.5-flash-lite` |
| `gemini-4-argon` | 2026-12-15 폐기 | `gemini-4-carbon` |
| `llama-3.3-70b-versatile` | 2026-08-16 종료 | `openai/gpt-oss-120b` |
| `deepseek-chat` / `deepseek-reasoner` | 2026-07-24 종료 (400 Model Not Exist) | `deepseek-flash` |
| `llama3.2` (Ollama) | 구세대 | `qwen3.5:9b` |

---

## 💡 사용법

### 1. 단발 질문 (명령어 모드)

```bash
ask "8080 포트 쓰고 있는 프로세스 찾아서 죽여줘"
ask "현재 폴더에서 가장 큰 용량 차지하는 파일 상위 5개"
ask -e "tar.gz 압축 풀기"     # 옵션 상세 해설
ask -k "깃 이전 커밋으로 강제 되돌리기"   # 클립보드 복사
ask -d "현재 IP 주소 확인"    # 명령어만 출력 (스크립트 연동)
ask -y "nginx 서비스 재시작해줘"         # 확인 없이 실행
```

### 2. 대화형 채팅 (`ask chat` / `ask -c`)

```bash
ask chat              # 대화 시작
ask -c                # 같은 뜻 (구 -c 는 --config 로 옮겼습니다)
ask -c "첫 질문"       # 첫 질문을 바로 던지고 대화로 진입
ask "chat 로그가 뭐야" # 'chat' 뒤에 말이 붙으면 채팅이 아니라 일반 질문입니다
```

| 명령 | 하는 일 |
| --- | --- |
| `/new` | 새 세션 시작 (지금 대화는 저장됨) |
| `/history` | 최근 저장된 세션 10개 |
| `/limits` | 오늘 사용량·한도 게이지 |
| `/web [on\|off]` | 웹 검색·툴 실행 모드 켜기/끄기 |
| `/search 질문` | 모델 없이 바로 웹 검색 (무료·키 불필요) |
| `/fetch 주소` | 공개 페이지 본문 읽기 |
| `/christmas` | 🎄 크리스마스 이스터에그 |
| `/model` | 현재 모델과 제공자별 기본값 보기 |
| `/model ollama` | 제공자 전환 (키가 없으면 로컬로) |
| `/model gpt-6-luna` | 모델만 교체 |
| `/help` | 명령 목록 |
| `/exit` `/quit` | 종료 (Ctrl+C / Ctrl+D 도 됨) |

- 세션은 `~/.config/ask/sessions/<id>.json`에 턴마다 저장되고, 최근 50개만 남깁니다.
- 대화 오류(키 오류·한도 초과·타임아웃)는 채팅을 끝내지 않고 **한 줄로 알려주고 계속**됩니다.
- 문맥은 최근 24개 메시지만 모델로 보냅니다(토큰·지연 절약).

### 3. 웹 검색 · 툴 실행 모드 (`ask -w`)

모델이 필요할 때 **직접 검색하고 페이지를 읽은 뒤** 답합니다. 검색 API 키도, 카드도 필요 없습니다.

```bash
ask -w "지금 최신 리눅스 커널 버전이 뭐야?"
ask -w "NeoVM 최신 릴리즈 노트 요약해줘"
ask -q 리눅스 커널 6.18          # 모델 없이 검색 결과만 (가장 빠르고 무료)
```

- 툴 2가지: `web_search`(DuckDuckGo Instant Answer·HTML + Wikipedia API, 키 불필요) · `fetch_url`(공개 페이지 본문을 텍스트로)
- 모델은 `{"tool": "web_search", "args": {"query": "..."}}` 같은 JSON 한 줄로 툴을 요청하고, ask가 실행해 결과를 다시 모델에 넣습니다. 제공자별 tool-calling 스키마를 쓰지 않으므로 OpenAI 호환 엔드포인트·무료 티어·로컬 Ollama에서 그대로 동작합니다.
- 한 질문당 도구 3라운드·6회까지. 모델이 계속 툴만 부르면 `도구 호출 한도`로 멈추고 그 사실을 밝힙니다.
- **무료**: 검색·페이지 읽기는 키가 필요 없고, 모델은 지금 쓰는 무료 제공자(Groq·Gemini 무료 티어, NeoOS 주 40회, 로컬 Ollama)를 그대로 씁니다.
- **안전**: `fetch_url`은 공개 http/https 주소만 엽니다 — localhost·`192.168.x.x`·`169.254.169.254`(클라우드 메타데이터)는 DNS 해석 결과까지 검사해 거부하고, 리다이렉트도 홉마다 검사합니다. 가져온 본문은 “신뢰할 수 없는 데이터”로 표시해 모델에 넣고, 터미널 제어문자는 지웁니다.
- 채팅에서: `/web on`(다음 실행에도 유지) · `/search 질문` · `/fetch 주소` · `/web` 상태 보기.

### 🎄 크리스마스 이스터에그

```bash
ask --christmas     # 또는 ask xmas, 채팅에서 /christmas
```

- 12월 1~26일에는 채팅 배너에 `🎄 크리스마스까지 D-n`이 뜨고, `/christmas`로 트리와 눈을 볼 수 있습니다.
- 파이프·`NO_COLOR`·`ASK_NO_ANIM` 환경에서는 애니메이션 없이 한 장으로 출력합니다.

### 4. 사용량·한도 보기

```bash
ask --limits      # 또는 ask -l, 채팅 안에서는 /limits
```

- `~/.config/ask/usage.json`에 날짜별로 요청 수·성공/실패·토큰을 쌓습니다(최근 180일).
- API가 `usage`를 주면 그 값을, 없으면 글자 수로 추정해 `(추정치)`로 표시합니다.
- `ollama`는 **무제한 (로컬 모델)** 로 나오고, 오늘 로컬 호출 수는 그대로 집계됩니다.

### 5. 로컬 모델 (Ollama)

```bash
# 1) Ollama 설치: https://ollama.com/download  (Termux 는 pkg install ollama 후 ollama serve)
ollama pull qwen3.5:9b
ollama serve

# 2) ask 를 로컬로 전환
ask --config      # 6번 선택
# 또는 채팅에서: /model ollama
```

- 엔드포인트 기본: `http://localhost:11434/v1/chat/completions`
- 다른 기기·다른 포트에서 돌리면 `ask --config` → 9번(사용자 지정)에서 URL을 넣으세요.
- 로컬은 타임아웃이 180초로 넉넉합니다 (`config.json`의 `timeout`으로 조정).

### 6. 내 서버(NeoOS) · OpenRouter

```bash
ask --config          # 10번 NeoOS 또는 11번 OpenRouter
# 또는 채팅에서: /model neoos
```

- `neoos`는 `POST https://neoos-2.vercel.app/api/chat` 에 `{mode: "ask", messages: [...]}`를 보내고 `{"reply": "..."}` 응답을 읽습니다. 서버가 업스트림 모델을 고르므로 모델 이름은 비워 둘 수 있습니다.
- 응답 대기는 60초입니다(업스트림 45초 + Vercel 60초 한도). 무료 플랜은 `mode: "ask"`만 — `code` 모드는 403입니다.
- 주간 한도(40회)를 넘으면 `주간 한도, 12-07 00:00Z 리셋`처럼 알려줍니다. 토큰 없이도 익명(10분 30회)으로 동작합니다.
- `openrouter`는 무료 모델 하루 50회(`google/gemma-4-31b-it:free`)입니다. 두 제공자 모두 유료 모델을 지정하면 그 제공자의 한도·요금이 적용됩니다.

---

## 🆕 변경 내역

### v1.4.0 — 웹 검색·툴 실행 + 🎄 (2026-12-13)
- **`ask -w`**: 모델이 스스로 검색·페이지 읽기 — 툴 2종(`web_search`, `fetch_url`), 둘 다 키 불필요. `ask -q`는 모델 없이 검색만
- 채팅 `/web on|off`·`/search`·`/fetch`·`/web`, 툴 실행은 `🌐 웹 검색:`·`📄 페이지 열기:` 한 줄로 표시
- 안전: `fetch_url`은 공개 주소만(localhost·LAN·메타데이터 거부, 리다이렉트 홉마다 검사), 웹 본문은 신뢰 불가 데이터로 취급
- 🎄 `ask --christmas`·`/christmas`: 트리·눈·D-day, 12월 채팅 배너
- 회귀 테스트 41 → 55개, 문서·체크섬 갱신

### v1.3.9 — 버그 수정 (2026-12-11)
**사용량·한도**
- 주간 한도 제공자(NeoOS)의 게이지가 하루치만 세던 문제 수정 — 이제 최근 7일 누적과 비교하고 `이번 주 누적 50회 (오늘 10회)`를 함께 표시합니다. 주간 한도를 다 채우고 429가 나는데 게이지가 0/40으로 보이던 문제

**모델 전환·설정**
- `/model custom`에 저장된 엔드포인트가 없으면 빈 엔드포인트를 저장해 이후 모든 실행이 실패하던 문제 수정 — 이제 전환을 거부하고 `ask --config` 9번으로 안내합니다
- NeoOS처럼 모델을 고르지 않는 제공자의 `neoos / ` 빈 표시를 `(서버가 고름)`으로 수정
- 2026-12-11 종료된 `o3`·`o3-pro`·`gpt-5-pro`와 날짜 스냅샷 이름의 자동 이전 추가
- 설정 마법사에서 잘못된 번호(`12`)를 넣으면 Groq 설정으로 통째로 덮어쓰던 문제 수정 — 이제 `1-11 사이 번호를 입력하세요`로 멈추고 설정을 건드리지 않습니다

**채팅**
- 실패한 턴 뒤에 이어 물을 때 `user` 메시지가 두 개 연속으로 전송되던 문제 수정 (Claude·Gemini 호환 엔드포인트는 역할 교대가 필요) — 답 없는 질문은 다음 메시지와 합쳐 보냅니다
- 세션 저장이 실패해도 `세션 저장: …`을 출력하던 문제 수정 — 실제 파일이 있을 때만 보여 주고 경고도 한 번만

**명령 실행·가드**
- `$SHELL`이 비어 있는 환경에서 `/bin/sh`로 실행되던 문제 수정 — `$SHELL` → 로그인 셸 → `bash`
- 위험 명령 가드가 시스템 디렉터리 안쪽 경로(`/etc/passwd`, `/usr/local/…`, `/var/…`)를 놓치던 문제 수정 (홈 아래 프로젝트 폴더는 그대로 통과)
- `Location` 없는 리다이렉트·반복 리다이렉트·잘못된 리다이렉트 주소의 오류 메시지 개선

**문서**
- README 배지·변경 내역이 v1.3.7에 멈춰 있던 것을 고치고 v1.3.8·v1.3.9 내역을 채웠습니다

> **예고했던 대형 기능:** v1.3.9는 버그 수정 릴리스였고, 예고대로 **v1.4.0에서 실시간 웹 검색·툴 실행 모드**가 나왔습니다. 위 v1.4.0 항목을 보세요.

### v1.3.8 — 버그·보안 수정 21건 (2026-12-08)
**가드**
- `rm -rf ~/`·`$HOME/`·`//`, 분리 플래그(`-r -f`), 긴 옵션(`--recursive --force`) 우회 차단, `chmod 777 -R /`·`0777`·`a+rwx` 표기 차단, `mke2fs` 추가, 포크 폭탄 일반화
- 오탐 제거: `dd of=/dev/null` 같은 스크래치 장치는 통과, macOS `/dev/disk*` 쓰기는 차단

**보안**
- 파싱 불가 URL의 `user:비밀번호@` 마스킹, `PGPASSWORD`·`MYSQL_PWD`·`*_PASS` 환경변수 제거, 서버 오류 본문의 제어문자 제거

**동작**
- 토큰 사용량 float 처리, Ollama 로컬 주소 오탐 힌트, LAN 엔드포인트 180초 타임아웃, 채팅 첫 입력이 `/help` 같은 명령이면 API로 보내지 않음, 탭 구분 명령 인식, 손상 세션이 목록 슬롯을 먹던 문제 등 세션·설정 5건, README 메뉴 번호 2곳

### v1.3.7 — 버그·보안 수정 (감사 High 3건 + NeoOS 연동)
**High**
- 리다이렉트(301/302/303/307/308)에서 `POST` 메서드와 본문이 사라지던 문제 수정 — `302`면 두 번째 요청이 `GET`(본문 없음)으로 나가고 `307`이면 `HTTP Error 307`로 재요청조차 하지 않았습니다. 같은 출처면 `Authorization`을 유지하고, 다른 호스트·포트나 `https`→`http`면 떼는 규칙은 그대로입니다
- 위험 명령 가드 우회 수정 — 따옴표(`rm -rf "/"`), `sudo`/`env` 같은 래퍼, 분리 플래그(`rm -r -f /`), 후행 슬래시(`~/`, `$HOME/`), `cd / && rm -rf *`, 최상위 시스템 경로(`/usr`·`/etc`·`/var`·`/bin`·`/boot`·`/lib`·`/opt`·`/root` 등)를 단어 단위로 정규화해 감지합니다. `rm -rf ./build` 같은 정상 정리는 계속 통과
- 줄바꿈으로 여러 명령을 담은 경우 `-y`로 확인 없이 실행되던 문제 수정 — 이제 항상 확인을 받습니다
- 모델 표 최신화 — `openai` 기본값 `gpt-6.2-sol`, `gpt-5 → gpt-6.2-sol`, `gpt-5-mini → gpt-6.1-terra`, `gpt-4o`·`gpt-4o-mini`·`gpt-4.1`·`gpt-4.1-mini → gpt-6-luna`, `gemini-2.5-pro → gemini-3.8-flash`, `gemini-2.5-flash → gemini-3.5-flash-lite`, `gemini-4-argon → gemini-4-carbon`

**오류·연동**
- 오류 본문에 `message`가 있으면 `error` 코드보다 먼저 보여 주고, `upstreamStatus`를 함께 표시합니다 — NeoOS의 한국어 안내와 업스트림 429 사실이 사라지던 문제
- 429에 `window`·`reset_at`이 있으면 `주간 한도, 12-07 00:00Z 리셋`처럼 표시합니다
- `neoos` 제공자 추가: `{"reply": ...}` 응답 해석, `{mode, messages}` 요청 형식, 60초 타임아웃, 모델 비우기(서버가 고름), 선택 토큰(`NEOOS_TOKEN`)
- `openrouter` 제공자 추가 (`google/gemma-4-31b-it:free`, 무료 모델 하루 50회)
- 채팅 답변의 ANSI/터미널 제어문자를 출력 전에 제거 — 화면 덮어쓰기·OSC 52 클립보드 쓰기 방지
- 스킴이 빠진 엔드포인트 오류 메시지에 `?key=...`가 그대로 찍히던 문제 수정
- 실패한 턴의 사용자 메시지가 세션에 남지 않던 문제 수정 — 다음 메시지에서 문맥이 사라지지 않습니다 (취소한 요청은 제외)
- Claude 기본 타임아웃 30초 → 90초 (`claude-fable-5-2`는 thinking이 항상 켜져 있음)
- Gemini 무료 한도 `1,000`(근거 없는 숫자) → "숫자 미공개 — AI Studio 화면에서 확인"
- `install.sh`가 `awk` 없이도 체크섬을 읽습니다 (bash 내장 `read` + 파라미터 확장)

**테스트**
- `tests/`에 표준 라이브러리만 쓰는 모의 HTTP 서버 기반 회귀 테스트 24개 추가

### v1.3.6 — 버그·보안 수정 (27건)
**버그 수정**
- 설정을 저장할 때 모르는 키(직접 넣은 메모, 새 버전이 쓴 설정 등)가 지워지던 문제 수정 — 관리 대상 키만 다시 씁니다
- `daily_limit`에 음수가 들어 있으면 `--limits`에서 "제한 없음"으로 잘못 표시되던 문제 수정 — 음수는 무시합니다
- 답변 본문이 비어 있고 추론(reasoning)만 있으면 추론 과정이 답변처럼 출력되던 문제 수정 — 빈 응답 오류로 처리합니다
- 세션 ID가 밀리초 타임스탬프뿐이라 같은 밀리초에 `/new`를 두 번 하면 세션이 겹쳐 쓰이던 문제 수정 — 랜덤 접미사를 붙입니다
- 세션 정리(prune)가 세션 폴더에 있는 다른 `.json` 파일까지 지우고, 세션 목록에도 남의 파일이 섞이던 문제 수정 — 세션 파일명 패턴으로만 한정합니다
- 파이프로 채팅을 입력하면 Windows식 줄끝 문자(`\r`)가 메시지와 화면 표시에 섞이던 문제 수정
- `/model custom`으로 처음 전환하면 현재 제공자의 엔드포인트가 커스텀 엔드포인트로 저장돼 굳어버리던 문제 수정 — 저장된 커스텀 엔드포인트만 복원합니다
- 엔드포인트 주소의 스킴을 `HTTPS://`처럼 대문자로 쓰면 거부하던 문제 수정
- `usage.json` 내부 구조(합계·제공자별 버킷)가 깨져 있으면 사용량 기록이 매번 경고와 함께 건너뛰어지던 문제 수정 — 깨진 버킷은 빈 값으로 고쳐서 기록합니다
- `config.json`의 `keys`에 제공자 이름을 대소문자 다르게 적으면(`Groq` 등) 키를 찾지 못하던 문제 수정
- 모델 이름에 공백이 들어가도 그대로 저장·전송되던 문제 수정 — 설정 로드·`/model`·설정 마법사에서 거부합니다
- `ask -c chat`으로 실행하면 `chat`이라는 단어가 첫 메시지로 전송되던 문제 수정
- 명령 해설(breakdown)의 설명이 문자열이 아닌 형태(배열 등)로 오면 파이썬 repr가 그대로 출력되던 문제 수정
- 오류 메시지에 IPv6 엔드포인트를 표시할 때 대괄호가 빠져 깨진 URL로 보이던 문제 수정
- Windows 편집기로 저장해 BOM이 붙은 `config.json`을 손상 파일로 취급해 백업으로 치워버리던 문제 수정
- `config.json`의 `provider`가 문자열이 아닌 값이면 시작할 때 트레이스백으로 죽던 문제 수정
- 세션 파일의 `updated`가 문자열이 아니면 `/history`가 죽던 문제 수정
- 모델이 만든 명령이 사용자의 셸(zsh·fish 등)이 아닌 `/bin/sh`로 실행돼 셸 문법이 깨지던 문제 수정 — `$SHELL`로 실행합니다 (Termux처럼 `/bin/sh`가 없는 환경 포함)
- 세션 폴더 자리가 파일로 막혀 있으면 저장 실패가 예외로 터져 채팅이 종료되던 문제 수정 — 경고만 띄웁니다
- 설정 저장이 실패해도 설정 마법사와 `/model` 전환이 성공한 것처럼 표시하던 문제 수정
- 설치 경로에 같은 이름의 폴더가 있으면 설치 파일이 그 폴더 안으로 들어가버리던 문제 수정 (install.sh)

**보안 수정**
- `ASK_API_KEY`가 어떤 제공자에서든 폴백으로 쓰여, 한 제공자의 키가 다른 제공자의 API로 전송될 수 있던 문제 수정 — 기본 제공자(Groq) 전용으로 제한하고 제공자별 환경변수(`OPENAI_API_KEY` 등)를 우선합니다
- 모델이 만든 명령의 실행 환경에서 `AWS_ACCESS_KEY_ID`, `*_ACCESS_KEY` 같은 이름의 비밀 값이 제거되지 않던 문제 수정
- `API_KEY`·`TOKEN`·`PASSWORD`·`PRIVATE_KEY`처럼 접두사 없는 단독 이름의 비밀 환경변수도 제거합니다 (`*_KEY` 접미사 포함)
- 위험한 명령(`mkfs`, `dd of=/dev/…`, `rm -rf /`, `chmod -R 777 /`, 포크 폭탄)도 `-y`를 주면 확인 없이 실행되던 문제 수정 — 코드에서 패턴을 검사해 항상 확인을 받습니다 (특정 폴더 대상 `rm -rf` 같은 정상 정리는 걸리지 않습니다)
- 모델이 만든 명령에 제어문자(`\r`·이스케이프 시퀀스)가 있으면 확인 화면의 표시를 덮어써서 실제 명령을 숨길 수 있던 문제 수정 — 제어문자를 공백으로 바꿔 표시하고 경고합니다
- `install.sh`가 받는 파일을 첫 줄과 문자열만으로 검사하던 문제 수정 — 저장소의 `ask.py.sha256`과 체크섬을 대조하고, 다르면 설치를 중단합니다

### v1.3.5 — 버그·보안 수정 (20건)
**버그 수정**
- `config.json`의 `timeout`·`daily_limit`에 무한대(inf) 값이 들어 있으면 시작할 때 `OverflowError`로 죽던 문제 수정 — 유한한 숫자만 받아들입니다
- `temperature`에 inf나 범위(0~2) 밖의 값이 들어 있으면 그대로 API에 실려 나가던 문제 수정
- `ask ""`처럼 빈 질문을 주면 빈 메시지가 그대로 API로 전송되던 문제 수정 — 이제 도움말을 보여줍니다
- 깨진 URL(예: 닫히지 않은 IPv6 대괄호)이 엔드포인트면 파이썬 트레이스백이 그대로 노출되던 문제 수정 — 깔끔한 오류 메시지로 바뀝니다
- `/history`로 세션 목록을 보기만 해도 손상된 세션 파일이 `.corrupt` 백업으로 이동해 목록에서 사라지던 부작용 수정
- 응답 본문 크기에 상한이 없어 이상한 서버가 메모리를 무한히 먹을 수 있던 문제 수정 (16MB 상한)
- 답이 최대 길이에서 잘려도(`finish_reason: length`) 아무 표시가 없던 문제 — 잘렸다는 경고가 뜹니다
- 서버가 음수 토큰 수를 보고하면 사용량 합계가 음수로 밀리던 문제 수정
- 클립보드 도구가 멈추면 자식 프로세스가 좀비로 남던 문제 수정 (타임아웃 시 종료)
- 설정 마법사에서 1~9가 아닌 값을 넣으면 조용히 Groq로 진행되던 문제 — 경고를 띄웁니다
- 응답 본문이 `{"text": ...}` 사전 형태면 repr가 출력되던 문제 수정
- `/model` 전환 시 공백만 있는 환경변수 값을 "키 있음"으로 잘못 판단하던 문제 수정 (시작 때와 같은 규칙으로 통일)
- 손상 파일 백업 이름이 초 단위라 같은 초에 두 파일이 손상되면 백업이 겹쳐 사라지던 문제 수정
- 실행한 명령이 시그널로 종료되면 음수 종료 코드가 그대로 반환되던 문제 — 셸 관례(128+시그널)로 바꿉니다
- 세션 파일에 문자열이 아닌 내용이 섞여 있으면 그 메시지가 그대로 API로 전송되던 문제 수정
- 429 응답에 `Retry-After`가 있으면 재시도 안내 시간을 함께 보여줍니다

**보안 수정**
- 오류 메시지에 엔드포인트 URL이 그대로 찍혀, URL에 실린 사용자 정보(비밀번호)·쿼리 파라미터(API 키)가 노출되던 문제 수정 — 출력 전에 제거합니다
- 모델이 만든 명령을 실행할 때 넘기는 환경변수에서 `*_TOKEN`, `*_SECRET`, `*_PASSWORD`, `AWS_SECRET_ACCESS_KEY` 같은 비밀 값도 제거합니다 (기존엔 `*_API_KEY` 계열만 제거)
- `config.json`에 API 키가 들어 있는데 파일 권한이 느슨하면(다른 사용자가 읽을 수 있으면) 경고합니다
- 모델이 만든 명령에 줄바꿈이 들어 있으면(여러 명령 동시 실행) 실행 전에 명시적으로 경고합니다

### v1.3.4 — 버그 수정
**버그 수정**
- 일부 게이트웨이가 응답 본문을 문자열이 아닌 파트 배열(`[{"type": "text", "text": ...}]`)로 돌려주면, 답변 대신 파이썬 repr가 그대로 출력되던 문제 수정 — 텍스트 파트만 이어 붙여 표시합니다
- 채팅에서 `/model` 로 제공자를 전환하면 시작 때는 적용되던 `ASK_API_KEY` 환경변수 폴백이 사라져 "API 키가 없습니다"로 요청이 막히던 문제 수정

### v1.3.3 — 버그 수정
**버그 수정**
- 모델이 저장돼 있지 않은 설정에서, 제공자 기본 모델 대신 Groq 기본 모델(`openai/gpt-oss-120b`)이 엉뚱한 제공자로 전송되던 문제 수정
- 채팅에서 `/model` 로 사용자 지정을 떠났다가 돌아오면 커스텀 엔드포인트·모델이 방문했던 제공자 값으로 덮여 사라지던 문제 수정 — 이제 원래 설정이 복원됩니다
- `ask --config` 마법사를 다시 실행하면 `daily_limit`·`temperature`·`timeout` 같은 기존 설정이 지워지던 문제 수정
- 설정 마법사에서 Claude·Neo-1·Neo-1 Plus를 고를 수 없던 문제 수정 (선택지 1-9로 확장)

### v1.3.2 — Neo-1 Plus 제공자 추가
**신기능**
- `neo-1-plus` 제공자 추가: 2회차 파인튜닝 모델 Neo-1 Plus(kullm-v2 12,000개 + "모르면 모른다" 데이터 72개, EXAONE 4.0 1.2B LoRA)를 로컬 Ollama에서 바로 골라 쓸 수 있습니다. 채팅에서 `/model neo-1-plus`, 키 없이·무제한 (`ollama create neo-1-plus` 로 등록된 모델이 필요합니다)

### v1.3.1 — Neo-1 제공자 추가
**신기능**
- `neo-1` 제공자 추가: 직접 파인튜닝한 모델 Neo-1(EXAONE 4.0 1.2B LoRA)을 로컬 Ollama(`http://localhost:11434`)에서 서빙해 바로 골라 쓸 수 있습니다. 채팅에서 `/model neo-1` 한 번이면 엔드포인트까지 함께 전환되고, 키 없이·무제한으로 동작합니다 (`ollama pull` 대신 `ollama create neo-1` 로 등록된 모델이 필요합니다)

### v1.3.0 — Claude 제공자 추가
**신기능**
- `claude` 제공자 추가: Anthropic의 OpenAI 호환 엔드포인트(`https://api.anthropic.com/v1/chat/completions`), 기본 모델 `claude-fable-5-2` (2026-11-09 공개된 장기 추론·에이전트 모델). 키는 `ANTHROPIC_API_KEY` 또는 `keys.claude`
- 모델 라인업 2026-11-15 재확인 (기존 제공자 기본값은 그대로)

### v1.2.0 — 대화 · 사용량 · 로컬 모델
**신기능**
- `ask chat` / `ask -c` 대화형 채팅: 멀티턴, 세션 자동 저장(`~/.config/ask/sessions/`), `/new` `/history` `/limits` `/model` `/help` `/exit`
- `ask --limits` / `/limits`: 오늘 요청·토큰, ASCII 게이지, 로컬 모델은 `무제한 (로컬 모델)`
- 로컬 우선 지원: `ollama`(키 불필요) + 사용자 지정 OpenAI 호환 엔드포인트를 마법사에 추가
- 2026 현역 라인업: `gemini-4-hydrogen`, `openai/gpt-oss-120b`, `gpt-6.1-sol`, `deepseek-flash`, `qwen3.5:9b`

**버그 수정**
- `ask chat`(서브커맨드)과 `ask "chat …"`(질의)가 충돌하지 않도록 정리. 이전 `-c`(설정)는 `--config`로 이동
- 손상되거나 잘린 `config.json`/`usage.json`을 백업하고 기본값으로 계속 (이전에는 조용히 무시)
- 빈 응답·`null` content·형식이 다른 응답을 각각 한 줄 오류로 처리 (이전엔 `AttributeError` 트레이스백)
- HTTP 401/403/404/429/5xx, 모델 오류(400)를 원인별 한 줄 안내로 분리
- 설정 저장을 원자적으로(temp + `os.replace`) 바꾸고 `config.json` 권한을 `600`으로 (API 키 노출 방지)
- `Ctrl+C`/`Ctrl+D`(EOF) 처리: 명령 모드·채팅·마법사 어디서든 트레이스백 없이 종료
- UTF-8 고정: `LANG=C` 같은 환경이나 Termux에서도 한글 출력이 깨지거나 죽지 않음
- 모델이 JSON 앞뒤에 설명·코드펜스를 붙여도 명령어를 추출
- 타임아웃·`temperature`·`extra` 파라미터를 설정으로 조정 가능 (추론 모델의 400 회피)
- `install.sh`: Termux는 `$PREFIX/bin`에 설치해 PATH 편집 불필요, 재설치해도 PATH 중복 없음, 임시 파일 후 원자적 교체, 받은 파일 검증(`#!`·서명), python3 없음/다운로드 실패를 명확히 안내, `ASK_INSTALL_DIR`/`ASK_INSTALL_SRC` 지원
- 클립보드 도구 선택지 확대(`xsel` 포함)와 실패 시 안전한 안내

<details>
<summary>이전 버전</summary>

**v1.1.1** — 모델 안정화, 네트워크/API 오류를 한 줄로, `Ctrl+C` 정리  
**v1.1.0** — 옵션 상세 해설 모드(`-e`), 클립보드 복사(`-k`), 모델 지원 확장

</details>

---

## 🧪 검증

자동 회귀 테스트가 저장소에 있습니다 (표준 라이브러리만, 실제 API 호출 없음).

```bash
python3 -m py_compile ask.py                 # 구문
bash -n install.sh                           # 설치 스크립트
python3 -m unittest discover -s tests -v     # 55개 회귀 테스트
python3 ask.py --version                     # 1.4.0
python3 ask.py --limits                      # 게이지
python3 ask.py --christmas                   # 🎄 이스터에그
ask chat  <<< $'/limits\n/web\n/search\n/help\n/exit\n'
```

`tests/mock_server.py`가 모의 OpenAI 호환/NeoOS 서버이고, `tests/test_ask_cli.py`가 그 서버로 실제 서브프로세스를 돌려 확인합니다. 55개 전부 통과합니다:

- 툴 호출 파싱(펜스·문자열 args), 사설 주소 fetch 거부(localhost·LAN·메타데이터), 페이지 텍스트 추출(스크립트 제거·엔티티 복원)
- `ask -w`의 모델→툴→모델 2왕복, 툴 결과가 다음 요청에 들어가는지, 툴 예산(3라운드) 소진 처리
- 채팅 `/web on`(설정에 저장)·`/search` 빈 인자·`/fetch` 사설 주소 거부, `--christmas`·`xmas`가 키 없이 실행되는지

- 리다이렉트 301/302/303/307/308에서 `POST` 본문·헤더 유지, 다른 포트로 가면 `Authorization` 제거
- 위험 명령 30건 감지(우회 변형·시스템 경로 안쪽 포함), 정상 정리 13건 미감지
- 게이트웨이 오류의 한국어 안내·업스트림 상태, 429의 리셋 시각, `Location` 없는 3xx 안내
- NeoOS `{"reply"}` 응답과 `{mode, messages}` 요청, 주간 한도 게이지(7일 누적)
- 채팅 답변 ANSI 제거, 실패 턴의 세션 보존과 역할 교대(user/assistant), 세션 저장 실패 보고
- `/model custom` 거부와 저장된 커스텀 엔드포인트 복원, 마법사 오입력 시 설정 보존
- 날짜 스냅샷 포함 모델 자동 이전, `$SHELL` 없는 환경의 셸 선택, `awk` 없는 설치, 체크섬·문서 버전 일치

---

## 🛠 지원 환경

- **Linux** (Ubuntu, Debian, Fedora, Arch 등)
- **Android** (Termux, PRoot)
- **macOS** (zsh / bash)
- **Windows** (WSL2, Git Bash)

---

## ⭐️ Star History

이 프로젝트가 마음에 드셨다면 상단의 **Star ⭐️**를 눌러주세요! 개발자에게 큰 힘이 됩니다.

## 📄 라이선스

MIT License © 2026 [gw140427-rgb](https://github.com/gw140427-rgb)
