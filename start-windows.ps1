$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path 'backend\.venv\Scripts\python.exe')) { py -3.12 -m venv backend\.venv; if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.12 first.' } }
& backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Backend dependencies failed to install.' }
Push-Location frontend
npm.cmd install
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Frontend dependencies failed to install.' }
Pop-Location
Start-Process powershell -ArgumentList '-NoExit','-Command','& .\.venv\Scripts\python.exe -m uvicorn app:app --reload --port 8000' -WorkingDirectory (Join-Path $PSScriptRoot 'backend')
Start-Process powershell -ArgumentList '-NoExit','-Command','npm.cmd run dev' -WorkingDirectory (Join-Path $PSScriptRoot 'frontend')
Write-Host 'Open http://localhost:5173 after both servers start.'
