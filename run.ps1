if (-not (Test-Path ".venv")) {
    py -m venv .venv
}

.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
fastapi dev app/main.py
