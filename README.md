# Noir Compacto

Conjunto de cursores para Windows 10 e 11: preto com brilho, contorno prateado e detalhes em ciano, violeta e vermelho. São 17 ponteiros, com os de carregamento animados, em quatro tamanhos.

![Prévia dos cursores](docs/preview.png)

## Tamanhos

Cada pasta tem o conjunto completo. Abaixo, como eles aparecem na escala de 100% do Windows (ampliado 3x para facilitar a visualização):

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
5. Na janela que abrir, digite o número do tamanho e aperte **Enter**:

   ```
   1) Small    (bem pequeno)
   2) Regular  (tamanho padrão do Windows)
   3) Medium
   4) High     (maior)
   5) Restaurar os cursores padrão do Windows
   ```

6. Pronto: o cursor troca na hora, sem reiniciar.

Depois de instalado, você pode apagar a pasta extraída. O instalador copia os cursores para `%LOCALAPPDATA%\Noir Compacto`.

### Trocar de tamanho

Rode o `Instalar.bat` de novo e escolha outro número. Outra opção é ir em **Configurações → Bluetooth e dispositivos → Mouse → Configurações adicionais do mouse → aba Ponteiros**, escolher **Noir Compacto (Small/Regular/Medium/High)** em **Esquema** e clicar em **Aplicar**.

### Voltar ao cursor padrão

Rode o `Instalar.bat` e escolha a opção **5**.

### Dica

Deixe o controle **Tamanho do ponteiro** do Windows (em Configurações → Acessibilidade → Ponteiro do mouse e toque) no mínimo (**1**). Se ele estiver maior, o Windows amplia o cursor por cima do tamanho que você escolheu.

## Instalação alternativa (pelo arquivo .inf)

1. Entre na pasta do tamanho que quiser, por exemplo `Small`.
2. Clique com o botão direito em `install.inf` → **Mostrar mais opções** → **Instalar** e confirme o pedido de administrador.
3. Abra **Propriedades do Mouse → Ponteiros**, escolha **Noir Compacto (…)** em **Esquema** e clique em **Aplicar**.

Algumas versões recentes do Windows 11 não oferecem mais essa opção ou falham sem aviso. Se isso acontecer, use o `Instalar.bat`.

## O que o instalador faz

O `Instalar.bat` só chama o `instalar.ps1`, que você pode abrir para conferir. Ele:

- copia os arquivos `.cur` e `.ani` para `%LOCALAPPDATA%\Noir Compacto`;
- registra os quatro esquemas em `HKEY_CURRENT_USER\Control Panel\Cursors\Schemes`;
- ativa o tamanho escolhido em `HKEY_CURRENT_USER\Control Panel\Cursors` e avisa o Windows para recarregar os cursores.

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
python build.py      # gera as pastas Small, Regular, Medium e High em out/
python preview.py    # gera a imagem de prévia
```

Para mudar os tamanhos, edite `VARIANTS` em `cursors.py`. As cores ficam nas constantes do topo do mesmo arquivo.

---

## English

**Noir Compacto** is a glossy black cursor set for Windows 10/11 with silver outlines and cyan/violet/red accents: 17 pointers in four sizes (Small, Regular, Medium, High), with animated busy cursors.

**Install:** download the ZIP (Code → Download ZIP), right-click it → Properties → tick *Unblock*, extract it, double-click `Instalar.bat` and type the number of the size you want. To go back to the Windows default cursors, run it again and pick option 5. No admin rights are needed. It only changes the cursor settings of your own user account.
