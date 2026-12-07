# Noir Compacto

Conjunto de cursores para Windows 10 e 11 em **duas cores**, **Preto** (com contorno prateado) e **Branco** (com contorno escuro), com detalhes em ciano, violeta e vermelho. São 17 ponteiros, com os de carregamento animados, em quatro tamanhos.

**Preto**

![Prévia dos cursores pretos](docs/preview-preto.png)

**Branco**

![Prévia dos cursores brancos](docs/preview-branco.png)

## Tamanhos

As pastas `Preto` e `Branco` têm, cada uma, os quatro tamanhos com o conjunto completo. Abaixo, como eles aparecem na escala de 100% do Windows (ampliado 3x para facilitar a visualização):

![Comparação de tamanhos](docs/tamanhos.png)

| Pasta | Altura da seta em 100% | Para quem |
|---|---|---|
| `Small` | ~15 px | quer um cursor bem pequeno e discreto |
| `Regular` | ~19 px | mesmo tamanho do cursor padrão do Windows |
| `Medium` | ~23 px | um pouco maior que o padrão |
| `High` | ~27 px | telas grandes ou quem prefere ver melhor |

Cada arquivo traz versões de 32 a 128 px, então o cursor continua nítido em qualquer escala de tela (125%, 150%, 200%…).

## Como instalar (recomendado)

1. **Baixe o projeto:** clique no botão verde **Code** → **Download ZIP**.
2. **Desbloqueie o ZIP antes de extrair:** clique com o botão direito no arquivo baixado → **Propriedades** → marque **Desbloquear** (lá embaixo, se aparecer) → **OK**.
3. **Extraia** o ZIP para uma pasta qualquer, por exemplo `Downloads\noircursor`.
4. Dentro da pasta extraída, dê **dois cliques em `Instalar.bat`**.
   - Se aparecer a tela azul do **SmartScreen** ("O Windows protegeu o computador"), clique em **Mais informações** → **Executar assim mesmo**.
5. Na janela que abrir, escolha a **cor** e depois o **tamanho**, digitando o número e apertando **Enter**:

   ```
   1) Preto
   2) Branco
   3) Restaurar os cursores padrão do Windows
   ```
   ```
   1) Small    (bem pequeno)
   2) Regular  (tamanho padrão do Windows)
   3) Medium
   4) High     (maior)
   ```

6. Pronto: o cursor troca na hora, sem reiniciar.

Depois de instalado, você pode apagar a pasta extraída. O instalador copia os cursores para `%LOCALAPPDATA%\Noir Compacto`.

### Trocar de cor ou tamanho

Rode o `Instalar.bat` de novo e escolha outra opção. Outra forma é ir em **Configurações → Bluetooth e dispositivos → Mouse → Configurações adicionais do mouse → aba Ponteiros**, escolher **Noir Compacto (…)** ou **Noir Compacto Branco (…)** em **Esquema** e clicar em **Aplicar**. O instalador registra as oito combinações de uma vez.

### Voltar ao cursor padrão

Rode o `Instalar.bat` e escolha a opção **3** no primeiro menu.

### Dica

Deixe o controle **Tamanho do ponteiro** do Windows (em Configurações → Acessibilidade → Ponteiro do mouse e toque) no mínimo (**1**). Se ele estiver maior, o Windows amplia o cursor por cima do tamanho que você escolheu.

## Instalação alternativa (pelo arquivo .inf)

1. Entre na pasta da cor e do tamanho que quiser, por exemplo `Preto\Small` ou `Branco\Small`.
2. Clique com o botão direito em `install.inf` → **Mostrar mais opções** → **Instalar** e confirme o pedido de administrador.
3. Abra **Propriedades do Mouse → Ponteiros**, escolha **Noir Compacto (…)** ou **Noir Compacto Branco (…)** em **Esquema** e clique em **Aplicar**.

Algumas versões recentes do Windows 11 não oferecem mais essa opção ou falham sem aviso. Se isso acontecer, use o `Instalar.bat`.

## O que o instalador faz

O `Instalar.bat` só chama o `instalar.ps1`, que você pode abrir para conferir. Ele:

- copia os arquivos `.cur` e `.ani` para `%LOCALAPPDATA%\Noir Compacto`;
- registra os oito esquemas (2 cores × 4 tamanhos) em `HKEY_CURRENT_USER\Control Panel\Cursors\Schemes`;
- ativa a cor e o tamanho escolhidos em `HKEY_CURRENT_USER\Control Panel\Cursors` e avisa o Windows para recarregar os cursores.

Ele não precisa de administrador e só mexe nas configurações de cursor da sua conta.

## Ponteiros incluídos

| Função no Windows | Arquivo |
|---|---|
| Seleção normal | `pointer.cur` |
| Seleção da ajuda | `help.cur` |
| Trabalhando em segundo plano | `working.ani` (animado) |
| Ocupado | `busy.ani` (animado) |
| Seleção de precisão | `precision.cur` |
| Seleção de texto | `text.cur` |
| Escrita manual | `handwriting.cur` |
| Não disponível | `unavailable.cur` |
| Redimensionamento vertical | `vert.cur` |
| Redimensionamento horizontal | `horz.cur` |
| Redimensionamento diagonal 1 | `dgn1.cur` |
| Redimensionamento diagonal 2 | `dgn2.cur` |
| Mover | `move.cur` |
| Seleção alternativa | `alternate.cur` |
| Seleção de link | `link.cur` |
| Seleção de local | `pin.cur` |
| Seleção de pessoa | `person.cur` |

## Gerar os cursores a partir do código

Os cursores são desenhados em código (Python + Pillow + NumPy + SciPy). Os scripts ficam em `src/`:

```bash
cd src
python build.py           # gera as duas cores em ../Preto e ../Branco
python build.py branco    # só uma cor
python build.py --inf     # só reescreve os install.inf
```

Para mudar os tamanhos, edite `VARIANTS` em `cursors.py`. As paletas ficam em `THEMES`, no topo do mesmo arquivo. Dá para criar uma cor nova adicionando uma entrada ali e em `build.py`.

---

## English

**Noir Compacto** is a glossy cursor set for Windows 10/11 in two colors, black (silver outline) and white (dark outline), with cyan/violet/red accents: 17 pointers in four sizes (Small, Regular, Medium, High), with animated busy cursors.

**Install:** download the ZIP (Code → Download ZIP), right-click it → Properties → tick *Unblock*, extract it, double-click `Instalar.bat`, pick the color and then the size. To go back to the Windows default cursors, run it again and pick option 3. No admin rights are needed. It only changes the cursor settings of your own user account.
