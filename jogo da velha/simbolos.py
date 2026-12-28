# -*- coding: utf-8 -*-
# SIMBOLOS - desenho em alta qualidade (4x anti-aliasing via Pillow, com fallback no Canvas).
# Cada símbolo tem contorno nítido, preenchimento suave e sombra sutil como um ícone vetorial.

import math
import tkinter as tk
from widgets import misturar, retangulo_arredondado

_CACHE_SIMBOLOS = {}


def _hex_rgba(cor_hex, alpha=255):
    cor_hex = cor_hex.lstrip("#")
    return (int(cor_hex[0:2], 16), int(cor_hex[2:4], 16), int(cor_hex[4:6], 16), alpha)


def _pontos_rotacionados(pontos, cx, cy, ang):
    """Gira uma lista de pares (x, y) em torno de (cx, cy)."""
    ca, sa = math.cos(ang), math.sin(ang)
    saida = []
    for x, y in pontos:
        saida.extend([cx + x * ca - y * sa, cy + x * sa + y * ca])
    return saida


def _linha_arredondada_pil(draw, x1, y1, x2, y2, cor, largura):
    draw.line((x1, y1, x2, y2), fill=cor, width=largura)
    r = largura / 2
    draw.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=cor)
    draw.ellipse((x2 - r, y2 - r, x2 + r, y2 + r), fill=cor)


def _poligono_arredondado_pil(draw, pts_flat, fill, outline, width):
    """Desenha polígono com cantos arredondados (efeito SVG stroke-linejoin='round')."""
    if fill is not None:
        draw.polygon(pts_flat, fill=fill)
    if outline is not None and width > 0:
        n = len(pts_flat) // 2
        for i in range(n):
            x1, y1 = pts_flat[2 * i], pts_flat[2 * i + 1]
            x2, y2 = pts_flat[2 * ((i + 1) % n)], pts_flat[2 * ((i + 1) % n) + 1]
            _linha_arredondada_pil(draw, x1, y1, x2, y2, outline, width)


