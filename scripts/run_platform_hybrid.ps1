param([switch]$RefreshCounts,[switch]$SkipSimulation,[ValidateSet('dm-count','baidu-roi')][string]$CountSource='dm-count',[ValidateSet('density','uniform')][string]$PositionSource='density')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
if($CountSource -eq 'dm-count' -and $PositionSource -eq 'density'){
    if($RefreshCounts -and $SkipSimulation){throw 'New count observations require a new native run; remove -SkipSimulation'}
    if($RefreshCounts -or -not(Test-Path (Join-Path $root 'artifacts/platform_dmcount/state_ensemble.json'))){
        & $PSCommandPath -CountSource dm-count -PositionSource uniform -RefreshCounts:$RefreshCounts
    }
    & (Join-Path $PSScriptRoot 'run_dmcount_density.ps1') -SkipSimulation:$SkipSimulation
    return
}
$out=Join-Path $root $(if($CountSource -eq 'dm-count'){'artifacts/platform_dmcount'}else{'artifacts/platform_hybrid'})
$saved=@{}
foreach($key in @('BUND_REPO','BUND_INIT_OUT','BUND_INIT_SMOKE_REPORT','HYBRID_OUTPUT_DIR','HYBRID_COUNT_SOURCE')){$saved[$key]=[Environment]::GetEnvironmentVariable($key,'Process')}
function Python-Stage([string]$script,[string[]]$Arguments=@()){
    & python (Join-Path $PSScriptRoot $script) @Arguments
    if($LASTEXITCODE -ne 0){throw "Python stage failed: $script"}
}
try {
    $env:HYBRID_OUTPUT_DIR=$out;$env:HYBRID_COUNT_SOURCE=$CountSource
    if($RefreshCounts -and $SkipSimulation){throw 'New count observations require a new native run; remove -SkipSimulation'}
    if(-not $SkipSimulation){
        New-Item -ItemType Directory -Force $out|Out-Null
        if($CountSource -eq 'dm-count'){
            $inferenceReport=Join-Path $out 'inference/dm-count/report.json'
            if($RefreshCounts -or -not (Test-Path $inferenceReport)){
                $modelConfig=Get-Content (Join-Path $root 'config/platform_dmcount.json') -Raw|ConvertFrom-Json
                $modelPython=$modelConfig.python;$modelEnv=Split-Path -Parent $modelPython;$modelFrames=@($modelConfig.frame_indices)
                if(-not(Test-Path $modelPython)){throw 'AGENTS.md requires the alphapose interpreter for DM-Count inference'}
                $priorPath=$env:PATH;$priorNoUser=$env:PYTHONNOUSERSITE
                try {
                    $env:PATH="$modelEnv;$modelEnv/Library/bin;$modelEnv/Scripts;"+$env:PATH;$env:PYTHONNOUSERSITE='1'
                    & $modelPython -u -s (Join-Path $PSScriptRoot 'test_crowd_counting_local.py') --model dm-count --scenes dense --frames @modelFrames --tile-core $modelConfig.tile_core --halo $modelConfig.halo --max-side $modelConfig.max_side --output artifacts/platform_dmcount/inference *> (Join-Path $out 'inference.log')
                    if($LASTEXITCODE -ne 0){throw 'Local DM-Count inference failed'}
                } finally {$env:PATH=$priorPath;$env:PYTHONNOUSERSITE=$priorNoUser}
            }
            Python-Stage 'prepare_dmcount_hybrid_counts.py'
        } elseif($RefreshCounts -or -not (Test-Path (Join-Path $out 'count_report.json'))){
            $archive=Join-Path $out ('observation_history/'+(Get-Date -Format 'yyyyMMdd_HHmmss'))
            New-Item -ItemType Directory -Force $archive|Out-Null
            foreach($name in @('count_responses.jsonl','coarse_count_responses.jsonl','count_report.json','coarse_count_report.json','hybrid_initial_state.json','summary.json')){
                $sourceFile=Join-Path $out $name
                if(Test-Path -LiteralPath $sourceFile){Copy-Item -LiteralPath $sourceFile -Destination (Join-Path $archive $name)}
            }
            Python-Stage 'run_baidu_hybrid_counts.py' @('--coarse')
            Python-Stage 'run_baidu_hybrid_counts.py'
        }
        $countReports=if($CountSource -eq 'dm-count'){@('count_report.json')}else{@('count_report.json','coarse_count_report.json')}
        foreach($name in $countReports){
            $report=Get-Content (Join-Path $out $name) -Raw|ConvertFrom-Json
            if(-not $report.success){throw "Invalid cached observations: $name"}
        }
        Python-Stage 'hybrid_geometry.py'
        Python-Stage 'build_platform_hybrid_state.py'
        Python-Stage 'sample_platform_hybrid.py'
        Python-Stage 'test_platform_hybrid_causality.py'
        Python-Stage 'verify_platform_hybrid.py' @('--static-only')
        $env:BUND_REPO=$root;$env:BUND_INIT_OUT=$out
        $env:BUND_INIT_SMOKE_REPORT=Join-Path $root 'artifacts/platform_1000/initializer/first_injection_failed.json'
        & 'C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe' --project E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm --scriptfile (Join-Path $PSScriptRoot 'inject_platform_state_sdk.py') *> (Join-Path $out 'native_pipeline.log')
        $code=$LASTEXITCODE;$code|Set-Content (Join-Path $out 'native_pipeline_exit.txt')
        $report=Get-Content (Join-Path $out 'injection_report.json') -Raw|ConvertFrom-Json
        if($code -ne 0 -or -not $report.success){throw 'Native hybrid initialization failed; inspect injection_report.json'}
    } else {
        Python-Stage 'test_platform_hybrid_causality.py'
    }
    Python-Stage 'verify_platform_hybrid.py'
    if($CountSource -eq 'dm-count'){Python-Stage 'evaluate_platform_dmcount.py'}else{Python-Stage 'evaluate_platform_hybrid.py'}
} finally {
    foreach($key in $saved.Keys){[Environment]::SetEnvironmentVariable($key,$saved[$key],'Process')}
}
