$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..
.\.venv\Scripts\python.exe -m uvicorn war_room_api.main:app --reload --host 127.0.0.1 --port 8000

