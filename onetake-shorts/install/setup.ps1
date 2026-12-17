# OneTake Shorts: one-click installer for Windows 10/11 (run INSTALL.bat in the repo root).
# Installs everything the pipeline needs, registers the Claude skill, then runs a self-test.
# Safe to run again: every step is skipped when it is already done.
#   -ModelsFrom <folder>   copy kokoro-v1.0.onnx + voices-v1.0.bin from a folder instead of downloading (~350 MB)
#   -SkipSkill             do not register the skill in %USERPROFILE%\.claude\skills
#   -SkillOnly             only (re)register the Claude skill for this folder
param([string]$ModelsFrom = "", [switch]$SkipSkill, [switch]$SkillOnly)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$Tools = Join-Path $Root '.tools'
New-Item -ItemType Directory -Force $Tools | Out-Null

function Say($m) { Write-Host "`n== $m" -ForegroundColor Cyan }
function Ok($m) { Write-Host "   OK  $m" -ForegroundColor Green }
function Pause-End { if (-not [Console]::IsInputRedirected) { Read-Host 'Press Enter to close' | Out-Null } }
function Fail($m) { Write-Host "   ERROR  $m" -ForegroundColor Red; Pause-End; exit 1 }
function Refresh-Path {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ';' + "$env:LOCALAPPDATA\Microsoft\WinGet\Links"
}
function Has-Winget { return [bool](Get-Command winget -ErrorAction SilentlyContinue) }

Write-Host "OneTake Shorts installer   project: $Root" -ForegroundColor Yellow

if (-not $SkillOnly) {
# ---------------------------------------------------------------- 1. Python 3.11
Say 'Python 3.11'
function Find-Py311 {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        try { $p = (& py -3.11 -c "import sys; print(sys.executable)" 2>$null); if ($LASTEXITCODE -eq 0 -and $p) { return $p.Trim() } } catch {}
    }
    foreach ($c in @("$env:LOCALAPPDATA\Programs\Python\Python311\python.exe", "C:\Program Files\Python311\python.exe")) { if (Test-Path $c) { return $c } }
    return $null
}
$Py = Find-Py311
if (-not $Py) {
    if (-not (Has-Winget)) { Fail 'Python 3.11 not found and winget is missing. Install Python 3.11 from python.org, then run INSTALL.bat again.' }
    Write-Host '   installing Python 3.11 with winget...'
    winget install -e --id Python.Python.3.11 --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Host
    Refresh-Path
    $Py = Find-Py311
    if (-not $Py) { Fail 'Python 3.11 install did not finish. Run INSTALL.bat again.' }
}
Ok $Py

# ---------------------------------------------------------------- 2. ffmpeg
Say 'ffmpeg'
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    if (-not (Has-Winget)) { Fail 'ffmpeg not found and winget is missing. Install ffmpeg and add it to PATH, then run again.' }
    Write-Host '   installing ffmpeg with winget...'
    winget install -e --id Gyan.FFmpeg --silent --accept-package-agreements --accept-source-agreements | Out-Host
    Refresh-Path
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Fail 'ffmpeg installed but not on PATH yet. Close this window, open INSTALL.bat again.' }
}
Ok ((& ffmpeg -hide_banner -version | Select-Object -First 1))

# ---------------------------------------------------------------- 3. Python environments
function Make-Env($name, $req) {
    $dir = Join-Path $Tools $name
    $exe = Join-Path $dir 'Scripts\python.exe'
    if (-not (Test-Path $exe)) { & $Py -m venv $dir; if ($LASTEXITCODE) { Fail "could not create $name" } }
    Write-Host "   pip install into $name (first time downloads a few hundred MB)..."
    & $exe -m pip install --disable-pip-version-check -q --upgrade pip | Out-Null
    & $exe -m pip install --disable-pip-version-check -q -r (Join-Path $PSScriptRoot $req)
    if ($LASTEXITCODE) { Fail "pip install failed for $name" }
    Ok "$name ready"
}
Say 'Render environment (Blender bpy, numpy, moderngl, Pillow)'
Make-Env 'py-render' 'requirements-render.txt'
Say 'Voice environment (Kokoro TTS, offline)'
Make-Env 'py-voice' 'requirements-voice.txt'

# ---------------------------------------------------------------- 4. Voice model files
Say 'Voice model files'
$Models = Join-Path $Tools 'models'
New-Item -ItemType Directory -Force $Models | Out-Null
$base = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0'
foreach ($f in @(@('kokoro-v1.0.onnx', 300MB), @('voices-v1.0.bin', 20MB))) {
    $dst = Join-Path $Models $f[0]
    if ((Test-Path $dst) -and ((Get-Item $dst).Length -gt $f[1])) { Ok "$($f[0]) already there"; continue }
    $src = if ($ModelsFrom) { Join-Path $ModelsFrom $f[0] } else { '' }
    if ($src -and (Test-Path $src)) { Copy-Item $src $dst -Force; Ok "$($f[0]) copied" }
    else {
        Write-Host "   downloading $($f[0])..."
        Invoke-WebRequest -Uri "$base/$($f[0])" -OutFile $dst
        if ((Get-Item $dst).Length -lt $f[1]) { Fail "$($f[0]) download incomplete; run again" }
        Ok "$($f[0]) downloaded"
    }
}

}
# ---------------------------------------------------------------- 5. Claude skill
if (-not $SkipSkill) {
    Say 'Claude skill'
    $skillDir = Join-Path $env:USERPROFILE '.claude\skills\onetake-shorts'
    New-Item -ItemType Directory -Force $skillDir | Out-Null
    $txt = Get-Content (Join-Path $Root 'onetake-shorts\SKILL.md') -Raw -Encoding UTF8
    $i = $txt.IndexOf('---', 3) + 3
    $note = "`n`n> **Installed copy.** The OneTake project on this machine is ``$Root``. Work inside that folder: read its ``CLAUDE.md`` first," +
            " and run every command from there (tools are in ``$Root\.tools``).`n"
    [IO.File]::WriteAllText((Join-Path $skillDir 'SKILL.md'), $txt.Substring(0, $i) + $note + $txt.Substring($i), (New-Object Text.UTF8Encoding $false))
    Ok "skill registered: $skillDir"
}

if ($SkillOnly) { exit 0 }
# ---------------------------------------------------------------- 6. Self-test
Say 'Self-test'
& (Join-Path $Tools 'py-render\Scripts\python.exe') (Join-Path $Root 'onetake-shorts\scripts\make.py') selftest
if ($LASTEXITCODE) { Fail 'self-test failed (see above)' }

Write-Host "`nALL SET. Open Claude Code in:`n   $Root`nand say:  ""Make the next OneTake episode""   (Claude pitches 5 topics first)." -ForegroundColor Green
Pause-End
