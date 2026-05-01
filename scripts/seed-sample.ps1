$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --source sample
