$ErrorActionPreference = 'Stop'
$port = 8765

$pythonCandidates = @(
    $(Get-Command python -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source),
    $(Get-Command py -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source),
    'C:\Python310\python.exe',
    'C:\Python311\python.exe',
    "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
    'C:\Users\cabre\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1

if (-not $pythonCandidates) {
    Write-Host 'No se encontro Python instalado. Instala Python 3.10+ y vuelve a ejecutar este script.' -ForegroundColor Red
    Write-Host 'Opciones: winget install Python.Python.3.12 o https://www.python.org/downloads/' -ForegroundColor Yellow
    exit 1
}

$pythonPath = $pythonCandidates

Write-Host "Presupuesto Henrricson ejecutandose en http://127.0.0.1:$port/" -ForegroundColor Green
Write-Host 'Deja esta ventana abierta mientras pruebas la aplicacion.' -ForegroundColor Yellow
$env:PORT = $port
& $pythonPath (Join-Path $PSScriptRoot 'server.py')
