param([switch]$SkipBuild, [switch]$SkipSimulation, [switch]$SkipRender)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$env:BUND_REPO = $repoRoot
$console = 'C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe'
$outputRoot = Join-Path $repoRoot 'artifacts/bund_reference'
New-Item -ItemType Directory -Force $outputRoot | Out-Null
function Invoke-Stage($stage, $script, $project) {
    $reportPath = Join-Path $outputRoot ($stage+'_report.json')
    if (Test-Path -LiteralPath $reportPath) { Remove-Item -LiteralPath $reportPath }
    & $console --project $project --scriptfile (Join-Path $PSScriptRoot $script) *> (Join-Path $outputRoot ($stage+'.log'))
    $code = $LASTEXITCODE
    $code | Set-Content (Join-Path $outputRoot ($stage+'_exit_code.txt'))
    $report = Get-Content -LiteralPath $reportPath -Raw | ConvertFrom-Json
    if (-not $report.success) { throw "$stage failed; inspect its report and log" }
    if ($code -ne 0) {
        $expectedCameraCount = (Get-Content -Raw (Join-Path $repoRoot 'config/bund_reference.json') | ConvertFrom-Json).cameras.Count
        if ($stage -eq 'render' -and $code -eq -1073741819 -and $report.clips.Count -eq $expectedCameraCount) {
            Write-Warning 'MassMotion renderer crashed during shutdown after reporting all clips complete. The native exit code is retained. Independent media validation must pass before delivery.'
        } else { throw "$stage exited with code $code" }
    }
}
if (-not $SkipBuild) {
    & python (Join-Path $PSScriptRoot 'prepare_bund_reference.py')
    if ($LASTEXITCODE -ne 0) { throw 'Configuration preparation failed' }
    Invoke-Stage 'build' 'build_bund_reference_sdk.py' 'E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm'
}
if (-not $SkipSimulation) { Invoke-Stage 'run' 'run_bund_reference_sdk.py' (Join-Path $outputRoot 'bund_reference.mm') }
if (-not $SkipRender) { Invoke-Stage 'render' 'render_bund_reference_sdk.py' (Join-Path $outputRoot 'bund_reference.mm') }
& python (Join-Path $PSScriptRoot 'export_initial_state.py')
if ($LASTEXITCODE -ne 0) { throw 'Snapshot export failed' }
& python (Join-Path $PSScriptRoot 'verify_channel_connections.py')
if ($LASTEXITCODE -ne 0) { throw 'Passage connectivity verification failed' }
if (-not $SkipRender) {
    & python (Join-Path $PSScriptRoot 'verify_bund_reference.py')
    if ($LASTEXITCODE -ne 0) { throw 'Output verification failed' }
}
