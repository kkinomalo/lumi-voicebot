# 루미 (Lumi) — 로컬 음성 대화 웹 데모

마이크로 말하거나 텍스트를 입력하면 고양이 캐릭터 루미가 한국어 대화 내용을 글과 음성으로 답하는 웹 프로젝트입니다. 음성인식과 대화 모델은 로컬 PC에서 처리하도록 구성했습니다.

> **현재 상태: 모델 서빙 중단 (2026-12-29)**
>
> 개발 PC의 C: 드라이브(932GB)에 사용 가능한 공간이 **20MB**만 남아 있어 로컬 모델 설치·로딩 및 서빙을 진행하지 못하고 있습니다. 소스 코드는 정리했으나 실제 모델 및 마이크를 이용한 종합 시연 테스트는 아직 완료하지 못했습니다.
>
> ![C 드라이브 여유 공간 20MB](disk-space-error.svg)
>
> 자세한 내용: [모델 서빙 장애 기록](MODEL_SERVING_STATUS.md)

## 구성 및 기능

```text
브라우저 (마이크 녹음 / 텍스트 입력)
    ├── 음성 입력 → faster-whisper (STT)
    └── 텍스트 / 인식 결과 → Ollama (LLM)
                              ↓
                  캐릭터 루미 + 브라우저 음성 출력(TTS)
```

- 한국어 음성 인식과 텍스트 대화
- 말이 끝나면 자동 인식, 연속 대화
- 모델 선택 및 선택적 접속 코드
- 대화 상황에 따라 변하는 캐릭터 표정과 동작
- 접속 기기의 한국어 음성으로 답변 (지원하지 않으면 텍스트 출력)

## 프로젝트 파일

| 파일 | 역할 |
| --- | --- |
| `index.html` | 웹 UI, 캐릭터, 녹음, 음성 출력 |
| `server.py` | HTTP 서버, Whisper 음성인식, Ollama 연동 |
| `requirements.txt` | Python 의존성 |
| `MODEL_SERVING_STATUS.md` | 현재 모델 서빙 장애 및 복구 체크리스트 |
| `disk-space-error.svg` | 실제 디스크 잔여 용량 증빙 (원본 WebP 데이터 포함) |

## 실행 방법 (디스크 문제 해소 후)

Python과 [Ollama](https://ollama.com/)를 설치합니다. 모델과 Python 패키지 설치에 필요한 여유 공간을 먼저 확보하세요.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull gemma4:e4b
$env:LLM_MODEL="gemma4:e4b"
.\.venv\Scripts\python.exe server.py
```

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
ollama pull gemma4:e4b
export LLM_MODEL="gemma4:e4b"
.venv/bin/python server.py
```

서버가 시작되면 http://localhost:8000 에서 확인합니다. 최초 실행 시 Whisper 모델을 내려받습니다. Ollama 서비스가 실행되어 있어야 하며, 모델 태그는 실제 설치 가능한 버전을 확인하세요.

### 환경변수

| 이름 | 기본값 | 설명 |
| --- | --- | --- |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama 주소 |
| `LLM_MODEL` | `gemma4:e4b` | 대화 모델 |
| `WHISPER_MODEL` | `small` | 음성인식 모델 |
| `WHISPER_DEVICE` | `cpu` | NVIDIA GPU 사용 시 `cuda` (호환 CUDA 환경 필요) |
| `DEMO_CODE` | 비어 있음 | 설정 시 요청에 접속 코드 필요 |

### 외부 데모 (선택)

실제 모델이 정상 작동한 뒤에만 사용합니다. 외부 공개 전 `DEMO_CODE`를 충분히 강한 값으로 설정하고, 공개 접근 및 리소스 소모 위험을 검토하세요. 현재 접속 코드는 간단한 데모 접근 제한이며 운영 서비스 인증을 대체하지 않습니다.

```bash
cloudflared tunnel --url http://localhost:8000
```

Cloudflare 터널은 외부 접속 경로이며, 녹음 데이터는 터널을 거쳐 로컬 서버에 전달됩니다. 음성 출력은 접속 기기의 브라우저 음성 기능에 의존합니다.

## 검증 상태

- [x] Claude에서 제공한 최신 로컬 서버 및 HTML 코드 확보
- [x] Python 및 JavaScript 문법 검사
- [ ] 실제 Whisper 모델 설치 및 음성 인식 검증
- [ ] Ollama 대화 모델 설치 및 답변 검증
- [ ] 마이크, TTS, 외부 접속 종합 시연

가짜 모델 연결을 통한 요청 처리는 Claude에서 검증했다고 보고했으나, 실제 모델과 마이크를 사용한 검증은 아직 진행하지 못했습니다.