def _desenhar_pil(simbolo, tam_px, cor, cor_fundo):
    """Renderiza o símbolo em resolução 4x com sombra suave e reduz com LANCZOS."""
    from PIL import Image, ImageDraw, ImageFilter, ImageTk

    chave = (simbolo, tam_px, cor, cor_fundo)
    if chave in _CACHE_SIMBOLOS:
        return _CACHE_SIMBOLOS[chave]

    aa = 4
    w = tam_px * aa
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    sombra_layer = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ds = ImageDraw.Draw(sombra_layer)

    cx, cy = w / 2, w / 2 - aa * 0.6
    r = w * 0.37
    esp = max(6, int(round(w * 0.088)))
    esp_borda = max(5, int(round(w * 0.068)))
    c_outline = _hex_rgba(cor, 255)
    c_fill = _hex_rgba(misturar(cor, cor_fundo, 0.32), 255)
    c_fill_oco = _hex_rgba(misturar(cor, cor_fundo, 0.10), 255)
    c_sombra = _hex_rgba(cor, 65)

    def desenhar_em(d, col_out, col_in, col_oco, dy=0):
        yc = cy + dy
        if simbolo == "X":
            dd = r * 0.78
            _linha_arredondada_pil(d, cx - dd, yc - dd, cx + dd, yc + dd, col_out, esp)
            _linha_arredondada_pil(d, cx + dd, yc - dd, cx - dd, yc + dd, col_out, esp)
        elif simbolo == "O":
            dd = r * 0.80
            d.ellipse((cx - dd, yc - dd, cx + dd, yc + dd), outline=col_out, width=esp)
        elif simbolo == "▲":
            rr = r * 0.88
            pts = [cx, yc - rr * 0.92,
                   cx + rr * 0.88, yc + rr * 0.66,
                   cx - rr * 0.88, yc + rr * 0.66]
            _poligono_arredondado_pil(d, pts, col_in, col_out, esp_borda)
        elif simbolo == "■":
            dd = r * 0.72
            d.rounded_rectangle((cx - dd, yc - dd, cx + dd, yc + dd),
                                radius=max(6, int(round(r * 0.24))),
                                fill=col_oco, outline=col_out, width=esp_borda)
        elif simbolo == "★":
            r_ext = r * 0.95
            r_int = r_ext * 0.44
            pts = []
            for i in range(10):
                ang = -math.pi / 2 + i * math.pi / 5
                ri = r_ext if i % 2 == 0 else r_int
                pts.extend([cx + ri * math.cos(ang), yc + ri * math.sin(ang)])
            _poligono_arredondado_pil(d, pts, col_in, col_out, max(4, int(round(esp_borda * 0.78))))
        elif simbolo == "folha":
            ang = math.radians(-35)
            pts_rel = [
                (0, -r * 0.94), (r * 0.44, -r * 0.42), (r * 0.52, r * 0.14),
                (r * 0.28, r * 0.58), (0, r * 0.68), (-r * 0.28, r * 0.58),
                (-r * 0.52, r * 0.14), (-r * 0.44, -r * 0.42),
            ]
            _poligono_arredondado_pil(d, _pontos_rotacionados(pts_rel, cx, yc, ang),
                                      col_in, col_out, esp_borda)
            eixo = _pontos_rotacionados([(0, -r * 0.60), (0, r * 0.90)], cx, yc, ang)
            _linha_arredondada_pil(d, *eixo, col_out, max(4, int(round(esp_borda * 0.7))))
            for lado in (-1, 1):
                nerv = _pontos_rotacionados([(0, r * 0.10), (lado * r * 0.26, -r * 0.14)], cx, yc, ang)
                _linha_arredondada_pil(d, *nerv, col_out, max(3, int(round(esp_borda * 0.55))))
        elif simbolo == "bolsa":
            d.ellipse((cx - r * 0.64, yc - r * 0.22, cx + r * 0.64, yc + r * 0.86),
                      fill=col_in, outline=col_out, width=esp_borda)
            topo = [cx - r * 0.36, yc - r * 0.80, cx, yc - r * 0.66,
                    cx + r * 0.36, yc - r * 0.80, cx + r * 0.22, yc - r * 0.28,
                    cx - r * 0.22, yc - r * 0.28]
            _poligono_arredondado_pil(d, topo, col_in, col_out, max(4, int(round(esp_borda * 0.85))))
            _linha_arredondada_pil(d, cx - r * 0.28, yc - r * 0.28,
                                   cx + r * 0.28, yc - r * 0.28, col_out, esp_borda)
            # desenho vetorial do '$' no centro da bolsa
            sw, sh = r * 0.18, r * 0.26
            sy = yc + r * 0.32
            _linha_arredondada_pil(d, cx, sy - sh * 1.25, cx, sy + sh * 1.25,
                                   col_out, max(3, int(round(esp_borda * 0.55))))
            _linha_arredondada_pil(d, cx + sw, sy - sh * 0.7, cx - sw, sy - sh * 0.4,
                                   col_out, max(3, int(round(esp_borda * 0.55))))
            _linha_arredondada_pil(d, cx - sw, sy - sh * 0.4, cx + sw, sy + sh * 0.35,
                                   col_out, max(3, int(round(esp_borda * 0.55))))
            _linha_arredondada_pil(d, cx + sw, sy + sh * 0.35, cx - sw, sy + sh * 0.75,
                                   col_out, max(3, int(round(esp_borda * 0.55))))
        elif simbolo == "espada":
            ang = math.radians(40)
            lam = [(0, -r * 0.96), (r * 0.17, -r * 0.62), (r * 0.15, r * 0.28),
                   (-r * 0.15, r * 0.28), (-r * 0.17, -r * 0.62)]
            _poligono_arredondado_pil(d, _pontos_rotacionados(lam, cx, yc, ang),
                                      col_in, col_out, max(4, int(round(esp_borda * 0.8))))
            fenda = _pontos_rotacionados([(0, -r * 0.68), (0, r * 0.20)], cx, yc, ang)
            _linha_arredondada_pil(d, *fenda, col_out, max(3, int(round(esp_borda * 0.5))))
            guarda = _pontos_rotacionados([(-r * 0.42, r * 0.30), (r * 0.42, r * 0.30)], cx, yc, ang)
            _linha_arredondada_pil(d, *guarda, col_out, max(5, int(round(esp_borda * 1.1))))
            cabo = _pontos_rotacionados([(0, r * 0.32), (0, r * 0.76)], cx, yc, ang)
            _linha_arredondada_pil(d, *cabo, col_out, max(5, int(round(esp_borda * 1.0))))
            px, py = _pontos_rotacionados([(0, r * 0.84)], cx, yc, ang)
            rp = max(4, r * 0.13)
            d.ellipse((px - rp, py - rp, px + rp, py + rp), fill=col_out)
        elif simbolo == "chama":
            ext = [cx, yc - r * 0.94, cx + r * 0.44, yc - r * 0.32,
                   cx + r * 0.68, yc + r * 0.16, cx + r * 0.48, yc + r * 0.76,
                   cx, yc + r * 0.88, cx - r * 0.52, yc + r * 0.72,
                   cx - r * 0.66, yc + r * 0.10, cx - r * 0.24, yc - r * 0.42]
            _poligono_arredondado_pil(d, ext, col_in, col_out, esp_borda)
            inn = [cx + r * 0.04, yc - r * 0.12, cx + r * 0.30, yc + r * 0.28,
                   cx + r * 0.20, yc + r * 0.66, cx, yc + r * 0.74,
                   cx - r * 0.22, yc + r * 0.64, cx - r * 0.26, yc + r * 0.22]
            d.polygon(inn, fill=col_out)
        elif simbolo == "raio":
            pts = [cx + r * 0.16, yc - r * 0.94, cx - r * 0.54, yc + r * 0.06,
                   cx - r * 0.04, yc + r * 0.06, cx - r * 0.22, yc + r * 0.94,
                   cx + r * 0.56, yc - r * 0.08, cx + r * 0.06, yc - r * 0.08]
            _poligono_arredondado_pil(d, pts, col_in, col_out, max(4, int(round(esp_borda * 0.85))))

    # sombra sutil embaixo + forma principal nítida por cima
    desenhar_em(ds, c_sombra, c_sombra, c_sombra, dy=aa * 2.0)
    sombra_layer = sombra_layer.filter(ImageFilter.GaussianBlur(radius=aa * 1.4))
    desenhar_em(draw, c_outline, c_fill, c_fill_oco, dy=0)
    combinada = Image.alpha_composite(sombra_layer, img)
    final = combinada.resize((tam_px, tam_px), Image.LANCZOS)
    photo = ImageTk.PhotoImage(final)

    if len(_CACHE_SIMBOLOS) > 160:
        _CACHE_SIMBOLOS.clear()
    _CACHE_SIMBOLOS[chave] = photo
    return photo


