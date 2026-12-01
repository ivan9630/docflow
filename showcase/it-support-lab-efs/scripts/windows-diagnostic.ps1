# Diagnostic local en lecture seule : Windows PowerShell 5.1+.
# Ne collecte pas de secrets et ne transmet aucune donnée.
$ErrorActionPreference = 'Stop'
Write-Output '=== IT Support Lab : diagnostic local Windows ==='
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture
Get-CimInstance Win32_ComputerSystem | Select-Object Name, Manufacturer, Model, TotalPhysicalMemory
Get-NetAdapter | Select-Object Name, InterfaceDescription, Status, LinkSpeed
Get-DnsClientServerAddress -AddressFamily IPv4 | Select-Object InterfaceAlias, ServerAddresses
Write-Output '=== Fin du diagnostic (aucune modification) ==='
