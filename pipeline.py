"""Run everything: start the API, load raw data, stop the API, build with dbt."""

import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

from ingest.load_raw import load

ROOT = Path(__file__).resolve().parent


def free_port() -> int:
    # our own port, so we never read from an API someone else left running
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_until_healthy(api: subprocess.Popen, base_url: str) -> None:
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline and api.poll() is None:
        try:
            httpx.get(f"{base_url}/health", timeout=2).raise_for_status()
            return
        except httpx.HTTPError:
            time.sleep(0.2)
    raise RuntimeError("the source API did not start")


def main() -> None:
    port = free_port()
    base_url = f"http://127.0.0.1:{port}"
    api = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "source_api.app:app",
         "--port", str(port), "--log-level", "warning"],
        cwd=ROOT,
    )
    try:
        wait_until_healthy(api, base_url)
        print(f"loaded run {load(base_url)}", flush=True)
    finally:
        api.terminate()
        api.wait(timeout=10)

    dbt = subprocess.run(
        [sys.executable, "-m", "dbt.cli.main", "build", "--profiles-dir", "."],
        cwd=ROOT / "warehouse",
    )
    sys.exit(dbt.returncode)


if __name__ == "__main__":
    main()
