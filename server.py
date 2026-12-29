"""로컬 음성 대화 서버: 음성인식(faster-whisper) + 대화(Ollama)"""
import io
import json
import os
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from faster_whisper import WhisperModel

OLLAMA = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODEL = os.getenv("LLM_MODEL", "gemma4:e4b")
DEMO_CODE = os.getenv("DEMO_CODE", "")
SYSTEM = "너는 '루미'라는 다정한 음성 대화 캐릭터다. 한국어로 1~3문장으로 짧게 말하듯 답해. 마크다운, 목록, 이모지는 쓰지 마."
PAGE = Path(__file__).with_name("index.html")

print("Whisper 불러오는 중 (처음에는 내려받느라 오래 걸립니다)")
DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
whisper = WhisperModel(os.getenv("WHISPER_MODEL", "small"), device=DEVICE,
                       compute_type="int8" if DEVICE == "cpu" else "float16")
lock = threading.Lock()


def transcribe(audio):
    with lock:
        segments, _ = whisper.transcribe(io.BytesIO(audio), language="ko", vad_filter=True)
        return " ".join(s.text.strip() for s in segments).strip()


def ollama(path, body=None):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as res:
        return json.load(res)


def installed():
    try:
        return [m["name"] for m in ollama("/api/tags")["models"]]
    except Exception as e:
        print("Ollama 연결 오류:", e)
        return []


def chat(messages, model):
    history = [{"role": m["role"], "content": str(m["content"])[:1000]}
               for m in messages[-10:] if m["role"] in ("user", "assistant")]
    body = {"model": model, "stream": False, "think": False,
            "messages": [{"role": "system", "content": SYSTEM}] + history}
    return ollama("/api/chat", body)["message"]["content"].strip()


class Handler(BaseHTTPRequestHandler):
    def send(self, status, data, ctype="application/json"):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.split("?")[0] == "/":
            self.send(200, PAGE.read_bytes(), "text/html")
        elif self.path == "/models":
            self.send(200, {"models": installed() or [MODEL], "default": MODEL})
        else:
            self.send(404, {"error": "없는 주소입니다"})

    def do_POST(self):
        if self.path not in ("/stt", "/chat"):
            return self.send(404, {"error": "없는 주소입니다"})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 10_000_000:
                return self.send(413, {"error": "요청이 비었거나 너무 큽니다"})
            raw = self.rfile.read(size)
            if DEMO_CODE and unquote(self.headers.get("X-Code", "")) != DEMO_CODE:
                return self.send(401, {"error": "설정에서 접속 코드를 확인하세요"})
            if self.path == "/stt":
                return self.send(200, {"text": transcribe(raw)})
            data = json.loads(raw)
            model = data.get("model")
            if model not in installed():
                model = MODEL
            self.send(200, {"reply": chat(data["messages"], model)})
        except Exception as e:
            print("오류:", repr(e))
            self.send(500, {"error": "처리에 실패했습니다. 서버 터미널을 확인하세요"})


if __name__ == "__main__":
    print(f"http://localhost:8000  (대화 모델: {MODEL})")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
