"""Check that the copilot works without the internet, using only the synthetic sample documents.

    python scripts/offline_check.py          ingest, ask, refuse and upload, with outbound blocked
    python scripts/offline_check.py --web    start the web app with the same block

Inside this Python process every connection and name lookup to another machine is refused and
recorded. Native code can bypass that, so the connection table of this process and of Ollama is also
sampled, and proxy settings point at a listener here that records the destination and refuses, which
catches native code that honours proxies. Nothing on the computer is changed.
For the strongest test, turn Wi-Fi off (and unplug any cable) and run it again.
"""
import ipaddress
import os
import runpy
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL_NAMES = {"", "localhost", socket.gethostname().lower()}
attempts: list[str] = []  # refused by the Python-level block
connections: set[str] = set()  # seen in the operating system's connection table


def is_local(host) -> bool:
    if host is None:
        return True
    host = (host.decode() if isinstance(host, bytes) else str(host)).strip("[]").split("%")[0].lower()
    if host in LOCAL_NAMES:
        return True
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False  # any other name would need a lookup on the network
    return address.is_loopback or address.is_unspecified


def record(item: str) -> None:
    attempts.append(item)
    print(f"BLOCKED {item}", file=sys.stderr, flush=True)


def guard(event: str, args: tuple) -> None:
    if event in ("socket.getaddrinfo", "socket.gethostbyname"):
        host = args[0]
    elif event in ("socket.connect", "socket.sendto") and isinstance(args[-1], tuple):
        host = args[-1][0]
    else:
        return
    if not is_local(host):
        record(f"{event.split('.')[1]} {host}")
        raise OSError(f"Outbound network is blocked by offline_check: {host}")


def start_sink() -> str:
    """A stand-in proxy: records where each request wanted to go, then refuses it."""
    server = socket.create_server(("127.0.0.1", 0))

    def serve() -> None:
        while True:
            client, _ = server.accept()
            with client:
                client.settimeout(2)
                try:
                    words = client.recv(2048).split(b"\r\n")[0].decode("latin-1").split()
                    if len(words) > 1:
                        record(f"{words[0]} {words[1][:120]} (through proxy)")
                    client.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
                except OSError:
                    pass

    threading.Thread(target=serve, daemon=True).start()
    return f"http://127.0.0.1:{server.getsockname()[1]}"


def watched_processes() -> dict[str, str]:
    """Process id to name: this check, and every Ollama program, including its desktop app."""
    ids = {str(os.getpid()): "this app"}
    listing = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    for line in listing.splitlines():
        cells = line.strip('"').split('","')
        if len(cells) > 1 and cells[0].lower().startswith(("ollama", "llama")):
            ids[cells[1]] = f"{cells[0]} (pid {cells[1]})"
    return ids


def sample_connections() -> None:
    while True:
        ids = watched_processes()
        table = subprocess.run(["netstat", "-ano"], capture_output=True, text=True).stdout
        for line in table.splitlines():
            cells = line.split()
            if len(cells) == 5 and cells[0] == "TCP" and cells[4] in ids and cells[3] != "LISTENING":
                if not is_local(cells[2].rsplit(":", 1)[0]):
                    item = f"{ids[cells[4]]} -> {cells[2]} ({cells[3]})"
                    if item not in connections:
                        connections.add(item)
                        print(f"OUTSIDE CONNECTION {item}", file=sys.stderr, flush=True)
        time.sleep(0.5)


def start_block() -> None:
    sink = start_sink()
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        os.environ[name] = sink
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "localhost,127.0.0.1,::1"
    sys.addaudithook(guard)
    if os.name == "nt":
        threading.Thread(target=sample_connections, daemon=True).start()
    else:
        print("Note: the connection table is only sampled on Windows.")


def report() -> None:
    print(f"\nBlocked outbound attempts: {len(attempts)}")
    for item in sorted(set(attempts)):
        print(f"  {item} (x{attempts.count(item)})")
    print(f"Outside connections seen for this app or Ollama: {len(connections)}")
    for item in sorted(connections):
        print(f"  {item}")


def run_checks(data_dir: Path) -> list[tuple[str, bool]]:
    from src import service

    results = []
    copilot = service.build_copilot(data_dir)
    count = service.ingest_folder(copilot)
    results.append((f"ingestion: {count} passages", count > 0))

    answer = service.ask(copilot, "new_hire", "What is the daily meal limit when travelling?")
    print("answer:", answer.text)
    results.append(("cited answer", not answer.refused and "60" in answer.text and bool(answer.cited)))

    answer = service.ask(copilot, "new_hire", "What is the company policy on bringing pets to the office?")
    print("refusal:", answer.text)
    results.append(("refusal", answer.refused))

    note = data_dir / "visitor_parking_test.md"
    note.write_text("# Visitor parking\nMade-up test document. Visitor parking is free for two hours.\n",
                    encoding="utf-8")
    added = service.upload(copilot, "hr_owner", note, ["employee"])
    results.append((f"upload: {added} passage", added > 0))
    return results


def main() -> None:
    os.chdir(ROOT)  # Streamlit reads .streamlit/config.toml from the current folder
    sys.path.insert(0, str(ROOT))
    os.environ["EKC_OFFLINE"] = "1"
    start_block()
    if "--web" in sys.argv:
        sys.argv = ["streamlit", "run", str(ROOT / "src" / "app.py"), *[a for a in sys.argv[1:] if a != "--web"]]
        try:
            runpy.run_module("streamlit", run_name="__main__")
        finally:
            report()
        return
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        try:
            results = run_checks(Path(folder))
        finally:
            time.sleep(2)  # let the sampler see anything left open
            report()
    print()
    for name, ok in results:
        print(("PASS  " if ok else "FAIL  ") + name)
    if attempts or connections or not all(ok for _, ok in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
