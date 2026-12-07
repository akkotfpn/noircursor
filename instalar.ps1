param([string]$Cor, [string]$Tamanho)
# Noir Compacto - instalador de cursores (somente para o usuario atual, sem administrador)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$tamanhos = @('Small', 'Regular', 'Medium', 'High')
# pasta no projeto, subpasta de destino e nome do esquema de cada cor
$cores = [ordered]@{
    'Preto'  = @{ Destino = '';        Esquema = 'Noir Compacto ({0})' }
    'Branco' = @{ Destino = 'Branco';  Esquema = 'Noir Compacto Branco ({0})' }
}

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
if (-not (Test-Path $chave)) { New-Item -Path $chave -Force | Out-Null }

if (-not $Cor -and -not $Tamanho) {
    Write-Host ''
    Write-Host '  Noir Compacto - cursores' -ForegroundColor Cyan
    Write-Host '  ------------------------'
    Write-Host '  1) Preto'
    Write-Host '  2) Branco'
    Write-Host '  3) Restaurar os cursores padrao do Windows'
    Write-Host ''
    switch (Read-Host '  Escolha a cor (1-3)') {
        '1' { $Cor = 'Preto' } '2' { $Cor = 'Branco' } '3' { $Cor = 'Restaurar' }
        default { Write-Host '  Opcao invalida.' -ForegroundColor Red; exit 1 }
    }
}

if ($Cor -eq 'Restaurar' -or $Tamanho -eq 'Restaurar') {
    foreach ($p in $papeis.Keys) { New-ItemProperty -Path $chave -Name $p -Value '' -PropertyType ExpandString -Force | Out-Null }
    Set-ItemProperty -Path $chave -Name '(default)' -Value ''
    New-ItemProperty -Path $chave -Name 'Scheme Source' -Value 0 -PropertyType DWord -Force | Out-Null
    Aplicar-Cursores
    Write-Host ''
    Write-Host '  Cursores padrao do Windows restaurados.' -ForegroundColor Green
    exit 0
}
if (-not $Cor) { $Cor = 'Preto' }
if (-not $cores.Contains($Cor)) { Write-Host "  Cor invalida: $Cor" -ForegroundColor Red; exit 1 }

if (-not $Tamanho) {
    Write-Host ''
    Write-Host "  Tamanho ($Cor):"
    Write-Host '  1) Small    (bem pequeno)'
    Write-Host '  2) Regular  (tamanho padrao do Windows)'
    Write-Host '  3) Medium'
    Write-Host '  4) High     (maior)'
    Write-Host ''
    switch (Read-Host '  Escolha o tamanho (1-4)') {
        '1' { $Tamanho = 'Small' } '2' { $Tamanho = 'Regular' } '3' { $Tamanho = 'Medium' } '4' { $Tamanho = 'High' }
        default { Write-Host '  Opcao invalida.' -ForegroundColor Red; exit 1 }
    }
}
if ($tamanhos -notcontains $Tamanho) { Write-Host "  Tamanho invalido: $Tamanho" -ForegroundColor Red; exit 1 }

# copia as duas cores para uma pasta fixa do usuario (a pasta baixada pode ser apagada depois)
$base = Join-Path $env:LOCALAPPDATA 'Noir Compacto'
function Pasta-Destino($c, $t) {
    $sub = $cores[$c].Destino
    if ($sub) { return Join-Path (Join-Path $base $sub) $t } else { return Join-Path $base $t }
}
foreach ($c in $cores.Keys) {
    foreach ($t in $tamanhos) {
        $src = Join-Path (Join-Path $root $c) $t
        if (Test-Path $src) {
            $dst = Pasta-Destino $c $t
            New-Item -ItemType Directory -Force -Path $dst | Out-Null
            Copy-Item -Path (Join-Path $src '*') -Destination $dst -Include *.cur, *.ani -Force
        }
    }
}

# registra todos os esquemas (aparecem em Propriedades do Mouse > Ponteiros)
if (-not (Test-Path "$chave\Schemes")) { New-Item -Path "$chave\Schemes" -Force | Out-Null }
foreach ($c in $cores.Keys) {
    foreach ($t in $tamanhos) {
        $dst = Pasta-Destino $c $t
        if (Test-Path $dst) {
            $lista = ($papeis.Values | ForEach-Object { Join-Path $dst $_ }) -join ','
            $nome = $cores[$c].Esquema -f $t
            try {
                New-ItemProperty -Path "$chave\Schemes" -Name $nome -Value $lista -PropertyType ExpandString -Force | Out-Null
            } catch {
                Write-Host "  Aviso: nao foi possivel registrar o esquema $nome na lista do Windows. Os cursores serao ativados mesmo assim." -ForegroundColor Yellow
            }
        }
    }
}

# ativa a cor e o tamanho escolhidos
$dst = Pasta-Destino $Cor $Tamanho
foreach ($p in $papeis.Keys) {
    $arq = Join-Path $dst $papeis[$p]
    if (-not (Test-Path $arq)) { throw "Arquivo nao encontrado: $arq" }
    New-ItemProperty -Path $chave -Name $p -Value $arq -PropertyType ExpandString -Force | Out-Null
}
$esquema = $cores[$Cor].Esquema -f $Tamanho
Set-ItemProperty -Path $chave -Name '(default)' -Value $esquema
New-ItemProperty -Path $chave -Name 'Scheme Source' -Value 1 -PropertyType DWord -Force | Out-Null
Aplicar-Cursores

Write-Host ''
Write-Host "  Pronto! $esquema instalado e ativado." -ForegroundColor Green
Write-Host '  Para trocar de cor ou tamanho, rode o instalador de novo.'
