param([switch]$SkipReference,[switch]$SkipRender,[switch]$SkipDetection,[switch]$SkipInitialize)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$out=Join-Path $root 'artifacts/platform_1000'
$console='C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe'
$source='E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm'
$saved=@{}
foreach($key in @('BUND_REPO','BUND_INIT_OUT','BUND_API_COMPARISON','BUND_TRUTH_CSV')){$saved[$key]=[Environment]::GetEnvironmentVariable($key,'Process')}
function Python-Stage([string]$script){
    & python (Join-Path $PSScriptRoot $script)
    if($LASTEXITCODE -ne 0){throw "Python stage failed: $script"}
}
function Native-Stage([string]$script,[string]$directory,[string]$report){
    & $console --project $source --scriptfile (Join-Path $PSScriptRoot $script) *> (Join-Path $directory ($report+'.log'))
    $code=$LASTEXITCODE;$code|Set-Content (Join-Path $directory ($report+'_exit.txt'))
    $result=Get-Content (Join-Path $directory ($report+'.json')) -Raw|ConvertFrom-Json
    if($code -ne 0 -or -not $result.success){throw "Native stage failed: $script; inspect $report.json"}
}
try {
    $env:BUND_REPO=$root
    if(-not $SkipReference){
        Python-Stage 'prepare_platform_1000.py'
        Native-Stage 'run_platform_1000_reference_sdk.py' $out 'reference_report'
    }
    if(-not $SkipRender){
        Python-Stage 'prepare_platform_1000_render.py'
        & 'G:/Blender/blender.exe' --background --threads 12 --python-exit-code 1 --python (Join-Path $PSScriptRoot 'render_blender_reference.py') -- --engine eevee --layered --camera 02_platform34 --end-frame 100 --data-dir (Join-Path $out 'blender') *> (Join-Path $out 'blender/render.log')
        $code=$LASTEXITCODE;$code|Set-Content (Join-Path $out 'blender/render_exit.txt')
        if($code -ne 0){throw 'Blender dense render failed'}
        & ffmpeg -y -v error -framerate 5 -i (Join-Path $out 'blender/layered/02_platform34/%05d.png') -frames:v 100 -c:v libx264 -crf 19 -pix_fmt yuv420p (Join-Path $out 'blender/02_platform34_blender.mp4')
        if($LASTEXITCODE -ne 0){throw 'Video encoding failed'}
    }
    if(-not $SkipDetection){Python-Stage 'run_platform_1000_detection.py'}
    $env:BUND_INIT_OUT=Join-Path $out 'initializer'
    $env:BUND_API_COMPARISON=Join-Path $out 'comparison.json'
    $env:BUND_TRUTH_CSV=Join-Path $out 'trajectories.csv'
    if(-not $SkipInitialize){
        Python-Stage 'estimate_platform_state.py'
        Python-Stage 'sample_platform_states.py'
        Native-Stage 'inject_platform_state_sdk.py' $env:BUND_INIT_OUT 'injection_report'
    }
    Python-Stage 'verify_platform_initializer.py'
    Python-Stage 'evaluate_platform_initializer.py'
    Python-Stage 'test_platform_causality.py'
    Python-Stage 'summarize_platform_1000.py'
} finally {
    foreach($key in $saved.Keys){[Environment]::SetEnvironmentVariable($key,$saved[$key],'Process')}
}
