# -*- coding: utf-8 -*-
# TABULEIRO - desenho limpo do 3x3 (#), 4x4 (Losango Diamante) e 5x5 (Pirâmide Triangular).

import math
import tkinter as tk
from config import LADO_MAX, MARGEM, ESCALA_MAX, RAIZ3
from widgets import misturar
from estilo_visual import tema_cores
from simbolos import desenhar_simbolo_vetor

_CACHE_MOLDURA_TAB = {}


def _hex_rgba(cor_hex, alpha=255):
    cor_hex = cor_hex.lstrip("#")
    return (int(cor_hex[0:2], 16), int(cor_hex[2:4], 16), int(cor_hex[4:6], 16), alpha)


def _linha_pil(draw, x1, y1, x2, y2, cor, largura):
    draw.line((x1, y1, x2, y2), fill=cor, width=largura)
    r = largura / 2
    draw.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=cor)
    draw.ellipse((x2 - r, y2 - r, x2 + r, y2 + r), fill=cor)


def _poligono_borda_pil(draw, pts, fill, outline, largura):
    if fill is not None:
        draw.polygon(pts, fill=fill)
    if outline is not None and largura > 0:
        n = len(pts) // 2
        for i in range(n):
            x1, y1 = pts[2 * i], pts[2 * i + 1]
            x2, y2 = pts[2 * ((i + 1) % n)], pts[2 * ((i + 1) % n) + 1]
            _linha_pil(draw, x1, y1, x2, y2, outline, largura)


def _triangulo_vertices(r, c):
    """Retorna os 3 vértices (x, y) e o centroide de uma casa (r, c) da pirâmide."""
    h = RAIZ3 / 2
    k = c // 2
    if c % 2 == 0:  # triângulo apontando para cima
        pts = [
            (k - r * 0.5, r * h),
            (k - r * 0.5 + 0.5, (r + 1) * h),
            (k - r * 0.5 - 0.5, (r + 1) * h),
        ]
        centro = (k - r * 0.5, (r + 2 / 3) * h)
    else:           # triângulo invertido
        pts = [
            (k - r * 0.5, r * h),
            (k - r * 0.5 + 1.0, r * h),
            (k - r * 0.5 + 0.5, (r + 1) * h),
        ]
        centro = (k - r * 0.5 + 0.5, (r + 1 / 3) * h)
    return pts, centro


def _diamante_vertices(q, r, tamanho):
    """Retorna os 4 vértices (x, y) e o centro de uma casa (q, r) do losango."""
    meio = (tamanho - 1) / 2
    s2 = math.sqrt(2)
    dq, dr = q - meio, r - meio
    cx, cy = (dq - dr) / s2, (dq + dr) / s2
    d = 1 / s2
    pts = [(cx, cy - d), (cx + d, cy), (cx, cy + d), (cx - d, cy)]
    return pts, (cx, cy)


