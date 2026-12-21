param(
    [int]$Port = 8765,
    [string]$SerialPort,
    [string]$Recording,
    [string]$SchedulerTrace,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$server = Join-Path $PSScriptRoot 'server.py'
$arguments = @($server, '--port', "$Port")
if ($SerialPort) { $arguments += @('--serial-port', $SerialPort) }
if ($Recording) { $arguments += @('--recording', $Recording) }
if ($SchedulerTrace) { $arguments += @('--scheduler-trace', $SchedulerTrace) }
& $Python @arguments
exit $LASTEXITCODE
