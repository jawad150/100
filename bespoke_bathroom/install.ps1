<#
  Bespoke Bathroom UK Social Studio: installer and updater for Windows.

  Install (or reinstall) by double-clicking "Setup Social Studio.cmd", or in PowerShell:
    irm https://raw.githubusercontent.com/jawad150/social-studio/main/install.ps1 | iex

  What it does: installs Node.js if it is missing, downloads the studio from GitHub into
  %LOCALAPPDATA%\SocialStudio, installs its packages and Anthropic's ant sign-in tool,
  asks how to sign in, puts a "Social Studio" icon on the desktop and opens the studio.
  Briefs, the planner, the Brand Brain and settings in the data folder are kept on update.

  The desktop launcher runs this script with -Update once a day to pick up new versions.
#>
param(
  [string]$InstallDir = (Join-Path $env:LOCALAPPDATA 'SocialStudio'),
  [ValidateSet('console', 'plan', '')][string]$Mode = '',
  [switch]$Update,
  [switch]$NoShortcut,  # for testing: leave the desktop icon alone
  [switch]$NoLaunch,    # for testing: do not open the studio at the end
  [string]$Repo = 'jawad150/social-studio',
  [string]$Branch = 'main'
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$headers = @{ 'User-Agent' = 'social-studio-installer' }

function Say([string]$text, [string]$colour = 'Gray') { if (-not $Update) { Write-Host $text -ForegroundColor $colour } }
function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}

Say ''
Say 'Bespoke Bathroom UK - Social Studio setup' 'Yellow'
Say ''

# ---------- 1. Node.js ----------
function Test-Node {
  $node = Get-Command node -ErrorAction SilentlyContinue
  if (-not $node) { return $false }
  $major = [int]((& node -v) -replace '^v(\d+).*', '$1')
  return $major -ge 20
}
if (-not (Test-Node)) {
  if ($Update) { exit 1 }
  Say 'Installing Node.js (LTS). Windows may ask for permission...'
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    & winget install --id OpenJS.NodeJS.LTS -e --silent --accept-package-agreements --accept-source-agreements | Out-Host
    Refresh-Path
  }
  if (-not (Test-Node)) {
    Write-Host 'Node.js could not be installed automatically. Install the LTS version from https://nodejs.org, then run this setup again.' -ForegroundColor Red
    Start-Process 'https://nodejs.org'
    exit 1
  }
}
Say ("Node.js " + (& node -v) + ' found.')

# ---------- 2. Download the studio ----------
$sha = $null
try { $sha = (Invoke-RestMethod "https://api.github.com/repos/$Repo/commits/$Branch" -Headers $headers -TimeoutSec 20).sha } catch { }
$versionFile = Join-Path $InstallDir '.version'
if ($Update -and $sha -and (Test-Path $versionFile) -and ((Get-Content $versionFile -Raw).Trim() -eq $sha)) { exit 0 }

Say 'Downloading the studio from GitHub...'
$tmp = Join-Path ([IO.Path]::GetTempPath()) ("social-studio-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
  $zip = Join-Path $tmp 'studio.zip'
  Invoke-WebRequest "https://codeload.github.com/$Repo/zip/refs/heads/$Branch" -OutFile $zip -Headers $headers -UseBasicParsing
  Expand-Archive $zip -DestinationPath (Join-Path $tmp 'src') -Force
  $src = (Get-ChildItem (Join-Path $tmp 'src') -Directory | Select-Object -First 1).FullName

  # Stop a running studio before replacing its files.
  if (Test-Path (Join-Path $InstallDir 'launch.mjs')) {
    Push-Location $InstallDir; & node launch.mjs --stop | Out-Null; Pop-Location
  }
  New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
  # Program files: everything except data, which belongs to the person using the studio.
  & robocopy $src $InstallDir /E /XD (Join-Path $src 'data') /XF .env /NFL /NDL /NJH /NJS /NP | Out-Null
  if ($LASTEXITCODE -ge 8) { throw "Copying the studio failed (robocopy $LASTEXITCODE)." }
  # Data: only files that are not there yet (first install, or new files in an update).
  & robocopy (Join-Path $src 'data') (Join-Path $InstallDir 'data') /E /XC /XN /XO /NFL /NDL /NJH /NJS /NP | Out-Null
  if ($LASTEXITCODE -ge 8) { throw "Copying the studio data failed (robocopy $LASTEXITCODE)." }
} finally {
  Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
}

