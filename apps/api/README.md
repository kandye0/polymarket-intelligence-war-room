# War Room API

## Setup

From the repository root:

```powershell
C:\Users\mario\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r apps\api\requirements.txt
```

## Ingest Markets

```powershell
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --limit 50
```

If Polymarket is unreachable from the current network, use the built-in offline sample:

```powershell
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --source sample
```

For portfolio demos, use auto mode:

```powershell
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --source auto
```

## Run API

```powershell
.\.venv\Scripts\python.exe -m uvicorn war_room_api.main:app --reload --host 127.0.0.1 --port 8000
```

Open:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/markets
```
