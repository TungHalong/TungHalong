"""Rank a short catalog selection offline. The model returns only a choice number."""
import http.client
import json
import os
import secrets
import socket
import time
from pathlib import Path
import shutil
import subprocess
from threading import BoundedSemaphore

_slot = BoundedSemaphore(1)


def rank_selection(body):
    if not isinstance(body, dict) or not isinstance(body.get("query"), str):
        raise ValueError("Thiếu mô tả.")
    query = body["query"].strip()
    items = body.get("items")
    if not 1 <= len(query) <= 500 or not isinstance(items, list) or not 1 <= len(items) <= 8:
        raise ValueError("Danh sách đề xuất không hợp lệ.")
    if any(not isinstance(item, str) or not 1 <= len(item) <= 450 for item in items):
        raise ValueError("Nội dung lựa chọn quá dài.")
    binary = shutil.which("llama-server") or "/opt/homebrew/bin/llama-server"
    model = Path(os.environ.get("ARMY_KPI_MODEL", Path.home() / "AI_WORKSTATION/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf"))
    if not Path(binary).is_file() or not model.is_file():
        return {"status": "unavailable"}
    if not _slot.acquire(blocking=False):
        return {"status": "busy"}
    try:
        ids = [f"ITEM_{chr(65+i)}" for i in range(len(items))]
        entries = "\n".join(f"{key}: {item}" for key, item in zip(ids, items))
        prompt = ("Select the catalog entry matching the Vietnamese task description. "
                  "Copy its exact ITEM identifier into the choice field. If none matches, use NONE.\n"
                  f"Catalog:\n{entries}\nTask description: {query}")
        # Bind on loopback only. Authenticate the short-lived inference session.
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        token = secrets.token_hex(24)
        child = subprocess.Popen([binary, "-m", str(model), "--host", "127.0.0.1",
                                  "--port", str(port), "--api-key", token, "--no-warmup",
                                  "--reasoning", "off", "-c", "4096", "-np", "1"],
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline and child.poll() is None:
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
                try:
                    conn.request("GET", "/health")
                    if conn.getresponse().status == 200:
                        break
                except OSError:
                    pass
                finally:
                    conn.close()
                time.sleep(0.2)
            else:
                return {"status": "unavailable"}
            payload = {"messages": [{"role": "user", "content": prompt}],
                       "temperature": 0, "max_tokens": 24,
                       "response_format": {"type": "json_schema", "json_schema": {
                           "name": "selection", "schema": {"type": "object", "properties": {
                               "choice": {"type": "string", "enum": ids + ["NONE"]}},
                               "required": ["choice"], "additionalProperties": False}}}}
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=45)
            try:
                conn.request("POST", "/v1/chat/completions", json.dumps(payload),
                             {"Content-Type": "application/json", "Authorization": "Bearer " + token})
                response = conn.getresponse()
                if response.status != 200:
                    return {"status": "unavailable"}
                message = json.loads(response.read(65536))["choices"][0]["message"]
                choice = json.loads(message["content"])["choice"]
                if choice not in ids + ["NONE"]:
                    return {"status": "unavailable"}
                return {"status": "ok", "choice": 0 if choice == "NONE" else ids.index(choice)+1, "model": model.stem}
            finally:
                conn.close()
        finally:
            child.terminate()
            try:
                child.wait(timeout=4)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
    except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError):
        return {"status": "unavailable"}
    finally:
        _slot.release()
