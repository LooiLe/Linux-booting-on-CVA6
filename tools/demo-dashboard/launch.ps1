param(
    [int]$Port = 8765,
    [string]$SerialPort,
    [string]$Recording,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$server = Join-Path $PSScriptRoot 'server.py'
$arguments = @($server, '--port', "$Port")
if ($SerialPort) { $arguments += @('--serial-port', $SerialPort) }
if ($Recording) { $arguments += @('--recording', $Recording) }
& $Python @arguments
exit $LASTEXITCODE