def _overlay_diamante_pil(larg, alt, escala, desloc_x, desloc_y, n, tema):
    """Renderiza a moldura decorativa e a grade diagonal do 4x4 em 4x anti-aliasing."""
    from PIL import Image, ImageDraw, ImageTk

    chave = ("diamante", larg, alt, round(escala, 1), n, tema["grade"], tema["fundo"])
    if chave in _CACHE_MOLDURA_TAB:
        return _CACHE_MOLDURA_TAB[chave]

    aa = 4
    w, h = larg * aa, alt * aa
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx = desloc_x * aa
    cy = desloc_y * aa
    sc = escala * aa
    s2 = math.sqrt(2)
    d1 = (n / s2) * sc
    d2 = d1 + sc * 0.24
    d3 = d2 + sc * 0.14

    c_grade = _hex_rgba(tema["grade"], 255)
    c_faixa = _hex_rgba(misturar(tema["grade"], tema["fundo"], 0.24), 255)
    esp_ext = max(6, int(round(sc * 0.055)))
    esp_int = max(4, int(round(sc * 0.038)))

    # Faixa externa decorativa do losango (com borda transparente por dentro)
    ext = [cx, cy - d2, cx + d2, cy, cx, cy + d2, cx - d2, cy]
    inn = [cx, cy - d1, cx + d1, cy, cx, cy + d1, cx - d1, cy]
    _poligono_borda_pil(draw, ext, c_faixa, c_grade, esp_ext)
    draw.polygon(inn, fill=(0, 0, 0, 0))
    _poligono_borda_pil(draw, inn, None, c_grade, esp_int)

    # Acentos geométricos nas 4 pontas (estilo diamante/futurista)
    cap = sc * 0.18
    for vx, vy, sx, sy in ((0, -d3, 1, 1), (d3, 0, -1, 1), (0, d3, 1, -1), (-d3, 0, 1, 1)):
        px, py = cx + vx, cy + vy
        if vx == 0:
            _linha_pil(draw, px - cap, py + sy * cap, px, py, c_grade, esp_ext)
            _linha_pil(draw, px, py, px + cap, py + sy * cap, c_grade, esp_ext)
        else:
            _linha_pil(draw, px + sx * cap, py - cap, px, py, c_grade, esp_ext)
            _linha_pil(draw, px, py, px + sx * cap, py + cap, c_grade, esp_ext)

    # Grade interna 4x4 diagonal
    meio = n / 2
    for i in range(1, n):
        t = i - meio
        # linhas /
        a1 = (cx + (t - (-meio)) / s2 * sc, cy + (t + (-meio)) / s2 * sc)
        a2 = (cx + (t - meio) / s2 * sc, cy + (t + meio) / s2 * sc)
        _linha_pil(draw, a1[0], a1[1], a2[0], a2[1], c_grade, esp_int)
        # linhas \
        b1 = (cx + ((-meio) - t) / s2 * sc, cy + ((-meio) + t) / s2 * sc)
        b2 = (cx + (meio - t) / s2 * sc, cy + (meio + t) / s2 * sc)
        _linha_pil(draw, b1[0], b1[1], b2[0], b2[1], c_grade, esp_int)

    final = img.resize((larg, alt), Image.LANCZOS)
    photo = ImageTk.PhotoImage(final)
    if len(_CACHE_MOLDURA_TAB) > 24:
        _CACHE_MOLDURA_TAB.clear()
    _CACHE_MOLDURA_TAB[chave] = photo
    return photo


def _overlay_piramide_pil(larg, alt, escala, desloc_x, desloc_y, camadas, tema):
    """Renderiza a moldura triangular decorativa e as 25 casas da pirâmide em 4x anti-aliasing."""
    from PIL import Image, ImageDraw, ImageTk

    chave = ("piramide", larg, alt, round(escala, 1), camadas, tema["grade"], tema["fundo"])
    if chave in _CACHE_MOLDURA_TAB:
        return _CACHE_MOLDURA_TAB[chave]

    aa = 4
    w, h = larg * aa, alt * aa
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    dx, dy = desloc_x * aa, desloc_y * aa
    sc = escala * aa
    ht = RAIZ3 / 2

    def pt(ux, uy):
        return dx + ux * sc, dy + uy * sc

    c_grade = _hex_rgba(tema["grade"], 255)
    c_faixa = _hex_rgba(misturar(tema["grade"], tema["fundo"], 0.24), 255)
    esp_ext = max(6, int(round(sc * 0.055)))
    esp_int = max(4, int(round(sc * 0.036)))

    # Triângulo interno (exato das 5 camadas) e externo (moldura Chanfrada)
    inn_pts = [*pt(0, 0), *pt(camadas * 0.5, camadas * ht), *pt(-camadas * 0.5, camadas * ht)]
    pad_y = 0.24
    pad_x = pad_y * RAIZ3
    ext_pts = [
        *pt(0, -pad_y * 1.4),
        *pt(camadas * 0.5 + pad_x, camadas * ht + pad_y * 0.7),
        *pt(-camadas * 0.5 - pad_x, camadas * ht + pad_y * 0.7),
    ]
    _poligono_borda_pil(draw, ext_pts, c_faixa, c_grade, esp_ext)
    draw.polygon(inn_pts, fill=(0, 0, 0, 0))
    _poligono_borda_pil(draw, inn_pts, None, c_grade, esp_int)

    # Colchetes futuristas nos cantos superiores ao redor da pirâmide
    bx = camadas * 0.42
    by_top = -pad_y * 1.0
    by_mid = camadas * ht * 0.22
    for lado in (-1, 1):
        p1 = pt(lado * (bx * 0.35), by_top)
        p2 = pt(lado * bx, by_top)
        p3 = pt(lado * bx, by_mid)
        _linha_pil(draw, p1[0], p1[1], p2[0], p2[1], c_grade, max(4, int(round(esp_int * 0.85))))
        _linha_pil(draw, p2[0], p2[1], p3[0], p3[1], c_grade, max(4, int(round(esp_int * 0.85))))

    # Grade triangular interna
    for r in range(1, camadas):
        # linhas horizontais
        a1, a2 = pt(-r * 0.5, r * ht), pt(r * 0.5, r * ht)
        _linha_pil(draw, a1[0], a1[1], a2[0], a2[1], c_grade, esp_int)
        # linhas diagonais paralelas ao lado esquerdo (/)
        b1, b2 = pt(r - camadas * 0.5, camadas * ht), pt(r * 0.5, r * ht)
        _linha_pil(draw, b1[0], b1[1], b2[0], b2[1], c_grade, esp_int)
        # linhas diagonais paralelas ao lado direito (\)
        c1, c2 = pt(-r * 0.5, r * ht), pt(-r + camadas * 0.5, camadas * ht)
        _linha_pil(draw, c1[0], c1[1], c2[0], c2[1], c_grade, esp_int)

    final = img.resize((larg, alt), Image.LANCZOS)
    photo = ImageTk.PhotoImage(final)
    if len(_CACHE_MOLDURA_TAB) > 24:
        _CACHE_MOLDURA_TAB.clear()
    _CACHE_MOLDURA_TAB[chave] = photo
    return photo


