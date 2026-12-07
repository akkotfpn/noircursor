param([string]$Tamanho)
# Noir Compacto - instalador de cursores (somente para o usuario atual, sem administrador)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$tamanhos = @('Small', 'Regular', 'Medium', 'High')

$papeis = [ordered]@{
    'Arrow'       = 'pointer.cur'
    'Help'        = 'help.cur'
    'AppStarting' = 'working.ani'
    'Wait'        = 'busy.ani'
    'Crosshair'   = 'precision.cur'
    'IBeam'       = 'text.cur'
    'NWPen'       = 'handwriting.cur'
    'No'          = 'unavailable.cur'
    'SizeNS'      = 'vert.cur'
    'SizeWE'      = 'horz.cur'
    'SizeNWSE'    = 'dgn1.cur'
    'SizeNESW'    = 'dgn2.cur'
    'SizeAll'     = 'move.cur'
    'UpArrow'     = 'alternate.cur'
    'Hand'        = 'link.cur'
    'Pin'         = 'pin.cur'
    'Person'      = 'person.cur'
}

Add-Type -Namespace Noir -Name Native -MemberDefinition @'
[DllImport("user32.dll", SetLastError = true)]
public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, System.IntPtr pvParam, uint fWinIni);
'@
function Aplicar-Cursores { [void][Noir.Native]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x03) }

$chave = 'HKCU:\Control Panel\Cursors'

if (-not $Tamanho) {
    Write-Host ''
    Write-Host '  Noir Compacto - cursores' -ForegroundColor Cyan
    Write-Host '  ------------------------'
    Write-Host '  1) Small    (bem pequeno)'
    Write-Host '  2) Regular  (tamanho padrao do Windows)'
    Write-Host '  3) Medium'
    Write-Host '  4) High     (maior)'
    Write-Host '  5) Restaurar os cursores padrao do Windows'
    Write-Host ''
    $op = Read-Host '  Escolha uma opcao (1-5)'
    switch ($op) {
        '1' { $Tamanho = 'Small' } '2' { $Tamanho = 'Regular' } '3' { $Tamanho = 'Medium' } '4' { $Tamanho = 'High' }
        '5' { $Tamanho = 'Restaurar' }
        default { Write-Host '  Opcao invalida.' -ForegroundColor Red; exit 1 }
    }
}

if ($Tamanho -eq 'Restaurar') {
    if (-not (Test-Path $chave)) { New-Item -Path $chave -Force | Out-Null }
    foreach ($p in $papeis.Keys) { New-ItemProperty -Path $chave -Name $p -Value '' -PropertyType ExpandString -Force | Out-Null }
    Set-ItemProperty -Path $chave -Name '(default)' -Value ''
    New-ItemProperty -Path $chave -Name 'Scheme Source' -Value 0 -PropertyType DWord -Force | Out-Null
    Aplicar-Cursores
    Write-Host ''
    Write-Host '  Cursores padrao do Windows restaurados.' -ForegroundColor Green
    exit 0
}

if ($tamanhos -notcontains $Tamanho) { Write-Host "  Tamanho invalido: $Tamanho" -ForegroundColor Red; exit 1 }

# copia os arquivos para uma pasta fixa do usuario, assim a pasta de Downloads pode ser movida ou apagada
$destBase = Join-Path $env:LOCALAPPDATA 'Noir Compacto'
foreach ($t in $tamanhos) {
    $src = Join-Path $root $t
    if (Test-Path $src) {
        $dst = Join-Path $destBase $t
        New-Item -ItemType Directory -Force -Path $dst | Out-Null
        Copy-Item -Path (Join-Path $src '*') -Destination $dst -Include *.cur, *.ani -Force
    }
}

# garante que as chaves existem (em perfis novos a lista de esquemas ainda nao foi criada)
foreach ($k in @($chave, "$chave\Schemes")) {
    if (-not (Test-Path $k)) { New-Item -Path $k -Force | Out-Null }
}

# registra os quatro esquemas (aparecem em Propriedades do Mouse > Ponteiros)
foreach ($t in $tamanhos) {
    $dst = Join-Path $destBase $t
    if (Test-Path $dst) {
        $lista = ($papeis.Values | ForEach-Object { Join-Path $dst $_ }) -join ','
        try {
            New-ItemProperty -Path "$chave\Schemes" -Name "Noir Compacto ($t)" -Value $lista -PropertyType ExpandString -Force | Out-Null
        } catch {
            Write-Host "  Aviso: nao foi possivel registrar o esquema Noir Compacto ($t) na lista do Windows. Os cursores serao ativados mesmo assim." -ForegroundColor Yellow
        }
    }
}

# ativa o tamanho escolhido
$dst = Join-Path $destBase $Tamanho
foreach ($p in $papeis.Keys) {
    $arq = Join-Path $dst $papeis[$p]
    if (-not (Test-Path $arq)) { throw "Arquivo nao encontrado: $arq" }
    New-ItemProperty -Path $chave -Name $p -Value $arq -PropertyType ExpandString -Force | Out-Null
}
Set-ItemProperty -Path $chave -Name '(default)' -Value "Noir Compacto ($Tamanho)"
New-ItemProperty -Path $chave -Name 'Scheme Source' -Value 1 -PropertyType DWord -Force | Out-Null
Aplicar-Cursores

Write-Host ''
Write-Host "  Pronto! Noir Compacto ($Tamanho) instalado e ativado." -ForegroundColor Green
Write-Host '  Para trocar de tamanho, rode o instalador de novo.'
