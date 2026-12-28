# Installe ou met à jour game-kit pour l'utilisateur courant, sans droits administrateur :
#   irm https://raw.githubusercontent.com/NathanHallouin/game-kit/main/install.ps1 | iex
# Réglages : GAMEKIT_INSTALL_DIR (dossier), GAMEKIT_NO_PATH=1 (ne pas modifier le PATH),
#            GAMEKIT_INSTALL_URL (source des fichiers).
& {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'  # la barre de progression ralentit fortement PowerShell 5
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

    $file = 'game-windows-x64.exe'
    $url = if ($env:GAMEKIT_INSTALL_URL) { $env:GAMEKIT_INSTALL_URL } else { 'https://github.com/NathanHallouin/game-kit/releases/latest/download' }
    $dir = if ($env:GAMEKIT_INSTALL_DIR) { $env:GAMEKIT_INSTALL_DIR } else { Join-Path $env:LOCALAPPDATA 'Programs\game-kit' }
    $dir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($dir)  # accepte un chemin relatif
    $exe = Join-Path $dir 'game.exe'
    $tmp = Join-Path $dir ('.game-' + [guid]::NewGuid().ToString('N') + '.exe')

    if (-not [Environment]::Is64BitOperatingSystem) { throw 'Installation : Windows 64 bits est requis.' }

    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    try {
        Write-Host 'Téléchargement de game...'
        Invoke-WebRequest -UseBasicParsing "$url/$file" -OutFile $tmp
        Invoke-WebRequest -UseBasicParsing "$url/$file.sha256" -OutFile "$tmp.sha256"
        $expected = ((Get-Content -Raw "$tmp.sha256").Trim() -split '\s+')[0]
        # .NET plutôt que Get-FileHash, introuvable quand PowerShell 5 est lancé depuis PowerShell 7.
        $sha = [Security.Cryptography.SHA256]::Create()
        $actual = [BitConverter]::ToString($sha.ComputeHash([IO.File]::ReadAllBytes($tmp))) -replace '-', ''
        if ($actual -ne $expected) { throw 'Installation : le fichier reçu est abîmé (empreinte différente). Relance la commande.' }
        $version = & $tmp --version
        if ($LASTEXITCODE -ne 0) { throw 'Installation : game ne démarre pas. Un antivirus le bloque peut-être.' }
        try { Move-Item -Force $tmp $exe }
        catch { throw "Installation : impossible de remplacer $exe. Ferme les commandes game en cours, puis relance." }
    }
    finally {
        Remove-Item -Force -ErrorAction SilentlyContinue $tmp, "$tmp.sha256"
    }

    if (-not $env:GAMEKIT_NO_PATH) {
        # Le registre directement : SetEnvironmentVariable figerait les %VARIABLES% déjà présentes dans le PATH.
        $key = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey('Environment')
        try {
            $path = [string]$key.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
            $known = $path -split ';' | ForEach-Object { [Environment]::ExpandEnvironmentVariables($_).TrimEnd('\') }
            if ($known -notcontains $dir.TrimEnd('\')) {
                $new = (@($path.TrimEnd(';'), $dir) | Where-Object { $_ }) -join ';'
                $key.SetValue('Path', $new, 'ExpandString')
                # Prévient Windows, pour que les nouveaux terminaux voient le changement.
                [Environment]::SetEnvironmentVariable('GAMEKIT_REFRESH', $null, 'User')
            }
        }
        finally { $key.Close() }
        if (($env:Path -split ';') -notcontains $dir) { $env:Path = "$env:Path;$dir" }
    }

    Write-Host "$version installé dans $dir"
    Write-Host 'Ensuite :  game setup   puis   game new mon-jeu'
}