def desenhar_tabuleiro(c, jogo, ao_clicar):
    """Apaga e desenha o tabuleiro atual (3x3, 4x4 Diamante, 5x5 Pirâmide, Hex ou Infinito)."""
    c.delete("all")
    tema = tema_cores(jogo.tema_atual)
    c.configure(bg=tema["fundo"])

    largura = c.winfo_width()
    altura = c.winfo_height()
    if largura < 50 or altura < 50:
        return

    casas = jogo.coordenadas_visiveis()
    tipo = jogo.modo["tipo"]

    def geom(casa):
        if tipo == "hexagono":
            q, r = casa
            cx, cy = RAIZ3 * (q + r / 2), 1.5 * r
            pts = [(cx + 0.94 * math.cos(math.radians(60 * i - 30)),
                    cy + 0.94 * math.sin(math.radians(60 * i - 30))) for i in range(6)]
            return pts, (cx, cy)
        if tipo == "diamante":
            return _diamante_vertices(casa[0], casa[1], jogo.modo["tamanho"])
        if tipo == "piramide":
            return _triangulo_vertices(casa[0], casa[1])
        q, r = casa
        return [(q - 0.5, r - 0.5), (q + 0.5, r - 0.5), (q + 0.5, r + 0.5), (q - 0.5, r + 0.5)], (q, r)

    todos_pts = [p for k in casas for p in geom(k)[0]]
    min_x = min(p[0] for p in todos_pts)
    max_x = max(p[0] for p in todos_pts)
    min_y = min(p[1] for p in todos_pts)
    max_y = max(p[1] for p in todos_pts)
    folga_ext = 0.48 if tipo in ("diamante", "piramide") else 0.0

    margem = max(MARGEM, int(round(min(largura, altura) * 0.04)))
    lado = min(largura, altura, LADO_MAX) - 2 * margem
    escala = min(lado / ((max_x - min_x) + 2 * folga_ext),
                 lado / ((max_y - min_y) + 2 * folga_ext), ESCALA_MAX)
    desloc_x = (largura - (max_x - min_x) * escala) / 2 - min_x * escala
    desloc_y = (altura - (max_y - min_y) * escala) / 2 - min_y * escala

    # 1) Áreas clicáveis (e destaque suave nas casas vencedoras)
    centros = {}
    for casa in casas:
        pts_rel, (ux, uy) = geom(casa)
        cx, cy = ux * escala + desloc_x, uy * escala + desloc_y
        centros[casa] = (cx, cy)
        tag = f"c{casa[0]}_{casa[1]}"
        ganhou = casa in jogo.linha_vencedora
        cor_casa = tema["vitoria_fundo"] if ganhou else tema["fundo"]
        pts_abs = [coord for px, py in pts_rel for coord in (px * escala + desloc_x, py * escala + desloc_y)]
        borda_pol = tema["grade"] if tipo == "hexagono" else ""
        c.create_polygon(pts_abs, fill=cor_casa, outline=borda_pol,
                         width=max(2, int(round(escala / 45))) if borda_pol else 0,
                         tags=(tag,))
        c.tag_bind(tag, "<Button-1>", lambda evento, k=casa: ao_clicar(k))

    # 2) Grade / moldura do tabuleiro
    if tipo == "diamante":
        try:
            img_ov = _overlay_diamante_pil(largura, altura, escala, desloc_x, desloc_y,
                                           jogo.modo["tamanho"], tema)
            c._overlay_img = img_ov
            c.create_image(largura / 2, altura / 2, image=img_ov, state="disabled")
        except Exception:
            for casa in casas:
                pts_rel, _ = geom(casa)
                pts_abs = [coord for px, py in pts_rel for coord in (px * escala + desloc_x, py * escala + desloc_y)]
                c.create_polygon(pts_abs, fill="", outline=tema["grade"],
                                 width=max(2, int(round(escala * 0.04))), state="disabled")
    elif tipo == "piramide":
        try:
            img_ov = _overlay_piramide_pil(largura, altura, escala, desloc_x, desloc_y,
                                           jogo.modo["camadas"], tema)
            c._overlay_img = img_ov
            c.create_image(largura / 2, altura / 2, image=img_ov, state="disabled")
        except Exception:
            for casa in casas:
                pts_rel, _ = geom(casa)
                pts_abs = [coord for px, py in pts_rel for coord in (px * escala + desloc_x, py * escala + desloc_y)]
                c.create_polygon(pts_abs, fill="", outline=tema["grade"],
                                 width=max(2, int(round(escala * 0.04))), state="disabled")
    elif tipo != "hexagono":
        esp_grade = max(3, int(round(escala * 0.055)))
        x_ini = min_x * escala + desloc_x + escala * 0.04
        x_fim = max_x * escala + desloc_x - escala * 0.04
        y_ini = min_y * escala + desloc_y + escala * 0.04
        y_fim = max_y * escala + desloc_y - escala * 0.04
        qs_unicos = sorted({k[0] for k in casas})
        rs_unicos = sorted({k[1] for k in casas})
        for q in qs_unicos[1:]:
            gx = (q - 0.5) * escala + desloc_x
            c.create_line(gx, y_ini, gx, y_fim, fill=tema["grade"],
                          width=esp_grade, capstyle=tk.ROUND, state="disabled")
        for r in rs_unicos[1:]:
            gy = (r - 0.5) * escala + desloc_y
            c.create_line(x_ini, gy, x_fim, gy, fill=tema["grade"],
                          width=esp_grade, capstyle=tk.ROUND, state="disabled")

    # 3) Peças desenhadas por cima
    fator_raio = {"hexagono": 0.45, "diamante": 0.28, "piramide": 0.21}.get(tipo, 0.31)
    fator_esp = {"hexagono": 0.09, "diamante": 0.070, "piramide": 0.055}.get(tipo, 0.075)
    for casa, jogador in jogo.pecas.items():
        if casa not in centros:
            continue
        cx, cy = centros[casa]
        tag = f"c{casa[0]}_{casa[1]}"
        cor = jogo.cores[jogador]
        simbolo = jogo.simbolo(jogador)
        raio = escala * fator_raio
        esp = max(3, int(round(escala * fator_esp)))
        cor_casa = tema["vitoria_fundo"] if casa in jogo.linha_vencedora else tema["fundo"]
        desenhar_simbolo_vetor(c, simbolo, cx, cy, raio, cor, espessura=esp,
                               tags=(tag,), cor_fundo=cor_casa)

    # 4) Traço vencedor ligando a primeira e a última peça da linha
    if jogo.linha_vencedora and len(jogo.linha_vencedora) >= 2:
        pts_win = sorted(jogo.linha_vencedora)
        p1, p2 = pts_win[0], pts_win[-1]
        if p1 in centros and p2 in centros:
            x1, y1 = centros[p1]
            x2, y2 = centros[p2]
            c.create_line(x1, y1, x2, y2, fill=tema["vitoria"],
                          width=max(5, int(round(escala * 0.075))),
                          capstyle=tk.ROUND, state="disabled")
