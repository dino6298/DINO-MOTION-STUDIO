# DINO Motion Studio: minimal, read-only, loopback-only HTTP server.
$ErrorActionPreference = 'Stop'
$root = Join-Path $PSScriptRoot 'app'
$port = 8765
$routes = @{'/'='index.html';'/index.html'='index.html';'/engine.js'='engine.js';'/ui.js'='ui.js';'/style.css'='style.css';'/guide.html'='guide.html'}
$types = @{'.html'='text/html; charset=utf-8';'.js'='application/javascript; charset=utf-8';'.css'='text/css; charset=utf-8'}
$listener = New-Object System.Net.Sockets.TcpListener([System.Net.IPAddress]::Loopback,$port)
try { $listener.Start() } catch { Write-Host 'Port 8765 is busy. Close other server or run START.bat.'; exit 1 }
Write-Host "DINO Motion Studio: http://127.0.0.1:$port/ — Ctrl+C to close."
Start-Process "http://127.0.0.1:$port/"
try {
 while ($true) {
  $client=$listener.AcceptTcpClient()
  try {
   $client.ReceiveTimeout=3000; $client.SendTimeout=3000
   $stream=$client.GetStream()
   $reader=New-Object System.IO.StreamReader($stream,[System.Text.Encoding]::ASCII,$false,1024,$true)
   $line=$reader.ReadLine()
   $headers=0
   do {$h=$reader.ReadLine();$headers++} while ($h -and $headers -lt 64)
   $status='404 Not Found';$type='text/plain; charset=utf-8';$bytes=[Text.Encoding]::UTF8.GetBytes('Not found')
   if ($line -match '^GET ([^ ]+) HTTP/1\.[01]$') {
    $path=($Matches[1] -split '\?',2)[0]
    if ($routes.ContainsKey($path)) {
     $file=Join-Path $root $routes[$path]
     $bytes=[IO.File]::ReadAllBytes($file);$type=$types[[IO.Path]::GetExtension($file)];$status='200 OK'
    }
   }
   $head="HTTP/1.1 $status`r`nContent-Type: $type`r`nContent-Length: $($bytes.Length)`r`nConnection: close`r`nCache-Control: no-store`r`nX-Content-Type-Options: nosniff`r`n`r`n"
   $b=[Text.Encoding]::ASCII.GetBytes($head);$stream.Write($b,0,$b.Length);$stream.Write($bytes,0,$bytes.Length)
  } catch { } finally { $client.Close() }
 }
} finally { $listener.Stop() }
