"""Gera os cursores e os install.inf.

Uso:
    python build.py            # gera as duas cores
    python build.py preto      # só a versão preta
    python build.py branco     # só a versão branca
    python build.py --inf      # só reescreve os install.inf (sem redesenhar)

Saída: ../Preto/<Tamanho>/ e ../Branco/<Tamanho>/
"""
import os, sys
import cursors
from cursors import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FOLDER = {'preto': 'Preto', 'branco': 'Branco'}
# nome do esquema no Windows (a versão preta mantém o nome original)
SCHEME = {'preto': 'Noir Compacto ({v})', 'branco': 'Noir Compacto Branco ({v})'}
CURDIR = {'preto': 'Cursors\\Noir Compacto {v}', 'branco': 'Cursors\\Noir Compacto Branco {v}'}
INF_KEYS = ['pointer', 'help', 'work', 'busy', 'cross', 'text', 'hand', 'unavailable', 'vert', 'horz',
            'dgn1', 'dgn2', 'move', 'alternate', 'link', 'pin', 'person']

def file_names():
    return [fn + ('.ani' if anim else '.cur') for _, _, fn, _, _, _, anim in ROLES]

def write_inf(theme, v):
    files = file_names(); roles = [r for r, *_ in ROLES]
    scheme = SCHEME[theme].format(v=v); curdir = CURDIR[theme].format(v=v)
    L = [f'; {scheme} - botao direito > Mostrar mais opcoes > Instalar', '',
         '[Version]', 'signature="$CHICAGO$"', '',
         '[DefaultInstall]', 'CopyFiles = Scheme.Cur', 'AddReg = Scheme.Reg, Wreg', '',
         '[DestinationDirs]', 'Scheme.Cur = 10,"%CUR_DIR%"', '',
         '[Scheme.Reg]',
         'HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"' + ','.join('%10%\\%CUR_DIR%\\%' + k + '%' for k in INF_KEYS) + '"', '',
         '[Wreg]', 'HKCU,"Control Panel\\Cursors",,0x00020000,"%SCHEME_NAME%"']
    L += [f'HKCU,"Control Panel\\Cursors",{r},0x00020000,"%10%\\%CUR_DIR%\\%{k}%"' for r, k in zip(roles, INF_KEYS)]
    L += ['HKCU,"Control Panel\\Cursors",Scheme Source,0x00010001,1', '', '[Scheme.Cur]'] + files
    L += ['', '[Strings]', f'CUR_DIR = "{curdir}"', f'SCHEME_NAME = "{scheme}"']
    L += [f'{k} = "{f}"' for k, f in zip(INF_KEYS, files)]
    d = os.path.join(ROOT, FOLDER[theme], v); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'install.inf'), 'w', newline='\r\n') as f:
        f.write('\n'.join(L) + '\n')

def build(theme):
    cursors.set_theme(theme)
    cache = {}
    def get(i, box, phase):
        key = (i, box, phase)
        if key not in cache:
            cache[key] = render(ROLES[i][3], box, phase).image(box)
        return cache[key]
    def entries(i, ratio, phase):
        role, label, fname, fn, hs, anchor, anim = ROLES[i]
        if hs is None: hs = PEN_TIP
        out = []
        for S in SIZES:
            box = max(8, round(ratio * S))
            im = get(i, box, phase)
            off = (0, 0) if anchor == 'tl' else ((S - box) // 2, (S - box) // 2)
            canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0)); canvas.paste(im, off, im)
            hx = min(S - 1, max(0, round(off[0] + hs[0] * box / 100)))
            hy = min(S - 1, max(0, round(off[1] + hs[1] * box / 100)))
            out.append((canvas, (hx, hy)))
        return out
    for v, ratio in VARIANTS.items():
        d = os.path.join(ROOT, FOLDER[theme], v); os.makedirs(d, exist_ok=True)
        for i, (role, label, fname, fn, hs, anchor, anim) in enumerate(ROLES):
            if anim:
                frames = [cur_bytes(entries(i, ratio, f * 360 / FRAMES)) for f in range(FRAMES)]
                data, name = ani_bytes(frames, 5), fname + '.ani'
            else:
                data, name = cur_bytes(entries(i, ratio, None)), fname + '.cur'
            with open(os.path.join(d, name), 'wb') as f:
                f.write(data)
        write_inf(theme, v)
        print(theme, v, 'ok')

if __name__ == '__main__':
    args = sys.argv[1:]
    if '--inf' in args:
        for t in FOLDER:
            for v in VARIANTS: write_inf(t, v)
        print('install.inf atualizados')
    else:
        for t in (args or list(FOLDER)):
            build(t)
