$ErrorActionPreference = 'Stop'
$csc = 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$gameBin = 'E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\bin\Win64_Shipping_Client'
$src = 'D:\wode\runtime_logger'
$out = Join-Path $src 'build'
New-Item -ItemType Directory -Force -Path $out | Out-Null

& $csc /nologo /optimize+ /target:library /out:"$out\YunyuDiag.dll" `
  /r:"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\System.dll" `
  /r:"C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\v4.8\Facades\netstandard.dll" `
  /r:"$gameBin\TaleWorlds.MountAndBlade.dll" `
  /r:"$gameBin\TaleWorlds.Core.dll" `
  /r:"$gameBin\TaleWorlds.Library.dll" `
  /r:"$gameBin\TaleWorlds.ModuleManager.dll" `
  /r:"$gameBin\TaleWorlds.DotNet.dll" `
  /r:"$gameBin\TaleWorlds.ObjectSystem.dll" `
  "$src\RuntimeLogger.cs" "$src\PopupGuard.cs"
if ($LASTEXITCODE -ne 0) { throw 'compile YunyuDiag.dll failed' }

& $csc /nologo /optimize+ /target:exe /out:"$out\YunyuCrashMonitor.exe" `
  /r:"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\System.dll" `
  "$src\YunyuCrashMonitor.cs"
if ($LASTEXITCODE -ne 0) { throw 'compile YunyuCrashMonitor.exe failed' }

Get-ChildItem $out | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
