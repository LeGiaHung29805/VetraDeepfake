param(
    [string]$Clip = (Join-Path $PSScriptRoot '../example/probe.mp4'),
    [string]$Models = (Join-Path $PSScriptRoot 'models'),
    [string]$Python = 'python',
    [string]$Report = '',
    [int]$Fps = 2
)
$ErrorActionPreference = 'Stop'
$dest = Join-Path $PSScriptRoot ('runs/clip_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff'))
$parameters = @('-B',(Join-Path $PSScriptRoot 'pipeline.py'),'analyze','--clip',$Clip,'--models',$Models,'--out',$dest,'--xai','--fps',$Fps,'--batch',1)
if ($Report) { $parameters += @('--report',$Report) }
& $Python @parameters
if ($LASTEXITCODE -ne 0) { throw 'Analysis failed. Check the model directory, Python environment and FFmpeg.' }
Write-Output (Join-Path $dest 'clip.json')

