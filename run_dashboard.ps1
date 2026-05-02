$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating local virtual environment at .venv ..."
    py -3 -m venv .venv
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "Python is not installed or the Windows Python launcher cannot find it. Install Python 3, then run this script again."
}

& ".venv\Scripts\python.exe" -m pip install --upgrade pip
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".venv\Scripts\python.exe" -m streamlit run app.py