# ---------- 3. Packages ----------
Say 'Installing packages (this can take a minute)...'
Push-Location $InstallDir
try {
  & npm.cmd install --omit=dev --no-fund --no-audit --loglevel=error | Out-Null
  if ($LASTEXITCODE -ne 0) { throw 'npm install failed. Check your internet connection and run the setup again.' }
} finally { Pop-Location }

# ---------- 4. Anthropic's ant sign-in tool (for Anthropic Console sign-in) ----------
$antExe = Join-Path $InstallDir 'bin\ant.exe'
if (-not (Test-Path $antExe)) {
  try {
    Say "Installing Anthropic's sign-in tool..."
    $release = Invoke-RestMethod 'https://api.github.com/repos/anthropics/anthropic-cli/releases/latest' -Headers $headers -TimeoutSec 20
    $arch = if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { 'arm64' } else { 'amd64' }
    $asset = $release.assets | Where-Object { $_.name -like "*windows_$arch.zip" } | Select-Object -First 1
    $sums = $release.assets | Where-Object { $_.name -like '*checksums.txt' } | Select-Object -First 1
    $t = Join-Path ([IO.Path]::GetTempPath()) ("ant-" + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $t | Out-Null
    $azip = Join-Path $t $asset.name
    Invoke-WebRequest $asset.browser_download_url -OutFile $azip -Headers $headers -UseBasicParsing
    # The checksum list arrives as bytes (application/octet-stream), so save it and read it as text.
    $sumsFile = Join-Path $t 'checksums.txt'
    Invoke-WebRequest $sums.browser_download_url -OutFile $sumsFile -Headers $headers -UseBasicParsing
    $expected = (Get-Content $sumsFile | Where-Object { $_ -match [regex]::Escape($asset.name) } | Select-Object -First 1) -replace '\s.*$', ''
    $actual = (Get-FileHash $azip -Algorithm SHA256).Hash.ToLower()
    if (-not $expected -or $actual -ne $expected.Trim().ToLower()) { throw 'The download did not match its published checksum.' }
    Expand-Archive $azip -DestinationPath (Join-Path $t 'x') -Force
    New-Item -ItemType Directory -Path (Join-Path $InstallDir 'bin') -Force | Out-Null
    Copy-Item (Join-Path $t 'x\ant.exe') $antExe -Force
    Remove-Item $t -Recurse -Force -ErrorAction SilentlyContinue
  } catch {
    Say ("Anthropic's sign-in tool could not be installed: " + $_.Exception.Message + ' Console sign-in will not work until the setup is run again.') 'DarkYellow'
  }
}

# ---------- 5. How to sign in ----------
$configPath = Join-Path $InstallDir 'data\config.json'
$config = if (Test-Path $configPath) { Get-Content $configPath -Raw | ConvertFrom-Json } else { [pscustomobject]@{} }
$hasMode = $config.PSObject.Properties.Name -contains 'authMode'
if (-not $Update -and ($Mode -or -not $hasMode)) {
  if (-not $Mode) {
    Say ''
    Say 'How should the studio sign in?' 'Yellow'
    Say '  1  Anthropic Console account: for teams, each person signs in with their own login, billed per use (recommended)'
    Say '  2  Your own Claude plan (Pro or Max): personal use on your own computer only'
    $answer = Read-Host 'Type 1 or 2 and press Enter'
    $Mode = if ($answer.Trim() -eq '2') { 'plan' } else { 'console' }
  }
  $config | Add-Member -NotePropertyName authMode -NotePropertyValue $Mode -Force
  # Written without a byte-order mark, which the studio's JSON reader would reject.
  [IO.File]::WriteAllText($configPath, ($config | ConvertTo-Json -Depth 6), (New-Object Text.UTF8Encoding $false))
}

# ---------- 6. Version, desktop icon, open ----------
if ($sha) { Set-Content $versionFile $sha -Encoding ASCII }
Push-Location $InstallDir
try { if (-not $NoShortcut) { & node launch.mjs --shortcut | Out-Null } } finally { Pop-Location }

if (-not $Update -and -not $NoLaunch) {
  Say ''
  Say 'Social Studio is installed.' 'Green'
  Say 'Opening it now. In the studio, press Sign in and follow the two steps.'
  Say 'From now on, double-click the Social Studio icon on your desktop.'
  Start-Process -FilePath "$env:WINDIR\System32\wscript.exe" -ArgumentList ('"' + (Join-Path $InstallDir 'Social Studio.vbs') + '"')
}
exit 0
