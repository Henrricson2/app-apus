$ErrorActionPreference = 'Stop'
$appRoot = Join-Path $PSScriptRoot 'app'
$port = 8765

$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if ($pythonCommand) {
    $pythonPath = $pythonCommand.Source
} else {
    $pythonPath = 'C:\Users\cabre\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
}

if (-not (Test-Path $pythonPath)) {
    Write-Host 'No se encontro Python. Instala Python o usa el entorno de Codex.' -ForegroundColor Red
    exit 1
}

Write-Host "Presupuesto Henrricson ejecutandose en http://127.0.0.1:$port/" -ForegroundColor Green
Write-Host 'Deja esta ventana abierta mientras pruebas la aplicacion.' -ForegroundColor Yellow
& $pythonPath -m http.server $port --directory $appRoot
