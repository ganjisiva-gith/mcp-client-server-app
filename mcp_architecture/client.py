import json
import sys
import urllib.request


def send_request(method: str, params=None, *, host: str = "127.0.0.1", port: int = 8765):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1,
                         "method": method, "params": params or {}}).encode("utf-8")
    req = urllib.request.Request(
        f"http://{host}:{port}",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as response:
        return response.read().decode("utf-8")


def check_health(*, host: str = "127.0.0.1", port: int = 8765):
    with urllib.request.urlopen(f"http://{host}:{port}/health", timeout=5) as response:
        return response.read().decode("utf-8")


if __name__ == "__main__":
    method = sys.argv[1] if len(sys.argv) > 1 else "ping"
    params = {}
    if len(sys.argv) > 2:
        if method == "rag":
            params = {"question": sys.argv[2]}
        else:
            params = {"message": sys.argv[2]}
    if method == "health":
        print(check_health())
    else:
        print(send_request(method, params))
