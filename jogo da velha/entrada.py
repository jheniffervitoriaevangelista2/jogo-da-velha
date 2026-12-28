# -*- coding: utf-8 -*-
# TELA 1: ENTRADA - fundo claro suave sem recortes, tabuleiro inclinado nítido e botão em pílula.

import math
import tkinter as tk
from config import FONTE_MARCADOR
from widgets import calcular_escala, escalar_fonte, misturar
from estilo_visual import BotaoPilula, desenhar_fundo_suave, tema_cores


def _rotacionar(x, y, cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return cx + x * ca - y * sa, cy + x * sa + y * ca


def _linha_arredondada_pil(draw, x1, y1, x2, y2, cor, largura):
    """Desenha linha com pontas arredondadas na Pillow."""
    draw.line((x1, y1, x2, y2), fill=cor, width=largura)
    r = largura / 2
    draw.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=cor)
    draw.ellipse((x2 - r, y2 - r, x2 + r, y2 + r), fill=cor)


def _renderizar_tabuleiro_pil(tam, tema):
    """Renderiza o tabuleiro inclinado em 4x resolução e reduz com LANCZOS (sem serrilhado)."""
    from PIL import Image, ImageDraw, ImageTk

    aa = 4
    w = tam * aa
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = w / 2, w / 2
    g = w * 0.80
    step = g / 3
    meio = g / 2
    ang = math.radians(-10)
    esp_grade = max(12, int(round(w * 0.025)))

    for offset in (-step / 2, step / 2):
        x1, y1 = _rotacionar(offset, -meio, cx, cy, ang)
        x2, y2 = _rotacionar(offset, meio, cx, cy, ang)
        _linha_arredondada_pil(draw, x1, y1, x2, y2, tema["grade"], esp_grade)
        x1, y1 = _rotacionar(-meio, offset, cx, cy, ang)
        x2, y2 = _rotacionar(meio, offset, cx, cy, ang)
        _linha_arredondada_pil(draw, x1, y1, x2, y2, tema["grade"], esp_grade)

    pecas = {(-1, -1): "X", (1, -1): "O", (0, 0): "X", (-1, 1): "O", (1, 1): "X"}
    r_peca = step * 0.28
    esp_peca = max(12, int(round(w * 0.026)))
    for (gx, gy), tipo in pecas.items():
        if tipo == "X":
            cor = tema["peca_0"]
            for dx1, dy1, dx2, dy2 in ((-r_peca, -r_peca, r_peca, r_peca),
                                       (r_peca, -r_peca, -r_peca, r_peca)):
                ax, ay = _rotacionar(gx * step + dx1, gy * step + dy1, cx, cy, ang)
                bx, by = _rotacionar(gx * step + dx2, gy * step + dy2, cx, cy, ang)
                _linha_arredondada_pil(draw, ax, ay, bx, by, cor, esp_peca)
        else:
            px, py = _rotacionar(gx * step, gy * step, cx, cy, ang)
            draw.ellipse((px - r_peca, py - r_peca, px + r_peca, py + r_peca),
                         outline=tema["peca_1"], width=esp_peca)

    img = img.resize((tam, tam), Image.LANCZOS)
    return ImageTk.PhotoImage(img)


