<#
.SYNOPSIS
    Regenera los cuadros WebP del hero con scroll (escritorio y móvil) tras re-exportar Video1.mp4 desde Twinmotion.
.DESCRIPTION
    Flujo esperado antes de ejecutar este script:
      1. Abrir build/twinmotion/residencia_altos.tm en Twinmotion.
      2. Recargar build/twinmotion/residencia_twinmotion.glb.
      3. Exportar el nuevo video como build/twinmotion/Video1.mp4 (1920x1080, ~36 s).
      4. Ejecutar este script: .\docs\video\actualizar_tras_twinmotion.ps1
#>
[CmdletBinding()]
param(
    [string]$VideoPath = "",
    [double]$Inicio = 0.4,
    [double]$Fin = 35.8,
    [int]$Cuadros = 120,
    [switch]$Forzar
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if ([string]::IsNullOrWhiteSpace($VideoPath)) {
    $VideoPath = Join-Path $RepoRoot "build\twinmotion\Video1.mp4"
}
$GlbTwinmotion = Join-Path $RepoRoot "build\twinmotion\residencia_twinmotion.glb"
$FramesScript  = Join-Path $PSScriptRoot "frames_hero.py"
$HeroDir       = Join-Path $RepoRoot "web\public\hero"

if (-not (Test-Path $VideoPath)) {
    throw "No se encontró el video de Twinmotion en: $VideoPath"
}
if (-not (Test-Path $FramesScript)) {
    throw "No se encontró frames_hero.py en: $FramesScript"
}

$videoInfo = Get-Item $VideoPath
if ((Test-Path $GlbTwinmotion) -and -not $Forzar) {
    $glbInfo = Get-Item $GlbTwinmotion
    if ($videoInfo.LastWriteTime -lt $glbInfo.LastWriteTime) {
        $warnMsg = ("Video1.mp4 ({0}) es anterior a residencia_twinmotion.glb ({1}). " +
                    "¿Ya recargaste el GLB en Twinmotion y exportaste el nuevo Video1.mp4? " +
                    "Usa -Forzar si deseas continuar de todos modos.") -f $videoInfo.LastWriteTime, $glbInfo.LastWriteTime
        Write-Warning $warnMsg
        exit 2
    }
}

$ffprobe = Get-Command ffprobe -ErrorAction SilentlyContinue
if ($ffprobe) {
    $durRaw = & ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 $VideoPath
    $dur = 0.0
    if ([double]::TryParse(($durRaw | Out-String).Trim(), [System.Globalization.NumberStyles]::Float, [System.Globalization.CultureInfo]::InvariantCulture, [ref]$dur)) {
        Write-Host ("Video detectado: {0} ({1:N2} s, {2:N2} MB)" -f $VideoPath, $dur, ($videoInfo.Length / 1MB))
        if ($Fin -gt ($dur - 0.15)) {
            $Fin = [math]::Round([math]::Max($Inicio + 0.1, $dur - 0.2), 2)
            Write-Warning "Se ajustó -Fin a $Fin s para coincidir con la duración real del video ($dur s)."
        }
    }
}

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command python3 -ErrorAction SilentlyContinue }
if (-not $python) { throw "No se encontró Python en PATH." }

foreach ($sub in @("d", "m")) {
    $subDir = Join-Path $HeroDir $sub
    if (Test-Path $subDir) {
        Get-ChildItem -Path $subDir -Filter "*.webp" -File | Remove-Item -Force
    }
}

Push-Location $RepoRoot
try {
    $inicioStr = $Inicio.ToString([System.Globalization.CultureInfo]::InvariantCulture)
    $finStr    = $Fin.ToString([System.Globalization.CultureInfo]::InvariantCulture)
    Write-Host "Ejecutando frames_hero.py ($Inicio s -> $Fin s, $Cuadros cuadros)..."
    & $python.Source $FramesScript $VideoPath $inicioStr $finStr $Cuadros
    if ($LASTEXITCODE -ne 0) {
        throw "frames_hero.py finalizó con código de error $LASTEXITCODE"
    }
}
finally {
    Pop-Location
}

$dirD = @(Get-ChildItem (Join-Path $HeroDir "d") -Filter "*.webp" -File -ErrorAction SilentlyContinue | Where-Object { $_.Length -gt 0 } | Sort-Object Name)
$dirM = @(Get-ChildItem (Join-Path $HeroDir "m") -Filter "*.webp" -File -ErrorAction SilentlyContinue | Where-Object { $_.Length -gt 0 } | Sort-Object Name)

if ($dirD.Count -ne $Cuadros -or $dirM.Count -ne $Cuadros) {
    throw ("Conteo inesperado de cuadros WebP válidos (Length > 0): d={0}, m={1} (esperados: {2})" -f $dirD.Count, $dirM.Count, $Cuadros)
}

$totalMB = (($dirD + $dirM | Measure-Object -Property Length -Sum).Sum) / 1MB
Write-Host ("OK: {0} cuadros en web/public/hero/d y {1} cuadros en web/public/hero/m ({2:N2} MB totales)." -f $dirD.Count, $dirM.Count, $totalMB)
Write-Host "Siguientes pasos:"
Write-Host "  1. Recompilar el sitio estático: cd web; npm run build"
Write-Host "  2. Re-montar build/video/residencia-altos-english.mp4 con el nuevo Video1.mp4."