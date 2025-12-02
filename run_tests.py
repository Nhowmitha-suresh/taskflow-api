"""Small test runner that exercises the Task API endpoints using only stdlib.

This helps validate POST, GET (list), GET by id, GET 404, PUT and DELETE.
Run with the project's venv active:

    python run_tests.py
"""
import json
import sys
from urllib import request, error

BASE = "http://127.0.0.1:8000/api/v1"


def do_request(method, path, payload=None):
    url = BASE + path
    data = None
    headers = {"Content-Type": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    req = request.Request(url, data=data, headers=headers, method=method)
    try:
        with request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode("utf-8")
            print(f"{method} {path} -> {resp.status}")
            try:
                print(json.dumps(json.loads(body), indent=2))
            except Exception:
                print(body)
            return resp.status, json.loads(body) if body else (resp.status, None)
    except error.HTTPError as e:
        body = e.read().decode("utf-8")
        print(f"{method} {path} -> HTTP {e.code}")
        try:
            print(json.dumps(json.loads(body), indent=2))
        except Exception:
            print(body)
        return e.code, json.loads(body) if body else (e.code, None)
    except Exception as e:
        print(f"{method} {path} -> ERROR: {e}")
        return None, None


def main():
    # 1) Create Task
    create_payload = {
        "title": "Write documentation",
        "description": "Finish README and API guide",
        "status": "pending",
        "priority": 1,
    }
    status, body = do_request("POST", "/tasks", create_payload)
    if status != 201:
        print("POST failed — aborting further tests")
        return
    task_id = body.get("id")
    print("Created task id:", task_id)

    # 2) List tasks
    do_request("GET", "/tasks")

    # 3) Get by id (existing)
    do_request("GET", f"/tasks/{task_id}")

    # 3b) Get non-existent id
    do_request("GET", "/tasks/999999")

    # 4) PUT update
    update_payload = {
        "title": "Updated Title",
        "description": "Updated description",
        "status": "completed",
        "priority": 3,
    }
    do_request("PUT", f"/tasks/{task_id}", update_payload)

    # 5) DELETE
    do_request("DELETE", f"/tasks/{task_id}")


if __name__ == "__main__":
    main()
