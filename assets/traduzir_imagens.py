# -*- coding: utf-8 -*-
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ORIG = 'assets/originais'
OUT = 'assets/imagens'
os.makedirs(OUT, exist_ok=True)

FONTS = {
    'dm': 'assets/fonts/DMSans.ttf',
    'bric': 'assets/fonts/BricolageGrotesque.ttf',
}

def load_font(fam, size, name):
    f = ImageFont.truetype(FONTS[fam], size)
    try:
        f.set_variation_by_name(name)
    except Exception as e:
        print('var fail', fam, name, e)
    return f

def wrap(text, font, maxw):
    words = text.split()
    lines, cur = [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if font.getlength(test) <= maxw or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit(text, maxw, maxh, maxlines, fam, weights, lo=16, hi=46):
    for size in range(hi, lo - 1, -1):
        for wname in weights:
            f = load_font(fam, size, wname)
            lines = wrap(text, f, maxw)
            lh = int(size * 1.30)
            total = lh * len(lines)
            if len(lines) <= maxlines and total <= maxh:
                widths = [f.getlength(l) for l in lines]
                if max(widths) <= maxw:
                    return f, lines, lh, wname, size
    # fallback smallest
    f = load_font(fam, lo, weights[0])
    lines = wrap(text, f, maxw)
    return f, lines, int(lo * 1.30), weights[0], lo

def colors(img, rect):
    x0, y0, x1, y1 = rect
    pad = 6
    X0, X1 = max(0, x0 - pad), min(img.shape[1] - 1, x1 + pad)
    Y0, Y1 = max(0, y0 - pad), min(img.shape[0] - 1, y1 + pad)
    ring = np.concatenate([
        img[Y0:Y1 + 1, X0].reshape(-1, 3),
        img[Y0:Y1 + 1, X1].reshape(-1, 3),
        img[Y0, X0:X1 + 1].reshape(-1, 3),
        img[Y1, X0:X1 + 1].reshape(-1, 3),
    ])
    bg = np.median(ring, axis=0).astype(int)
    box = img[y0:y1, x0:x1].reshape(-1, 3).astype(int)
    d = np.abs(box - bg).sum(axis=1)
    txt = box[d > 110]
    if len(txt) == 0:
        txt = box[d > 60]
    fg = np.median(txt, axis=0).astype(int) if len(txt) else np.array([30, 30, 30])
    return tuple(int(v) for v in bg), tuple(int(v) for v in fg)

def draw_block(pil, arr, rect, text, tx, fam='dm', weights=('Regular', 'Medium'), maxlines=1, align='left', mode='fill', color=None):
    x0, y0, x1, y1 = rect
    bg, fg = colors(arr, rect)
    if color:
        fg = color
    if mode == 'inpaint':
        im = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        mask = np.zeros(im.shape[:2], np.uint8)
        mask[y0:y1, x0:x1] = 255
        im2 = cv2.inpaint(im, mask, 7, cv2.INPAINT_TELEA)
        pil_out = Image.fromarray(cv2.cvtColor(im2, cv2.COLOR_BGR2RGB))
        pil.paste(pil_out)
    else:
        d = ImageDraw.Draw(pil)
        d.rectangle([x0, y0, x1, y1], fill=bg)
    maxw = x1 - x0
    maxh = y1 - y0
    f, lines, lh, wname, size = fit(text, maxw, maxh, maxlines, fam, weights)
    total = lh * len(lines)
    ty = y0 + max(0, (maxh - total) // 2)
    d = ImageDraw.Draw(pil)
    for ln in lines:
        w = d.textlength(ln, font=f)
        if align == 'center':
            txd = tx + (maxw - w) / 2
        elif align == 'right':
            txd = tx + maxw - w
        else:
            txd = tx
        d.text((txd, ty), ln, font=f, fill=fg)
        ty += lh
    print('   [%s] size=%d %s lines=%d fg=%s bg=%s' % (text[:34], size, wname, len(lines), fg, bg))

def edit(fn, blocks):
    print('==', fn)
    pil = Image.open(os.path.join(ORIG, fn)).convert('RGB')
    arr = np.array(pil)
    for b in blocks:
        draw_block(pil, arr, **b)
    pil.save(os.path.join(OUT, fn))
    print('  saved')

# ---------------- app-01 ----------------
edit('app-01-inicio.webp', [
    dict(rect=(20, 411, 148, 455), text='O MEU CÃO', tx=23, fam='bric', weights=('Bold', 'ExtraBold'), maxlines=1, mode='inpaint'),
])

# ---------------- app-02 ----------------
edit('app-02-treinar.webp', [
    dict(rect=(20, 580, 290, 618), text='TODA A GENTE FALA IGUAL', tx=22, fam='dm', weights=('SemiBold', 'Bold'), maxlines=1),
])

# ---------------- app-03 ----------------
p1 = ('Cada dia tem até 3 sessões de 3 a 5 minutos, uma atividade de energia e um critério para avançar. '
      'Não atingiste o critério? Repete o dia amanhã. Repetir não é fracasso.')
p2 = ('Fazer o teu cão descobrir que treinar contigo é a melhor parte do dia. Vais começar a ensinar a palavra '
      'marcadora, a resposta ao nome, o «olha», o «senta», o «deita» e o «livre», que avisa quando o exercício acabou.')
edit('app-03-plano-21-dias.webp', [
    dict(rect=(17, 259, 652, 459), text=p1, tx=21, fam='dm', weights=('Regular', 'Medium'), maxlines=5),
    dict(rect=(15, 619, 652, 822), text=p2, tx=20, fam='dm', weights=('Regular', 'Medium'), maxlines=6),
])

# ---------------- app-04 ----------------
edit('app-04-plano-dia-1.webp', [
    dict(rect=(105, 1026, 632, 1076), text='Senta-te no chão perto do teu cão,', tx=109, fam='dm', weights=('Regular', 'Medium'), maxlines=1),
])

# ---------------- app-05 ----------------
p5 = ('O «Senta» é o comando mais útil do dia a dia porque um cão sentado não consegue fazer várias coisas '
      'que incomodam ao mesmo tempo:')
edit('app-05-comando-senta.webp', [
    dict(rect=(16, 876, 668, 1060), text=p5, tx=20, fam='dm', weights=('Regular', 'Medium'), maxlines=4),
    dict(rect=(18, 1064, 652, 1098), text='Não pules nas visitas enquanto está sentado.', tx=23, fam='dm', weights=('Regular', 'Medium'), maxlines=1),
])

# ---------------- app-06 ----------------
edit('app-06-xixi-lugar-errado.webp', [
    dict(rect=(17, 819, 520, 878), text='Porque é que acontece', tx=20, fam='dm', weights=('SemiBold', 'Bold', 'Medium'), maxlines=1),
])

# ---------------- app-12 ----------------
edit('app-12-sos.webp', [
    dict(rect=(54, 269, 314, 310), text='Registar telefone', tx=58, fam='dm', weights=('Medium', 'SemiBold'), maxlines=1),
    dict(rect=(394, 269, 650, 310), text='Registar telefone', tx=398, fam='dm', weights=('Medium', 'SemiBold'), maxlines=1),
    dict(rect=(111, 394, 645, 457), text='Liga para o veterinário', tx=116, fam='dm', weights=('Medium', 'SemiBold'), maxlines=1),
    dict(rect=(113, 455, 655, 542), text='Cachorro mole, a tremer, a cambalear ou com convulsão.', tx=119, fam='dm', weights=('Regular', 'Medium'), maxlines=2),
    dict(rect=(111, 542, 654, 718), text='Comeu ou mastigou uma planta, produto de limpeza, medicamento, chocolate ou algo que não devia (leva a embalagem ou a planta)', tx=118, fam='dm', weights=('Regular', 'Medium'), maxlines=4),
    dict(rect=(113, 720, 645, 814), text='Vómito ou diarreia, principalmente com sangue, ou sem comer e apático.', tx=119, fam='dm', weights=('Regular', 'Medium'), maxlines=2),
    dict(rect=(113, 843, 665, 975), text='Olho vermelho, fechado, opaco, a lacrimejar muito ou ele a esfregar o rosto.', tx=119, fam='dm', weights=('Regular', 'Medium'), maxlines=3),
])
