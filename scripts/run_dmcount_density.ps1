param([switch]$SkipSimulation)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$out=Join-Path $root 'artifacts/platform_dmcount_density'
$saved=@{}
foreach($key in @('BUND_REPO','BUND_INIT_OUT','BUND_INIT_SMOKE_REPORT','HYBRID_OUTPUT_DIR','HYBRID_COUNT_SOURCE')){$saved[$key]=[Environment]::GetEnvironmentVariable($key,'Process')}
function Python-Stage([string]$script,[string[]]$Arguments=@()){
    & python (Join-Path $PSScriptRoot $script) @Arguments
    if($LASTEXITCODE -ne 0){throw "Python stage failed: $script"}
}
try {
    $env:HYBRID_OUTPUT_DIR=$out;$env:HYBRID_COUNT_SOURCE='dm-count'
    if(-not $SkipSimulation){
        Python-Stage 'sample_dmcount_density.py'
        Python-Stage 'test_platform_hybrid_causality.py'
        Python-Stage 'verify_platform_hybrid.py' @('--static-only')
        $env:BUND_REPO=$root;$env:BUND_INIT_OUT=$out
        $env:BUND_INIT_SMOKE_REPORT=Join-Path $root 'artifacts/platform_1000/initializer/first_injection_failed.json'
        & 'C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe' --project E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm --scriptfile (Join-Path $PSScriptRoot 'inject_platform_state_sdk.py') *> (Join-Path $out 'native_pipeline.log')
        $code=$LASTEXITCODE;$code|Set-Content (Join-Path $out 'native_pipeline_exit.txt')
        $report=Get-Content (Join-Path $out 'injection_report.json') -Raw|ConvertFrom-Json
        if($code -ne 0 -or -not $report.success){throw 'Density-weighted native initialization failed; inspect injection_report.json'}
    } else {Python-Stage 'test_platform_hybrid_causality.py'}
    Python-Stage 'verify_platform_hybrid.py'
    Python-Stage 'verify_dmcount_density.py'
    # Image-density evaluation follows AGENTS.md and uses the alphapose interpreter.
    $modelPython='D:/Anaconda/envs/Alphapose/python.exe';$modelEnv=Split-Path -Parent $modelPython
    $priorPath=$env:PATH;$priorNoUser=$env:PYTHONNOUSERSITE
    try {
        $env:PATH="$modelEnv;$modelEnv/Library/bin;$modelEnv/Scripts;"+$env:PATH;$env:PYTHONNOUSERSITE='1'
        & $modelPython -u -s (Join-Path $PSScriptRoot 'evaluate_dmcount_three_layers.py')
        if($LASTEXITCODE -ne 0){throw 'Three-layer evaluation failed'}
    } finally {$env:PATH=$priorPath;$env:PYTHONNOUSERSITE=$priorNoUser}
} finally {foreach($key in $saved.Keys){[Environment]::SetEnvironmentVariable($key,$saved[$key],'Process')}}