def _desenhar_fallback_canvas(c, simbolo, cx, cy, raio, cor, esp, cor_fundo, tags):
    """Fallback em Canvas puro caso Pillow não esteja instalada."""
    esp_borda = max(2, int(round(esp * 0.68)))
    cor_suave = misturar(cor, cor_fundo, 0.35)
    cor_fill = misturar(cor, cor_fundo, 0.32)
    cor_oco = misturar(cor, cor_fundo, 0.10)

    if simbolo == "X":
        d = raio * 0.78
        for sx, sy, ex, ey in ((cx - d, cy - d, cx + d, cy + d),
                               (cx + d, cy - d, cx - d, cy + d)):
            c.create_line(sx, sy, ex, ey, fill=cor_suave, width=esp + 2, capstyle=tk.ROUND, tags=tags)
            c.create_line(sx, sy, ex, ey, fill=cor, width=esp, capstyle=tk.ROUND, tags=tags)
    elif simbolo == "O":
        d = raio * 0.80
        c.create_oval(cx - d, cy - d, cx + d, cy + d, outline=cor_suave, width=esp + 2, tags=tags)
        c.create_oval(cx - d, cy - d, cx + d, cy + d, outline=cor, width=esp, tags=tags)
    elif simbolo == "▲":
        r = raio * 0.88
        c.create_polygon([cx, cy - r, cx + r * 0.90, cy + r * 0.70, cx - r * 0.90, cy + r * 0.70],
                         fill=cor_fill, outline=cor, width=esp_borda, tags=tags)
    elif simbolo == "■":
        d = raio * 0.74
        retangulo_arredondado(c, cx - d, cy - d, cx + d, cy + d,
                              max(3, raio * 0.24), fill=cor_oco, outline=cor,
                              width=esp_borda, tags=tags)
    elif simbolo == "★":
        r_ext, r_int = raio * 0.94, raio * 0.94 * 0.43
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            ri = r_ext if i % 2 == 0 else r_int
            pts.extend([cx + ri * math.cos(ang), cy + ri * math.sin(ang)])
        c.create_polygon(pts, fill=cor_fill, outline=cor, width=esp_borda, tags=tags)
    else:
        etiquetas = {"folha": "🍃", "bolsa": "💰", "espada": "⚔", "chama": "🔥", "raio": "⚡"}
        c.create_text(cx, cy, text=etiquetas.get(simbolo, simbolo), fill=cor,
                      font=("Arial", -max(10, int(round(raio * 1.5))), "bold"), tags=tags)


def desenhar_simbolo_vetor(c, simbolo, cx, cy, raio, cor, espessura=None, tags=(), cor_fundo="#FFFFFF"):
    """Desenha qualquer um dos 10 símbolos em alta nitidez (Pillow 4x ou fallback Canvas)."""
    tam_px = max(16, int(round(raio * 2.6)))
    try:
        img = _desenhar_pil(simbolo, tam_px, cor, cor_fundo)
        c.create_image(cx, cy, image=img, tags=tags)
    except Exception:
        esp = espessura if espessura is not None else max(3, int(round(raio * 0.26)))
        _desenhar_fallback_canvas(c, simbolo, cx, cy, raio, cor, esp, cor_fundo, tags)
