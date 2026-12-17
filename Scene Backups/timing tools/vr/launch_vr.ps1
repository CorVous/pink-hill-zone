param([string]$World, [int]$W = 1600, [int]$H = 900)
# One VR VRChat client on a local .vrcw (SteamVR running), no recording.
$before = @(Get-Process VRChat -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
$roomId = (Get-Random -Minimum 1000000000 -Maximum 2147483647).ToString()
$url = "create?roomId=$roomId&hidden=true&name=Profile&url=file:///" + ($World -replace '\\', '/' -replace ' ', '%20')
$vrc = "C:\Program Files (x86)\Steam\steamapps\common\VRChat\VRChat.exe"
Start-Process -FilePath $vrc -ArgumentList @("--url=$url", "--profile=0", "--enable-debug-gui", "--enable-sdk-log-levels") -WorkingDirectory (Split-Path $vrc) | Out-Null
Start-Sleep -Seconds 15
$p = Get-Process VRChat | Where-Object { $before -notcontains $_.Id } | Select-Object -First 1
if (-not $p) { "no client"; exit 1 }
"pid $($p.Id)"
