<#
.SYNOPSIS
    Bootstrap installer for quiz-while-i-work (no clone needed).

.DESCRIPTION
    Downloads install.py to a temp file and runs it against the current
    directory (or -Target). All extra args are forwarded to install.py.

.EXAMPLE
    # one-liner from your repo root:
    irm https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main/install.ps1 | iex

.EXAMPLE
    # with arguments:
    .\install.ps1 --platform vscode
#>
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Args
)

$ErrorActionPreference = 'Stop'

$repoRaw = 'https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main'
$installerUrl = "$repoRaw/install.py"

$python = (Get-Command python -ErrorAction SilentlyContinue) ??
          (Get-Command python3 -ErrorAction SilentlyContinue)
if (-not $python) {
    Write-Error 'Python 3.8+ is required but was not found on PATH.'
    exit 1
}

$tmp = Join-Path ([System.IO.Path]::GetTempPath()) "qwiw-install-$([guid]::NewGuid()).py"
try {
    Write-Host "Downloading installer..." -ForegroundColor Cyan
    Invoke-WebRequest -Uri $installerUrl -OutFile $tmp -UseBasicParsing

    # When run standalone the installer fetches the skill from its SKILL_URL.
    & $python.Source $tmp @Args
    exit $LASTEXITCODE
}
finally {
    Remove-Item -Force -ErrorAction SilentlyContinue $tmp
}