class TelaEntrada(tk.Frame):
    def __init__(self, janela, app):
        super().__init__(janela, bg="#FFFFFF")
        self.app = app
        self._escala = 1.0
        self._job_redim = None
        self._img_tab = None

        tema = tema_cores(app.jogo.tema_atual)
        self.fundo_canvas = tk.Canvas(self, bg=tema["fundo"], highlightthickness=0)
        self.fundo_canvas.place(x=0, y=0, relwidth=1, relheight=1)

        self.botao_iniciar = BotaoPilula(
            self, "COMEÇAR JOGO", lambda: app.mostrar("modo"),
            estilo="preenchido", altura=60, raio=28,
            fonte=(FONTE_MARCADOR, 18), fundo_pai=tema["fundo"]
        )
        self.botao_iniciar.place(relx=0.5, rely=0.80, anchor="center", width=320)

        self.bind("<Configure>", self._ao_redimensionar)

    def _ao_redimensionar(self, evento):
        if evento.widget is not self:
            return
        if self._job_redim is not None:
            self.after_cancel(self._job_redim)
        self._job_redim = self.after(15, lambda: self._redesenhar(forcar=True))

    def _redesenhar(self, forcar=False):
        self._job_redim = None
        l, a = self.winfo_width(), self.winfo_height()
        if l < 100 or a < 100:
            return
        s = calcular_escala(l, a, 380, 500, margem=64)
        if not forcar and abs(s - self._escala) < 0.015:
            return
        self._escala = s

        tema = tema_cores(self.app.jogo.tema_atual)
        self.configure(bg=tema["fundo"])
        desenhar_fundo_suave(self.fundo_canvas, tema["fundo"], tema["brilho"])

        cx, cy = l / 2, a / 2
        alt_total = 490 * s
        topo = cy - alt_total / 2

        # Título desenhado direto no canvas de fundo (sem caixa branca tampando o brilho)
        y_titulo = topo + 55 * s
        self.fundo_canvas.create_text(
            cx, y_titulo, text="JOGO DA\nVELHA",
            font=escalar_fonte((FONTE_MARCADOR, 38), s),
            fill=tema.get("titulo_cor", tema["primaria"]), justify="center"
        )

        # Mini tabuleiro inclinado (4x supersampled via Pillow, ou suavizado no Canvas)
        tam_tab = max(180, int(round(268 * s)))
        y_tab = topo + 258 * s
        try:
            self._img_tab = _renderizar_tabuleiro_pil(tam_tab, tema)
            self.fundo_canvas.create_image(cx, y_tab, image=self._img_tab)
        except Exception:
            self._img_tab = None
            self._desenhar_tabuleiro_canvas(cx, y_tab, tam_tab, s, tema)

        # Botão centralizado embaixo
        y_btn = topo + 454 * s
        larg_btn = max(220, int(round(320 * s)))
        self.botao_iniciar.aplicar_tema(tema, fundo_pai=tema["fundo"])
        self.botao_iniciar.atualizar_escala(s)
        self.botao_iniciar.place_configure(relx=0, rely=0, x=cx, y=y_btn,
                                           anchor="center", width=larg_btn)

    def _desenhar_tabuleiro_canvas(self, cx, cy, tam, s, tema):
        """Fallback caso Pillow não esteja disponível: desenha com borda suavizada no Canvas."""
        c = self.fundo_canvas
        g = tam * 0.80
        step = g / 3
        meio = g / 2
        ang = math.radians(-10)
        esp_grade = max(4, int(round(6 * s)))
        grade_suave = misturar(tema["grade"], tema["fundo"], 0.40)

        for offset in (-step / 2, step / 2):
            for x1, y1, x2, y2 in (
                (*_rotacionar(offset, -meio, cx, cy, ang), *_rotacionar(offset, meio, cx, cy, ang)),
                (*_rotacionar(-meio, offset, cx, cy, ang), *_rotacionar(meio, offset, cx, cy, ang)),
            ):
                c.create_line(x1, y1, x2, y2, fill=grade_suave, width=esp_grade + 2, capstyle=tk.ROUND)
                c.create_line(x1, y1, x2, y2, fill=tema["grade"], width=esp_grade, capstyle=tk.ROUND)

        pecas = {(-1, -1): "X", (1, -1): "O", (0, 0): "X", (-1, 1): "O", (1, 1): "X"}
        r_peca = step * 0.28
        esp_peca = max(4, int(round(6.5 * s)))
        for (gx, gy), tipo in pecas.items():
            if tipo == "X":
                cor = tema["peca_0"]
                suave = misturar(cor, tema["fundo"], 0.40)
                for dx1, dy1, dx2, dy2 in ((-r_peca, -r_peca, r_peca, r_peca),
                                           (r_peca, -r_peca, -r_peca, r_peca)):
                    ax, ay = _rotacionar(gx * step + dx1, gy * step + dy1, cx, cy, ang)
                    bx, by = _rotacionar(gx * step + dx2, gy * step + dy2, cx, cy, ang)
                    c.create_line(ax, ay, bx, by, fill=suave, width=esp_peca + 2, capstyle=tk.ROUND)
                    c.create_line(ax, ay, bx, by, fill=cor, width=esp_peca, capstyle=tk.ROUND)
            else:
                cor = tema["peca_1"]
                suave = misturar(cor, tema["fundo"], 0.40)
                px, py = _rotacionar(gx * step, gy * step, cx, cy, ang)
                c.create_oval(px - r_peca, py - r_peca, px + r_peca, py + r_peca,
                              outline=suave, width=esp_peca + 2)
                c.create_oval(px - r_peca, py - r_peca, px + r_peca, py + r_peca,
                              outline=cor, width=esp_peca)

    def ao_mostrar(self):
        self._redesenhar(forcar=True)
