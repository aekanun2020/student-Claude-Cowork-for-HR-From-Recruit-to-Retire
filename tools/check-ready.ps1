# Pre-class readiness check for Windows. Read-only: it changes nothing on this PC.
# Run by double-clicking check-ready.bat in the Lab Kit folder.
$ErrorActionPreference = 'SilentlyContinue'
Set-Location (Split-Path -Parent $PSScriptRoot)
$script:pass = 0; $script:warn = 0; $script:fail = 0
function Ok($m)        { Write-Host "  [PASS] $m" -ForegroundColor Green; $script:pass++ }
function Warn($m, $f)  { Write-Host "  [FIX ] $m" -ForegroundColor Yellow; Write-Host "         -> $f"; $script:warn++ }
function Fail($m, $f)  { Write-Host "  [FAIL] $m" -ForegroundColor Red; Write-Host "         -> $f"; $script:fail++ }

Write-Host "== Computer =="
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
if ($ram -ge 16) { Ok "RAM $ram GB" }
elseif ($ram -ge 8) { Warn "RAM $ram GB (works, but close other programs during the labs)" "Close browsers and unused programs before each lab" }
else { Fail "RAM $ram GB is below 8 GB" "Ask the course coordinator about using another computer" }
$drive = (Get-Location).Drive
$free = [math]::Round($drive.Free / 1GB)
if ($free -ge 15) { Ok "Free disk space $free GB" } else { Fail "Free disk space $free GB is below 15 GB" "Free up at least 15 GB" }

Write-Host "== Docker Desktop =="
$dockerOk = $false
if (-not (Get-Command docker)) {
  Fail "Docker Desktop is not installed" "Install from https://www.docker.com/products/docker-desktop/ (needs WSL 2 and admin rights)"
} else {
  docker info *> $null
  if ($LASTEXITCODE -ne 0) {
    Fail "Docker is installed but not running" "Open Docker Desktop, wait until it says 'Engine running', then run this check again"
  } else {
    $dockerOk = $true
    Ok "Docker is running ($((docker --version) -replace ',.*',''))"
    docker compose version *> $null
    if ($LASTEXITCODE -eq 0) { Ok "Docker Compose is available" } else { Fail "docker compose not found" "Update Docker Desktop to the latest version" }
    $dmem = [math]::Round([double](docker info --format '{{.MemTotal}}') / 1GB)
    if ($dmem -ge 4) { Ok "Docker has $dmem GB of memory" }
    else { Warn "Docker has only $dmem GB of memory" "Give Docker/WSL at least 4 GB (Docker Desktop > Settings > Resources)" }
  }
}

Write-Host "== Node.js =="
if (Get-Command node) {
  $nv = [int]((node --version) -replace '^v','' -replace '\..*','')
  if ($nv -ge 18) { Ok "Node.js $(node --version)" } else { Fail "Node.js $(node --version) is older than 18" "Install the LTS version from https://nodejs.org/" }
  if (Get-Command npx) { Ok "npx is available" } else { Fail "npx not found" "Reinstall Node.js from https://nodejs.org/" }
} else {
  Fail "Node.js is not installed" "Install the LTS version from https://nodejs.org/ then open a new window"
}

Write-Host "== Claude Desktop =="
$claudePaths = @("$env:LOCALAPPDATA\AnthropicClaude", "$env:LOCALAPPDATA\Programs\Claude", "$env:ProgramFiles\Claude")
$claudeFound = ($claudePaths | Where-Object { Test-Path $_ }).Count -gt 0
if (-not $claudeFound) { $claudeFound = [bool](Get-AppxPackage -Name '*Claude*') }
if ($claudeFound) { Ok "Claude Desktop is installed" }
else { Warn "Could not find Claude Desktop" "If it is installed, ignore this. Otherwise install from https://claude.ai/download and sign in with a Pro or Team account" }
$cfg = "$env:APPDATA\Claude\claude_desktop_config.json"
# Microsoft Store installs keep the config under Packages (same lookup as tools\connect-claude.js)
if (-not (Test-Path "$env:APPDATA\Claude")) {
  $storeDir = Get-ChildItem "$env:LOCALAPPDATA\Packages" -Directory | Where-Object { $_.Name -match 'claude' -and (Test-Path "$($_.FullName)\LocalCache\Roaming\Claude") } | Select-Object -First 1
  if ($storeDir) { $cfg = "$($storeDir.FullName)\LocalCache\Roaming\Claude\claude_desktop_config.json" }
}
if ((Test-Path $cfg) -and (Select-String -Path $cfg -Pattern '"hr-database"' -Quiet) -and (Select-String -Path $cfg -Pattern '"hr-documents"' -Quiet)) {
  Ok "Claude Desktop is already connected to hr-database and hr-documents"
} else { Write-Host "  [INFO] Claude Desktop is not connected to the lab yet (double-click connect-claude.bat)" }

Write-Host "== Ports =="
$ours = 0
if ($dockerOk) { $ours = @(docker ps --filter name=hr-lab- --format '{{.Names}}').Count }
foreach ($p in 1433, 9000, 8000) {
  $busy = [bool](Get-NetTCPConnection -LocalPort $p -State Listen)
  if (-not $busy) { Ok "Port $p is free" }
  elseif ($ours -gt 0) { Ok "Port $p is used by the running lab" }
  else { Warn "Port $p is used by another program" "Close that program, or ask the instructor to change the port in the .env file" }
}

Write-Host "== Internet =="
foreach ($h in 'registry-1.docker.io', 'mcr.microsoft.com', 'registry.ollama.ai', 'registry.npmjs.org') {
  if ((Test-NetConnection -ComputerName $h -Port 443 -WarningAction SilentlyContinue).TcpTestSucceeded) { Ok "Can reach $h" }
  else { Warn "Cannot reach $h" "Check the internet connection, or ask IT whether the network blocks this site" }
}

Write-Host "== Lab kit =="
if ($ours -gt 0) {
  foreach ($p in 9000, 8000) {
    $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 "http://localhost:$p/health"
    if ($r.Content -match 'healthy') { Ok "Service on port $p is healthy" }
    else { Warn "Service on port $p is not ready yet" "Wait 1-2 minutes and run this check again" }
  }
} elseif ($dockerOk) {
  docker image inspect hr-lab-hr-database hr-lab-hr-documents *> $null
  if ($LASTEXITCODE -eq 0) { Ok "Lab kit is downloaded and built (currently stopped; start it with start.bat)" }
  else { Warn "The lab kit has never been started on this PC" "Double-click start.bat once before class to pre-download about 6 GB" }
}

Write-Host ""
Write-Host "Summary: PASS $($script:pass)   FIX $($script:warn)   FAIL $($script:fail)"
if ($script:fail -gt 0) { Write-Host "NOT READY: fix every [FAIL] item, then run this check again." -ForegroundColor Red; exit 1 }
elseif ($script:warn -gt 0) { Write-Host "Usable, but please fix the [FIX] items before class." -ForegroundColor Yellow; exit 0 }
else { Write-Host "This PC is ready for class." -ForegroundColor Green; exit 0 }
