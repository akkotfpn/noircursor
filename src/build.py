import os, sys
from cursors import *
OUT = 'out/Noir Compacto'
cache = {}
def get(fn_idx, box, phase):
    key = (fn_idx, box, phase)
    if key not in cache:
        role, label, fname, fn, hs, anchor, anim = ROLES[fn_idx]
        cache[key] = render(fn, box, phase).image(box)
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

INF_KEYS = ['pointer', 'help', 'work', 'busy', 'cross', 'text', 'hand', 'unavailiable', 'vert', 'horz', 'dgn1', 'dgn2', 'move', 'alternate', 'link', 'pin', 'person']
for vname, ratio in VARIANTS.items():
    d = os.path.join(OUT, vname); os.makedirs(d, exist_ok=True)
    files = []
    for i, (role, label, fname, fn, hs, anchor, anim) in enumerate(ROLES):
        if anim:
            frames = [cur_bytes(entries(i, ratio, f * 360 / FRAMES)) for f in range(FRAMES)]
            data = ani_bytes(frames, 5); fn_out = fname + '.ani'
        else:
            data = cur_bytes(entries(i, ratio, None)); fn_out = fname + '.cur'
        open(os.path.join(d, fn_out), 'wb').write(data); files.append(fn_out)
    scheme = f'Noir Compacto ({vname})'
    curdir = f'Cursors\\Noir Compacto {vname}'
    lines = ['; Noir Compacto cursor scheme - right-click this file > Install', '',
             '[Version]', 'signature="$CHICAGO$"', '', '[DefaultInstall]', 'CopyFiles = Scheme.Cur', 'AddReg = Scheme.Reg', '',
             '[DestinationDirs]', 'Scheme.Cur = 10,"%CUR_DIR%"', '', '[Scheme.Reg]',
             'HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"' + ','.join('%10%\\%CUR_DIR%\\%' + k + '%' for k in INF_KEYS) + '"', '',
             '[Scheme.Cur]'] + files + ['', '[Strings]', f'CUR_DIR = "{curdir}"', f'SCHEME_NAME = "{scheme}"'] + \
            [f'{k} = "{f}"' for k, f in zip(INF_KEYS, files)]
    open(os.path.join(d, 'install.inf'), 'w', newline='\r\n').write('\n'.join(lines) + '\n')
    print(vname, len(files), 'files')
