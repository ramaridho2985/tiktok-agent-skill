# install.ps1 - pasang tiktok-agent-skill ke Claude Code (Windows)
# Jalankan: klik kanan > Run with PowerShell, atau:  powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = "Stop"
$here   = Split-Path -Parent $MyInvocation.MyCommand.Path
$skills = Join-Path $env:USERPROFILE ".claude\skills"
$prof   = Join-Path $env:USERPROFILE ".claude\tiktok"
New-Item -ItemType Directory -Force -Path $skills, $prof | Out-Null
Get-ChildItem (Join-Path $here "skills") -Directory | ForEach-Object {
    $dest = Join-Path $skills $_.Name
    if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
    Copy-Item $_.FullName $dest -Recurse
    Write-Host "  skill terpasang: $($_.Name)"
}
foreach ($t in "voice.md", "niche.md") {
    $d = Join-Path $prof $t
    if (-not (Test-Path $d)) { Copy-Item (Join-Path $here "templates\$t") $d; Write-Host "  template dibuat: $d" }
    else { Write-Host "  template sudah ada (tidak ditimpa): $d" }
}
Write-Host ""
Write-Host "Selesai. Buka ulang Claude Code, lalu coba:  /tt-script  atau  /tiktok-agent-skill"
Write-Host "Isi profilmu di: $prof\voice.md dan niche.md"
Write-Host "Tool opsional:  pip install -U ""yt-dlp[default,curl-cffi]""   (dan ffmpeg untuk teardown)"
