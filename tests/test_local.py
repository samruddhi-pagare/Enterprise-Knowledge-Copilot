"""Nothing may leave the machine: the settings that keep it that way."""
import json
import os
import subprocess
import sys
import threading
import tomllib
import types
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from src import config
from src.generation import OllamaLLM

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("url", ["http://192.168.1.20:11434", "http://ollama.example.com",
                                 "http://localhost.example.com:11434", "localhost:11434"])
def test_ollama_must_be_on_this_machine(url):
    with pytest.raises(ValueError):
        OllamaLLM(url=url)


@pytest.mark.parametrize("model", ["gpt-oss:120b-cloud", "qwen3:cloud"])
def test_cloud_models_are_refused(model):
    with pytest.raises(ValueError):
        OllamaLLM(model=model)


def test_a_proxy_setting_is_ignored(monkeypatch):
    class Ollama(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            body = json.dumps({"message": {"content": "hello"}}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    for name in ("HTTP_PROXY", "http_proxy"):
        monkeypatch.setenv(name, "http://proxy.example.invalid:3128")
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.delenv(name, raising=False)
    server = HTTPServer(("127.0.0.1", 0), Ollama)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        llm = OllamaLLM(url=f"http://127.0.0.1:{server.server_port}")
        assert llm.complete("system", "user").text == "hello"
    finally:
        server.shutdown()


@pytest.mark.parametrize("offline, expected", [("1", "1 1"), ("0", "None 1")])
def test_offline_setting_and_telemetry(offline, expected):
    environment = {k: v for k, v in os.environ.items() if not k.startswith(("HF_", "TRANSFORMERS_"))}
    code = "import os, src; print(os.getenv('HF_HUB_OFFLINE'), os.getenv('HF_HUB_DISABLE_TELEMETRY'))"
    result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True,
                            env={**environment, "EKC_OFFLINE": offline}, check=True)
    assert result.stdout.strip() == expected


def fake_hub(monkeypatch, on_disk):
    calls = []

    def model(name, device, local_files_only=False):
        calls.append(local_files_only)
        if local_files_only and not on_disk:
            raise OSError("not cached")
        return object()

    monkeypatch.setitem(sys.modules, "sentence_transformers", types.SimpleNamespace(SentenceTransformer=model))
    return calls


def test_a_downloaded_model_is_loaded_without_going_online(monkeypatch):
    from src.retrieval import LocalEmbedder

    calls = fake_hub(monkeypatch, on_disk=True)
    LocalEmbedder()
    assert calls == [True]


def test_offline_never_downloads(monkeypatch):
    from src.retrieval import LocalEmbedder

    calls = fake_hub(monkeypatch, on_disk=False)
    monkeypatch.setattr(config, "OFFLINE", True)
    with pytest.raises(RuntimeError):
        LocalEmbedder()
    assert calls == [True]


def test_web_app_has_telemetry_and_outside_links_off():
    settings = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert settings["browser"]["gatherUsageStats"] is False
    assert settings["server"]["address"] == "localhost"
    assert settings["client"] == {"toolbarMode": "minimal", "showErrorLinks": False}


def test_no_icon_is_loaded_from_the_internet():
    source = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "src").glob("*.py"))
    assert "icon=" not in source  # a page icon becomes a tab icon fetched from Google


def test_offline_refuses_a_synced_data_folder(tmp_path, monkeypatch):
    from src import service

    monkeypatch.setattr(config, "OFFLINE", True)
    with pytest.raises(RuntimeError, match="synced"):
        service.build_copilot(tmp_path / "OneDrive" / "data")
    assert not config.synced(tmp_path / "data")
