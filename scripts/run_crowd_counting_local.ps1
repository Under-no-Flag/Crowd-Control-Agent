param(
    [string[]]$Models = @('dm-count', 'mpcount'),
    [string[]]$Scenes = @('low', 'dense'),
    [int[]]$Frames = @(0, 24, 49, 74, 99),
    [int]$TileCore = 768,
    [int]$Halo = 64,
    [int]$MaxSide = 0,
    [string]$Output = 'artifacts/crowd_counting/native_tiled'
)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
$taskEnv = 'D:\Anaconda\envs\Alphapose'
$taskPython = Join-Path $taskEnv 'python.exe'
if (-not (Test-Path -LiteralPath $taskPython)) { throw 'alphapose Python not found' }
$env:PATH = "$taskEnv;$taskEnv\Library\bin;$taskEnv\Scripts;" + $env:PATH
$env:PYTHONNOUSERSITE = '1'
Push-Location $taskRoot
try {
    New-Item -ItemType Directory -Path $Output -Force | Out-Null
    foreach ($taskModel in $Models) {
        & $taskPython -u -s scripts/test_crowd_counting_local.py --model $taskModel --scenes @Scenes --frames @Frames --tile-core $TileCore --halo $Halo --max-side $MaxSide --output $Output 2>&1 | Tee-Object -FilePath (Join-Path $Output "$taskModel.log")
        if ($LASTEXITCODE -ne 0) { throw "$taskModel inference failed with exit code $LASTEXITCODE" }
    }
} finally { Pop-Location }
