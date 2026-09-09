param(
  [string]$OutputDir = ".\\public\\rules\\loyalsoldier"
)

$ErrorActionPreference = "Stop"

$sources = @(
  @{ Name = "icloud.yaml";       Url = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release/icloud.txt" }
  @{ Name = "apple.yaml";        Url = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release/apple.txt" }
  @{ Name = "proxy.yaml";        Url = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release/proxy.txt" }
  @{ Name = "direct.yaml";       Url = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release/direct.txt" }
  @{ Name = "private.yaml";      Url = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release/private.txt" }
  @{ Name = "cncidr.yaml";       Url = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release/cncidr.txt" }
  @{ Name = "lancidr.yaml";      Url = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release/lancidr.txt" }
  @{ Name = "applications.yaml"; Url = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release/applications.txt" }
)

New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

foreach ($source in $sources) {
  $target = Join-Path $OutputDir $source.Name
  Invoke-WebRequest -Uri $source.Url -OutFile $target
  Write-Output "synced $($source.Name)"
}

