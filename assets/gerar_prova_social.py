# -*- coding: utf-8 -*-
"""Gerador de prova social em layout WhatsApp escuro (ref. preview.webp).

Uso:  python assets/gerar_prova_social.py
Saida: assets/imagens/depoimentos/pet-01.png ... pet-12.png

Para criar outro nicho, copie a lista CONVERSAS e troque os textos.
Campos de cada conversa:
  (arquivo, nome, iniciais, cor_avatar, mensagens, hora_status, bateria, rede, data_chip)
Rede: 'wifi', '4G', '4G+' ou '5G'.
Mensagens: dict(dir='in'|'out', text=..., time='HH:MM')
           dict(kind='audio', dir=..., dur='0:08', time=..., initials=..., avatar=...)
           dict(kind='call', dir=..., title='Ligação de voz', sub='Atendida', time=...)
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = 'assets/imagens/depoimentos'
os.makedirs(OUT, exist_ok=True)

W, H = 720, 1600
F_ROB = r'assets/fonts/Roboto.ttf'
F_EMO = r'C:\Windows\Fonts\seguiemj.ttf'

COL = {
    'bg': (11, 16, 20),
    'doodle': (32, 40, 43),
    'sent': (20, 77, 55),
    'recv': (31, 39, 42),
    'chip': (30, 36, 40),
    'input': (31, 39, 42),
    'mic': (33, 192, 99),
    'text': (233, 237, 239),
    'time': (134, 150, 160),
    'time_sent': (168, 196, 184),
    'blue': (83, 189, 235),
    'gray_icon': (134, 150, 160),
    'white': (255, 255, 255),
    'yellow': (244, 196, 48),
    'red': (244, 90, 80),
    'card_sent': (19, 67, 51),
    'card_icon': (44, 86, 72),
    'wave': (75, 83, 85),
    'link': (33, 192, 99),
}

def font(size, weight='Regular'):
    f = ImageFont.truetype(F_ROB, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f

def emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or o in (0x2764, 0x2705, 0x2B50, 0x1F525, 0x1F602)

def segments(text):
    segs, cur, cur_e = [], '', None
    for ch in text:
        e = emoji(ch)
        if cur and e != cur_e:
            segs.append((cur, cur_e)); cur = ch; cur_e = e
        else:
            cur += ch; cur_e = e
    if cur:
        segs.append((cur, cur_e))
    return segs

def line_width(d, text, f, fe):
    w = 0
    for s, e in segments(text):
        w += d.textlength(s, font=fe if e else f)
    return w

def draw_mixed(d, xy, text, f, fe, fill):
    x, y = xy
    for s, e in segments(text):
        if e:
            d.text((x, y - 2), s, font=fe, embedded_color=True)
            x += d.textlength(s, font=fe)
        else:
            d.text((x, y), s, font=f, fill=fill)
            x += d.textlength(s, font=f)

def wrap(d, text, f, fe, maxw):
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if line_width(d, test, f, fe) <= maxw or not cur:
            cur = test
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_status(d, time_str, battery=82, network='4G+'):
    d.rectangle([0, 0, W, 72], fill=COL['bg'])
    d.text((30, 15), time_str, font=font(30, 'Medium'), fill=COL['text'])
    # lua (nao perturbar)
    d.ellipse([410, 22, 436, 48], fill=COL['text'])
    d.ellipse([418, 18, 442, 42], fill=COL['bg'])
    if network == 'wifi':
        cx, cy = 558, 45
        for r in (25, 17, 9):
            d.arc([cx - r, cy - r, cx + r, cy + r], 225, 315, fill=COL['text'], width=3)
        d.ellipse([cx - 4, cy - 5, cx + 4, cy + 3], fill=COL['text'])
    else:
        d.text((456, 25), 'VoLTE', font=font(18, 'Medium'), fill=COL['text'])
        d.text((516, 25), network, font=font(18, 'Medium'), fill=COL['text'])
        bx = 566
        for i in range(4):
            h = 7 + i * 4
            d.rectangle([bx + i * 7, 48 - h, bx + i * 7 + 4, 48], fill=COL['text'])
    # bateria
    d.rounded_rectangle([630, 23, 692, 49], radius=5, outline=COL['text'], width=2)
    inner_max = 54
    inner_w = max(6, int(inner_max * max(0, min(100, battery)) / 100))
    bcol = COL['red'] if battery <= 20 else COL['yellow']
    d.rounded_rectangle([634, 27, 634 + inner_w, 45], radius=2, fill=bcol)
    btxt = str(battery)
    bf = font(16, 'Medium')
    tw = d.textlength(btxt, font=bf)
    d.text((634 + (inner_max - tw) / 2, 27), btxt, font=bf, fill=COL['bg'])
    d.rectangle([693, 30, 697, 42], fill=COL['text'])

def draw_header(d, name, initials, av_color):
    y0 = 72; h = 88
    d.rectangle([0, y0, W, y0 + h], fill=COL['bg'])
    d.line([(46, y0 + 28), (28, y0 + 44)], fill=COL['text'], width=4)
    d.line([(46, y0 + 60), (28, y0 + 44)], fill=COL['text'], width=4)
    ax, ay = 88, y0 + 12
    d.ellipse([ax, ay, ax + 64, ay + 64], fill=av_color)
    fi = font(26, 'Medium')
    tw = d.textlength(initials, font=fi)
    d.text((ax + 32 - tw / 2, ay + 16), initials, font=fi, fill=COL['white'])
    d.text((172, y0 + 24), name, font=font(30, 'Medium'), fill=COL['text'])
    vx, vy = 512, y0 + 30
    d.rounded_rectangle([vx, vy, vx + 28, vy + 26], radius=6, outline=COL['text'], width=3)
    d.polygon([(vx + 31, vy + 7), (vx + 45, vy + 1), (vx + 45, vy + 25), (vx + 31, vy + 19)], fill=COL['text'])
    d.arc([596, y0 + 26, 624, y0 + 64], 190, 330, fill=COL['text'], width=6)
    d.ellipse([594, y0 + 56, 606, y0 + 68], fill=COL['text'])
    d.ellipse([614, y0 + 56, 626, y0 + 68], fill=COL['text'])
    for yy in (y0 + 30, y0 + 44, y0 + 58):
        d.ellipse([679, yy - 3, 685, yy + 3], fill=COL['text'])

def draw_wallpaper(d):
    d.rectangle([0, 160, W, 1420], fill=COL['bg'])
    for gy in range(190, 1400, 100):
        for gx in range(34, W, 118):
            off = 58 if ((gy // 100) % 2) else 0
            x = gx + off
            if x > W - 40:
                continue
            d.ellipse([x, gy, x + 22, gy + 22], outline=COL['doodle'], width=2)
            d.arc([x + 34, gy + 8, x + 76, gy + 50], 200, 340, fill=COL['doodle'], width=2)
            d.line([(x + 6, gy + 50), (x + 28, gy + 62)], fill=COL['doodle'], width=2)
            d.arc([x + 72, gy + 44, x + 102, gy + 74], 20, 200, fill=COL['doodle'], width=2)

def bubble_metrics(d, msg):
    f = font(30, 'Regular'); fe = ImageFont.truetype(F_EMO, 30)
    maxw = int(W * 0.8) - 22 - 18
    lines = wrap(d, msg['text'], f, fe, maxw)
    timef = font(20, 'Regular')
    tw = d.textlength(msg['time'], font=timef)
    extra = 14 + tw + (6 + 26 if msg['dir'] == 'out' else 0)
    last_w = line_width(d, lines[-1], f, fe)
    inline = (last_w + extra) <= maxw
    content_w = max([line_width(d, l, f, fe) for l in lines] + ([last_w + extra] if inline else [extra]))
    bw = max(content_w + 22 + 18, 84)
    bh = 14 + len(lines) * 40 + (0 if inline else 28) + 10
    bh = max(bh, 64)
    return f, fe, lines, timef, inline, bw, bh, extra

def msg_height(d, msg):
    kind = msg.get('kind', 'text')
    if kind == 'audio':
        return 156
    if kind == 'call':
        return 106
    return bubble_metrics(d, msg)[6]

def draw_tail(d, x0, y0, x1, y1, direction, r, bg):
    if direction == 'out':
        d.rectangle([x1 - r, y0, x1, y0 + r], fill=bg)
        d.polygon([(x1 - 2, y0 + 2), (x1 + 16, y0 + 12), (x1 - 2, y0 + 28)], fill=bg)
    else:
        d.rectangle([x0, y0, x0 + r, y0 + r], fill=bg)
        d.polygon([(x0 + 2, y0 + 2), (x0 - 16, y0 + 12), (x0 + 2, y0 + 28)], fill=bg)

def draw_bubble(d, msg, y, tail):
    f, fe, lines, timef, inline, bw, bh, extra = bubble_metrics(d, msg)
    if msg['dir'] == 'out':
        x1 = W - 20; x0 = x1 - bw
        bg = COL['sent']; fg = COL['text']; tcol = COL['time_sent']
    else:
        x0 = 20; x1 = x0 + bw
        bg = COL['recv']; fg = COL['text']; tcol = COL['time']
    r = 20
    d.rounded_rectangle([x0, y, x1, y + bh], radius=r, fill=bg)
    if tail:
        draw_tail(d, x0, y, x1, y + bh, msg['dir'], r, bg)
    ty = y + 14
    for l in lines:
        draw_mixed(d, (x0 + 22, ty), l, f, fe, fg)
        ty += 40
    tw = d.textlength(msg['time'], font=timef)
    check_w = 26 if msg['dir'] == 'out' else 0
    tx = x1 - 18 - check_w - (4 if msg['dir'] == 'out' else 0) - tw
    ty_time = y + bh - 10 - 24
    d.text((tx, ty_time), msg['time'], font=timef, fill=tcol)
    if msg['dir'] == 'out':
        bx = tx + tw + 6
        by = ty_time + 8
        for dx in (0, 7):
            d.line([(bx + dx, by + 8), (bx + dx + 5, by + 13), (bx + dx + 13, by + 2)], fill=COL['blue'], width=3)
    return bh

def draw_call(d, msg, y, tail):
    w, h = 336, 106
    if msg['dir'] == 'out':
        x1 = W - 20; x0 = x1 - w
        bg = COL['card_sent']; subcol = COL['time_sent']; tcol = COL['time_sent']
    else:
        x0 = 20; x1 = x0 + w
        bg = COL['recv']; subcol = COL['time']; tcol = COL['time']
    d.rounded_rectangle([x0, y, x1, y + h], radius=20, fill=bg)
    if tail:
        draw_tail(d, x0, y, x1, y + h, msg['dir'], 20, bg)
    cx, cy = x0 + 18, y + 21
    d.ellipse([cx, cy, cx + 64, cy + 64], fill=COL['card_icon'])
    mx, my = cx + 32, cy + 14
    d.rounded_rectangle([mx - 12, my, mx - 4, my + 26], radius=4, fill=COL['text'])
    d.rounded_rectangle([mx + 4, my, mx + 12, my + 26], radius=4, fill=COL['text'])
    d.arc([mx - 12, my + 12, mx + 12, my + 36], 0, 180, fill=COL['text'], width=5)
    ax, ay = cx + 44, cy + 40
    d.line([(ax - 8, ay + 4), (ax + 4, ay - 8)], fill=COL['text'], width=3)
    d.polygon([(ax + 5, ay - 9), (ax + 6, ay), (ax - 2, ay - 2)], fill=COL['text'])
    d.text((x0 + 98, y + 20), msg.get('title', 'Ligação de voz'), font=font(26, 'Medium'), fill=COL['text'])
    d.text((x0 + 98, y + 52), msg.get('sub', 'Atendida'), font=font(24, 'Regular'), fill=subcol)
    tf = font(20, 'Regular')
    tw = d.textlength(msg['time'], font=tf)
    d.text((x1 - 18 - tw, y + h - 10 - 24), msg['time'], font=tf, fill=tcol)
    return h

def draw_audio(d, msg, y, tail):
    w, h = 540, 156
    if msg['dir'] == 'out':
        x1 = W - 20; x0 = x1 - w
        bg = COL['sent']
    else:
        x0 = 20; x1 = x0 + w
        bg = COL['recv']
    d.rounded_rectangle([x0, y, x1, y + h], radius=20, fill=bg)
    if tail:
        draw_tail(d, x0, y, x1, y + h, msg['dir'], 20, bg)
    px, py = x0 + 28, y + 38
    d.polygon([(px, py), (px, py + 46), (px + 38, py + 23)], fill=(214, 220, 222))
    dx = x0 + 94; dy = y + 62
    d.ellipse([dx - 10, dy - 10, dx + 10, dy + 10], fill=COL['blue'])
    import random
    random.seed(msg.get('seed', 7))
    wx = x0 + 112
    for i in range(40):
        bh = random.choice([8, 12, 18, 24, 32, 40, 26, 16, 10, 20])
        bx = wx + i * 7
        d.rounded_rectangle([bx, dy - bh // 2, bx + 3, dy + bh // 2], radius=2, fill=COL['wave'])
    ax, ay = x1 - 18 - 80, y + 22
    d.ellipse([ax, ay, ax + 80, ay + 80], fill=msg.get('avatar', (169, 79, 44)))
    fi = font(28, 'Medium')
    tw = d.textlength(msg.get('initials', ''), font=fi)
    d.text((ax + 40 - tw / 2, ay + 21), msg.get('initials', ''), font=fi, fill=COL['white'])
    bx, by = ax + 2, ay + 58
    d.ellipse([bx - 4, by - 4, bx + 36, by + 36], fill=COL['blue'])
    d.rounded_rectangle([bx + 10, by + 6, bx + 18, by + 22], radius=4, fill=COL['white'])
    d.arc([bx + 6, by + 14, bx + 22, by + 30], 0, 180, fill=COL['white'], width=3)
    d.line([(bx + 14, by + 30), (bx + 14, by + 34)], fill=COL['white'], width=3)
    d.text((x0 + 28, y + 86), msg.get('dur', '0:01'), font=font(20, 'Regular'), fill=COL['time'])
    d.text((x0 + 24, y + 120), 'Transcrever', font=font(22, 'Medium'), fill=COL['link'])
    tf = font(20, 'Regular')
    tw = d.textlength(msg['time'], font=tf)
    d.text((x1 - 18 - tw, y + h - 10 - 24), msg['time'], font=tf, fill=COL['time_sent'] if msg['dir'] == 'out' else COL['time'])
    return h

def draw_chip(d, y, text='Hoje'):
    f = font(22, 'Regular')
    tw = d.textlength(text, font=f)
    w = tw + 32; h = 38
    x = (W - w) / 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=COL['chip'])
    d.text((x + 16, y + 7), text, font=f, fill=COL['time'])
    return h

def draw_input(d):
    d.rectangle([0, 1420, W, 1520], fill=COL['bg'])
    d.rounded_rectangle([16, 1428, 608, 1512], radius=42, fill=COL['input'])
    cx, cy = 52, 1470
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], outline=COL['gray_icon'], width=3)
    d.ellipse([cx - 7, cy - 5, cx - 3, cy - 1], fill=COL['gray_icon'])
    d.ellipse([cx + 3, cy - 5, cx + 7, cy - 1], fill=COL['gray_icon'])
    d.arc([cx - 8, cy - 2, cx + 8, cy + 12], 20, 160, fill=COL['gray_icon'], width=2)
    d.text((84, 1453), 'Mensagem', font=font(30, 'Regular'), fill=COL['gray_icon'])
    px, py = 548, 1470
    d.arc([px - 6, py - 12, px + 6, py + 2], 270, 90, fill=COL['gray_icon'], width=3)
    d.arc([px - 10, py - 6, px + 4, py + 8], 90, 270, fill=COL['gray_icon'], width=3)
    d.line([(px - 4, py - 10), (px - 4, py + 5)], fill=COL['gray_icon'], width=3)
    ccx, ccy = 584, 1470
    d.rounded_rectangle([ccx - 14, ccy - 8, ccx + 14, ccy + 11], radius=4, outline=COL['gray_icon'], width=3)
    d.rectangle([ccx - 6, ccy - 14, ccx + 6, ccy - 8], outline=COL['gray_icon'], width=3)
    d.ellipse([ccx - 6, ccy - 4, ccx + 6, ccy + 8], outline=COL['gray_icon'], width=2)
    mx, my = 662, 1470
    d.ellipse([mx - 42, my - 42, mx + 42, my + 42], fill=COL['mic'])
    d.rounded_rectangle([mx - 8, my - 26, mx + 8, my + 2], radius=8, fill=COL['bg'])
    d.arc([mx - 16, my - 12, mx + 16, my + 18], 0, 180, fill=COL['bg'], width=4)
    d.line([(mx, my + 18), (mx, my + 26)], fill=COL['bg'], width=4)
    d.line([(mx - 9, my + 26), (mx + 9, my + 26)], fill=COL['bg'], width=4)

def draw_nav(d):
    d.rectangle([0, 1520, W, H], fill=COL['bg'])
    d.rounded_rectangle([154, 1544, 186, 1576], radius=5, outline=COL['text'], width=3)
    d.ellipse([342, 1542, 378, 1578], outline=COL['text'], width=3)
    d.polygon([(548, 1540), (548, 1580), (518, 1560)], outline=COL['text'], width=3)
    d.ellipse([636, 1548, 664, 1576], outline=COL['text'], width=3)
    d.ellipse([646, 1558, 654, 1566], fill=COL['text'])

def make_print(fn, name, initials, av_color, msgs, top_time, battery, network, chip_label):
    im = Image.new('RGB', (W, H), COL['bg'])
    d = ImageDraw.Draw(im, 'RGBA')
    draw_status(d, top_time, battery, network)
    draw_header(d, name, initials, av_color)
    draw_wallpaper(d)
    total = 0
    for i, m in enumerate(msgs):
        if i > 0:
            same = msgs[i - 1]['dir'] == m['dir']
            total += 8 if same else 16
        total += msg_height(d, m)
    start_y = max(160 + 66, 1420 - 16 - total)
    chip_y = max(160 + 12, start_y - 54)
    draw_chip(d, chip_y, chip_label)
    y = start_y
    for i, m in enumerate(msgs):
        if i > 0:
            same = msgs[i - 1]['dir'] == m['dir']
            y += 8 if same else 16
        tail = (i == 0) or (msgs[i - 1]['dir'] != m['dir'])
        kind = m.get('kind', 'text')
        if kind == 'audio':
            h = draw_audio(d, m, y, tail)
        elif kind == 'call':
            h = draw_call(d, m, y, tail)
        else:
            h = draw_bubble(d, m, y, tail)
        y += h
    draw_input(d)
    draw_nav(d)
    im = im.resize((706, 1568), Image.LANCZOS)
    im.save(os.path.join(OUT, fn))
    # versao recortada: apenas o bloco de mensagens (sem status, cabecalho, input nem nav)
    sy = 1568 / 1600.0
    # apenas as mensagens: sem status/cabecalho, sem chip de data e sem espaco vazio acima
    c_top = int(max(0, (start_y - 10) * sy))
    c_bot = int(min(1568, (y + 10) * sy))
    crop_fn = fn.replace('.png', '-crop.png')
    im.crop((0, c_top, 706, c_bot)).save(os.path.join(OUT, crop_fn))
    print('ok', fn, '| crop', c_bot - c_top)

CONVERSAS = [
    # 01
    ('pet-01.png', 'Marta S.', 'MS', (196, 98, 58), [
        dict(dir='in', text='Olá! Só vim dizer que a Nina parou de puxar a trela em 3 dias 😂', time='14:21'),
        dict(dir='out', text='A sério? Em 3 dias?', time='14:22'),
        dict(dir='in', text='Juro. Fiz o passo 2 do plano e ela já anda ao meu lado. Eu que já tinha comprado 60 € em brinquedos que ela ignorava', time='14:22'),
        dict(dir='in', text='14,90 € foi o melhor dinheiro que gastei nela. Obrigada!', time='14:23'),
        dict(kind='audio', dir='in', dur='0:08', time='14:24', initials='MS', avatar=(196, 98, 58), seed=3),
    ], '14:32', 82, 'wifi', 'Hoje'),
    # 02
    ('pet-02.png', 'Rui P.', 'RP', (95, 110, 79), [
        dict(dir='in', text='O Thor tinha 2 anos e arrastava-me pela rua toda. Toda a gente fugia de nós', time='14:26'),
        dict(dir='out', text='E como está agora?', time='14:27'),
        dict(kind='call', dir='in', title='Ligação de voz', sub='Atendida', time='14:27'),
        dict(dir='in', text='Trela frouxa. Rua inteira. 10 minutos por dia, 21 dias. A minha mulher achou que eu tinha pago 100 € a um treinador 😅', time='14:27'),
        dict(dir='in', text='Foram 14,90 €. E é para sempre', time='14:28'),
    ], '09:18', 64, '5G', 'Ontem'),
    # 03
    ('pet-03.png', 'Ana C.', 'AC', (58, 34, 22), [
        dict(dir='in', text='O Simba mijava em todo o lado. Eu já estava a desistir dele', time='15:02'),
        dict(dir='out', text='E agora?', time='15:03'),
        dict(dir='in', text='Zero acidentes há 8 dias. Usei a parte do xixi e o botão SOS. Simples como isto', time='15:04'),
        dict(dir='in', text='60 € por sessão de treinador vs 14,90 €. Nem pensei duas vezes', time='15:04'),
    ], '15:12', 47, '4G+', '16/12/2026'),
    # 04
    ('pet-04.png', 'Sofia M.', 'SM', (169, 79, 44), [
        dict(dir='in', text='A Luna latia a cada pessoa que passava à porta. Os vizinhos já se queixavam', time='11:41'),
        dict(dir='out', text='E resolveu?', time='11:42'),
        dict(kind='call', dir='out', title='Ligação de voz', sub='Não atendida', time='11:42'),
        dict(dir='in', text='Apliquei o módulo dos latidos na terça. Hoje houve silêncio. SILÊNCIO 😂', time='11:43'),
        dict(dir='in', text='E ainda dizem que os cães não aprendem. Só precisavam de um plano', time='11:44'),
    ], '11:52', 91, 'wifi', '17/12/2026'),
    # 05
    ('pet-05.png', 'Tiago F.', 'TF', (31, 51, 38), [
        dict(dir='in', text='O Bobi é enorme e eu tinha medo de o mandar sentar. Achava que só servia para salsichas e cães pequenos', time='12:07'),
        dict(dir='out', text='E serviu?', time='12:08'),
        dict(dir='in', text='Em 2 semanas já faz 4 comandos. Sem gritos, sem puxões. O cão é que manda agora? Era 😂', time='12:09'),
        dict(dir='in', text='Melhor compra da minha vida. E custou 14,90 €', time='12:10'),
        dict(kind='audio', dir='in', dur='0:12', time='12:11', initials='TF', avatar=(31, 51, 38), seed=11),
    ], '12:18', 28, '5G', 'Hoje'),
    # 06
    ('pet-06.png', 'Cátia R.', 'CR', (196, 98, 58), [
        dict(dir='in', text='Comprei na sexta à noite. Domingo já estava a treinar a Mel com o plano', time='18:14'),
        dict(dir='out', text='E resultados?', time='18:15'),
        dict(kind='audio', dir='in', dur='0:14', time='18:15', initials='CR', avatar=(196, 98, 58), seed=5),
        dict(dir='in', text='A minha vizinha perguntou-me se eu tinha ido para um curso de treinador 😂', time='18:16'),
        dict(dir='in', text='Disse-lhe que era uma aplicação de 14,90 €. Pediu-me o link na hora', time='18:16'),
    ], '21:05', 73, '4G', 'Ontem'),
    # 07
    ('pet-07.png', 'Bruno M.', 'BM', (95, 110, 79), [
        dict(dir='in', text='A Kira destruía o sofá inteiro sempre que eu saía para trabalhar', time='08:32'),
        dict(dir='out', text='E agora?', time='08:33'),
        dict(dir='in', text='Deixei de chegar a casa e encontrar almofadas no chão. A parte de chorar sozinho resolveu em 4 dias', time='08:33'),
        dict(dir='in', text='Paguei 14,90 €. Só isso.', time='08:34'),
    ], '08:47', 55, 'wifi', 'Hoje'),
    # 08
    ('pet-08.png', 'Inês P.', 'IP', (169, 79, 44), [
        dict(dir='in', text='O Zeca é filhote e mordia-me as mãos o dia todo. Eu já estava com marcas nos braços 😂', time='22:51'),
        dict(dir='out', text='E como foi?', time='22:52'),
        dict(dir='in', text='Segui as dicas para cachorro e numa semana já morde o brinquedo em vez de mim', time='22:52'),
        dict(dir='in', text='A aplicação custa menos do que um brinquedo que ele destrói em dois dias.', time='22:53'),
    ], '23:14', 36, '4G+', '15/12/2026'),
    # 09
    ('pet-09.png', 'Pedro S.', 'PS', (58, 34, 22), [
        dict(dir='in', text='O Tobias mijava em casa só nos dias de chuva. Parecia de propósito', time='19:08'),
        dict(dir='out', text='Ri-me. O meu fazia o mesmo', time='19:09'),
        dict(dir='in', text='Usei a parte do tapete higiénico e a rotina do plano. Zero acidentes há 10 dias', time='19:09'),
        dict(dir='in', text='14,90 € e acabou-se o choro.', time='19:10'),
    ], '19:26', 88, '5G', 'Hoje'),
    # 10
    ('pet-10.png', 'Carla F.', 'CF', (31, 51, 38), [
        dict(dir='in', text='A Pipoca ladrava à campainha e o vizinho de baixo já batia no teto', time='07:22'),
        dict(dir='out', text='E agora?', time='07:23'),
        dict(dir='in', text='Silêncio. Não te sei explicar, mas funciona. Só fiz o que a aplicação mandou 😂', time='07:23'),
        dict(dir='in', text='Se tivesse comprado isto no início, tinha poupado 80 € de treinador.', time='07:24'),
    ], '07:44', 19, 'wifi', 'Ontem'),
    # 11
    ('pet-11.png', 'Miguel A.', 'MA', (196, 98, 58), [
        dict(dir='in', text='Eu tinha vergonha de passear com o Bolinha. Ele puxava como um trator', time='21:12'),
        dict(dir='out', text='Isso sou eu com o meu', time='21:13'),
        dict(dir='in', text='Trela frouxa em 6 dias. O passeio passou a ser a melhor parte do dia', time='21:13'),
        dict(kind='audio', dir='in', dur='0:09', time='21:14', initials='MA', avatar=(196, 98, 58), seed=9),
    ], '21:38', 69, '4G', '16/12/2026'),
    # 12
    ('pet-12.png', 'Rita L.', 'RL', (169, 79, 44), [
        dict(dir='in', text='O Nico chorava à porta toda quando eu saía.', time='09:58'),
        dict(dir='in', text='Comecei a seguir o plano de 21 dias e deixei de ouvir o choro ao fim de 3 dias', time='09:59'),
        dict(dir='out', text='A sério? 😂', time='10:00'),
        dict(dir='in', text='Já não tenho de sair de casa a correr. 14,90 € muito bem gastos', time='10:00'),
    ], '10:15', 42, 'wifi', 'Hoje'),
]

for fn, name, initials, color, msgs, t, bat, net, chip in CONVERSAS:
    make_print(fn, name, initials, color, msgs, t, bat, net, chip)
