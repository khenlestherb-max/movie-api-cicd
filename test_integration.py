"""Integration test: start the real server and call it over HTTP."""
import os
import subprocess
import sys
import time

import httpx

URL = "http://127.0.0.1:8765"


def test_running_api(tmp_path):
    env = {**os.environ, "DB_PATH": str(tmp_path / "integration.db")}
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", "8765"], env=env
    )
    try:
        # Wait up to 15 seconds for the server to start
        for _ in range(30):
            try:
                httpx.get(f"{URL}/health")
                break
            except httpx.ConnectError:
                time.sleep(0.5)

        assert httpx.get(f"{URL}/health").json()["status"] == "ok"
        movie = {"title": "Up", "director": "Pete Docter",
                 "year": 2009, "status": "watched"}
        created = httpx.post(f"{URL}/api/v1/movies", json=movie)
        assert created.status_code == 201
        movie_id = created.json()["id"]
        saved = httpx.get(f"{URL}/api/v1/movies/{movie_id}")
        assert saved.json()["title"] == "Up"
    finally:
        server.terminate()
        server.wait()
