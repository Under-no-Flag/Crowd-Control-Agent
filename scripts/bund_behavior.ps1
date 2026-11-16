param(
    [ValidateSet('normal','mixed_controls')][string]$Preset='normal',
    [switch]$SkipBuild,
    [switch]$SkipSimulation,
    [double]$SnapshotTime=1200
)
$ErrorActionPreference='Stop'
$repoRoot=Split-Path -Parent $PSScriptRoot
$env:BUND_REPO=$repoRoot
$env:BUND_BEHAVIOR_PRESET=$Preset
$console='C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe'
$outputRoot=Join-Path $repoRoot 'artifacts/bund_behavior'
$resultRoot=Join-Path $outputRoot $Preset
New-Item -ItemType Directory -Force -Path $resultRoot | Out-Null
function Invoke-NativeStage($script,$project,$reportPath,$logPath) {
    & $console --project $project --scriptfile (Join-Path $PSScriptRoot $script) *> $logPath
    $code=$LASTEXITCODE
    $code | Set-Content ($logPath+'.exit_code.txt')
    if ($code -ne 0) { throw "Native stage failed ($code): $logPath" }
    $report=Get-Content -LiteralPath $reportPath -Raw | ConvertFrom-Json
    if (-not $report.success) { throw "Native validation failed: $reportPath" }
}
if (-not $SkipBuild) {
    & python (Join-Path $PSScriptRoot 'prepare_bund_behavior.py')
    if ($LASTEXITCODE -ne 0) { throw 'Behavior geometry compilation failed' }
    Invoke-NativeStage 'build_bund_behavior_sdk.py' (Join-Path $repoRoot 'artifacts/bund_reference/bund_reference.mm') (Join-Path $outputRoot 'build_report.json') (Join-Path $outputRoot 'build.log')
}
if (-not $SkipSimulation) {
    $runner=if ($Preset -eq 'normal') {'run_bund_behavior_normal_sdk.py'} else {'run_bund_behavior_sdk.py'}
    Invoke-NativeStage $runner (Join-Path $outputRoot 'bund_behavior.mm') (Join-Path $resultRoot 'run_report.json') (Join-Path $resultRoot 'run.log')
}
& python (Join-Path $PSScriptRoot 'verify_bund_behavior.py') --preset $Preset
if ($LASTEXITCODE -ne 0) { throw 'Saved native trajectory verification failed' }
& python (Join-Path $PSScriptRoot 'export_initial_state.py') --directory $resultRoot --time $SnapshotTime
if ($LASTEXITCODE -ne 0) { throw 'Causal snapshot export failed' }
Write-Host "Verified replay: $(Join-Path $resultRoot 'bund_behavior_replay.mm')"
