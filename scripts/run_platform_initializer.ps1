param([switch]$SkipEstimate,[switch]$SkipSimulation)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$env:BUND_REPO=$root
$out=Join-Path $root 'artifacts/platform_initializer'
if (-not $SkipEstimate) {
    & python (Join-Path $PSScriptRoot 'estimate_platform_state.py')
    if ($LASTEXITCODE -ne 0) {throw 'State estimation failed'}
}
& python (Join-Path $PSScriptRoot 'sample_platform_states.py')
if ($LASTEXITCODE -ne 0) {throw 'Uncertainty sampling failed'}
if (-not $SkipSimulation) {
    & 'C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe' --project E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm --scriptfile (Join-Path $PSScriptRoot 'inject_platform_state_sdk.py') *> (Join-Path $out 'injection.log')
    $code=$LASTEXITCODE
    $code | Set-Content (Join-Path $out 'native_exit_code.txt')
    if ($code -ne 0) {throw "Native process failed: $code"}
    $report=Get-Content (Join-Path $out 'injection_report.json') -Raw | ConvertFrom-Json
    if (-not $report.success) {throw 'State injection checks failed; inspect injection_report.json'}
}
& python (Join-Path $PSScriptRoot 'verify_platform_initializer.py')
if ($LASTEXITCODE -ne 0) {throw 'Initialization verification failed'}
& python (Join-Path $PSScriptRoot 'evaluate_platform_initializer.py')
if ($LASTEXITCODE -ne 0) {throw 'Development evaluation failed'}
