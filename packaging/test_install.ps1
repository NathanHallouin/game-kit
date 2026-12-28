# Essaie install.ps1 avec les fichiers de dist/, servis en local.
#   packaging/test_install.ps1 [-TouchPath]   (-TouchPath modifie le PATH utilisateur puis le restaure)
param([switch]$TouchPath, [string]$Python = 'python')
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot
$work = Join-Path ([IO.Path]::GetTempPath()) ('gamekit-' + [guid]::NewGuid().ToString('N'))
$site = Join-Path $work 'site'
New-Item -ItemType Directory $site | Out-Null
Copy-Item "$repo/dist/game-windows-x64.exe*" $site
# Comme irm : le script est lu en UTF-8.
$script = [IO.File]::ReadAllText("$repo/install.ps1", [Text.Encoding]::UTF8)
function Check($ok, $what) { if (-not $ok) { throw "ECHEC : $what" }; Write-Host "ok  $what" }

$port = 8765
$server = Start-Process $Python -ArgumentList '-m', 'http.server', $port, '--bind', '127.0.0.1', '--directory', "`"$site`"" -PassThru -WindowStyle Hidden
$key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
$before = $key.GetValue('Path', $null, 'DoNotExpandEnvironmentNames')
$kind = if ($null -ne $before) { $key.GetValueKind('Path') }
$sessionPath = $env:Path
try {
    foreach ($i in 1..50) {
        try { Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:$port/" | Out-Null; break } catch { Start-Sleep -Milliseconds 200 }
    }
    $env:GAMEKIT_INSTALL_URL = "http://127.0.0.1:$port"
    $env:GAMEKIT_INSTALL_DIR = Join-Path $work 'mes programmes'
    $env:GAMEKIT_NO_PATH = if ($TouchPath) { $null } else { '1' }
    $exe = Join-Path $env:GAMEKIT_INSTALL_DIR 'game.exe'
    if ($TouchPath) { $key.SetValue('Path', '%USERPROFILE%\exemple', 'ExpandString') }

    Invoke-Expression $script
    Check (Test-Path $exe) 'installation'
    Set-Content $exe 'ancienne version'
    Invoke-Expression $script
    Check ((Get-Item $exe).Length -gt 1MB) 'la relance met a jour'

    $absolute = $env:GAMEKIT_INSTALL_DIR
    Push-Location $work
    try { $env:GAMEKIT_INSTALL_DIR = 'relatif'; $noPath = $env:GAMEKIT_NO_PATH; $env:GAMEKIT_NO_PATH = '1'; Invoke-Expression $script }
    finally { Pop-Location; $env:GAMEKIT_INSTALL_DIR = $absolute; $env:GAMEKIT_NO_PATH = $noPath }
    Check (Test-Path "$work/relatif/game.exe") 'dossier relatif accepte'

    Set-Content "$site/game-windows-x64.exe.sha256" ('0' * 64)
    Set-Content $exe 'intact'
    $refused = $false
    try { Invoke-Expression $script } catch { $refused = $_.Exception.Message -match 'empreinte' }
    Check $refused 'empreinte fausse refusee'
    Check ((Get-Content $exe) -eq 'intact') 'version precedente conservee'
    Check (@(Get-ChildItem -Force $env:GAMEKIT_INSTALL_DIR).Count -eq 1) 'aucun fichier temporaire laisse'

    if ($TouchPath) {
        $now = $key.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
        Check ($now -eq "%USERPROFILE%\exemple;$env:GAMEKIT_INSTALL_DIR") 'PATH complete une seule fois, variables conservees'
        Check ((Get-Command game).Source -eq $exe) 'game utilisable tout de suite'
    }
}
finally {
    Stop-Process -Id $server.Id -ErrorAction SilentlyContinue
    if ($TouchPath) {
        if ($null -eq $before) { $key.DeleteValue('Path', $false) } else { $key.SetValue('Path', $before, $kind) }
    }
    $key.Close()
    $env:Path = $sessionPath
    $env:GAMEKIT_INSTALL_URL = $env:GAMEKIT_INSTALL_DIR = $env:GAMEKIT_NO_PATH = $null
    Start-Sleep -Milliseconds 300
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue $work
}
