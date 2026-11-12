param([switch]$Preview,[ValidateSet('eevee','cycles')][string]$Engine='eevee')
$ErrorActionPreference='Stop'
$repoRoot=Split-Path -Parent $PSScriptRoot
$out=Join-Path $repoRoot 'artifacts/bund_reference/blender'
& python (Join-Path $PSScriptRoot 'prepare_blender_tracks.py')
if ($LASTEXITCODE -ne 0) { throw 'Trajectory preparation failed' }
$renderArgs=@('--background','--threads','12','--python-exit-code','1','--python',(Join-Path $PSScriptRoot 'render_blender_reference.py'),'--','--engine',$Engine,'--layered')
if ($Preview) { $renderArgs+='--preview' }
& 'G:/Blender/blender.exe' @renderArgs *> (Join-Path $out 'render.log')
$exitCode=$LASTEXITCODE
$exitCode | Set-Content (Join-Path $out 'exit_code.txt')
if ($exitCode -ne 0) { throw "Blender exited with $exitCode; inspect render.log" }
if (-not $Preview) {
    & python (Join-Path $PSScriptRoot 'encode_blender_reference.py')
    if ($LASTEXITCODE -ne 0) { throw 'Video encoding or verification failed' }
}
