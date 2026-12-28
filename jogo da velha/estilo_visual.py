# -*- coding: utf-8 -*-
# ESTILO_VISUAL - botões em pílula, ícones vetoriais e desenho de símbolos no estilo claro/roxo.

import math
import tkinter as tk
from config import FONTE_MARCADOR, TEMAS_VISUAIS, TEMA_PADRAO
from widgets import retangulo_arredondado, escalar_fonte, misturar
from simbolos import desenhar_simbolo_vetor


def tema_cores(nome_tema):
    """Retorna o dicionário de cores do tema escolhido."""
    return TEMAS_VISUAIS.get(nome_tema, TEMAS_VISUAIS[TEMA_PADRAO])


def desenhar_fundo_suave(c, cor_fundo="#FFFFFF", cor_brilho="#EFE7FF"):
    """Desenha fundo claro com brilho suave lilás nos cantos (como na tela de entrada)."""
    c.delete("all")
    l, a = c.winfo_width(), c.winfo_height()
    if l < 20 or a < 20:
        return
    c.configure(bg=cor_fundo)
    r = max(l, a) * 0.42
    cor_leve = misturar(cor_brilho, cor_fundo, 0.55)
    # camada externa bem suave + camada interna lilás nos cantos
    c.create_oval(l - r * 0.95, -r * 0.55, l + r * 0.65, r * 1.05, fill=cor_leve, outline="")
    c.create_oval(l - r * 0.72, -r * 0.35, l + r * 0.48, r * 0.85, fill=cor_brilho, outline="")
    c.create_oval(-r * 0.65, a - r * 1.0, r * 0.90, a + r * 0.60, fill=cor_leve, outline="")
    c.create_oval(-r * 0.48, a - r * 0.80, r * 0.70, a + r * 0.45, fill=cor_brilho, outline="")


def desenhar_icone_vetor(c, tipo, cx, cy, tam, cor, cor_furo="#FFFFFF"):
    """Desenha ícones limpos e escaláveis no canvas ('usuario', 'computador', 'engrenagem')."""
    esp = max(1.6, tam * 0.10)
    if tipo == "usuario":
        # ícone clássico de perfil (cabeça redonda + ombros em contorno limpo, igual à imagem user)
        r_cab = tam * 0.21
        y_cab = cy - tam * 0.20
        c.create_oval(cx - r_cab, y_cab - r_cab, cx + r_cab, y_cab + r_cab,
                      fill="", outline=cor, width=esp)
        w_omb = tam * 0.40
        y_top = cy + tam * 0.07
        y_bot = cy + tam * 0.42
        c.create_arc(cx - w_omb, y_top, cx + w_omb, y_bot + tam * 0.24,
                     start=0, extent=180, style=tk.CHORD,
                     fill="", outline=cor, width=esp)
    elif tipo == "computador":
        w, h = tam * 0.44, tam * 0.30
        retangulo_arredondado(c, cx - w, cy - h - tam * 0.06,
                              cx + w, cy + h - tam * 0.06,
                              max(2, tam * 0.12), fill="", outline=cor, width=esp)
        c.create_line(cx, cy + h - tam * 0.06, cx, cy + h + tam * 0.13, fill=cor, width=esp)
        c.create_line(cx - tam * 0.24, cy + h + tam * 0.13,
                      cx + tam * 0.24, cy + h + tam * 0.13,
                      fill=cor, width=esp, capstyle=tk.ROUND)
    elif tipo == "engrenagem":
        r_ext = tam * 0.40
        r_int = tam * 0.28
        r_furo = tam * 0.14
        pts = []
        dentes = 8
        for i in range(dentes * 2):
            ang = math.pi * i / dentes
            r = r_ext if i % 2 == 0 else r_int
            pts.extend([cx + r * math.cos(ang), cy + r * math.sin(ang)])
        c.create_polygon(pts, fill=cor, outline="")
        c.create_oval(cx - r_furo, cy - r_furo, cx + r_furo, cy + r_furo,
                      fill=cor_furo, outline="")


class BotaoPilula(tk.Canvas):
    """Botão arredondado moderno com sombra suave, hover evidente e ícones opcionais."""

    def __init__(self, pai, texto, comando, estilo="contorno", altura=50, raio=22,
                 fonte=(FONTE_MARCADOR, 14), fundo_pai="#FFFFFF",
                 icone=None, icone_esq=None, icone_dir=None,
                 cor_primaria="#7C3AED", cor_hover="#5B21B6", cor_hover_contorno="#E5D9FC",
                 cor_borda="#8B5CF6", cor_sombra="#DDD6FE", cor_texto_escuro="#2E1065"):
        super().__init__(pai, width=1, height=altura, bg=fundo_pai,
                         highlightthickness=0, cursor="hand2")
        self.texto = texto
        self.comando = comando
        self.estilo = estilo
        self.altura = altura
        self.raio = raio
        self.fonte = fonte
        self.icone_esq = icone_esq or icone
        self.icone_dir = icone_dir
        self.base_altura = altura
        self.base_raio = raio
        self.base_fonte = fonte
        self.escala = 1.0
        self.hover = False
        self.apagado = False

        self.cor_primaria = cor_primaria
        self.cor_hover = cor_hover
        self.cor_hover_contorno = cor_hover_contorno
        self.cor_borda = cor_borda
        self.cor_sombra = cor_sombra
        self.cor_texto_escuro = cor_texto_escuro
        self.cor_texto_botao = "#FFFFFF"
        self.cor_cartao = "#FFFFFF"

        self.bind("<Configure>", lambda e: self.desenhar())
        self.bind("<Button-1>", lambda e: self.comando())
        self.bind("<Enter>", lambda e: self._mudar_hover(True))
        self.bind("<Leave>", lambda e: self._mudar_hover(False))

    def _mudar_hover(self, valor):
        self.hover = valor
        self.desenhar()

    def aplicar_tema(self, tema, fundo_pai=None):
        self.cor_primaria = tema["primaria"]
        self.cor_hover = tema["hover"]
        self.cor_hover_contorno = tema.get("hover_contorno", "#E5D9FC")
        self.cor_borda = tema["borda"]
        self.cor_sombra = tema["sombra"]
        self.cor_texto_escuro = tema["texto_escuro"]
        self.cor_texto_botao = tema.get("texto_botao", "#FFFFFF")
        self.cor_cartao = tema.get("cartao_fundo", "#FFFFFF")
        if fundo_pai is not None:
            self.configure(bg=fundo_pai)
        self.desenhar()

    def atualizar_escala(self, s):
        self.escala = s
        self.altura = max(32, int(round(self.base_altura * s)))
        self.raio = max(14, int(round(self.base_raio * s)))
        self.fonte = escalar_fonte(self.base_fonte, s)
        self.configure(height=self.altura)
        self.desenhar()

    def ajustar(self, texto=None, estilo=None, apagado=None):
        if texto is not None:
            self.texto = texto
        if estilo is not None:
            self.estilo = estilo
        if apagado is not None:
            self.apagado = apagado
        self.desenhar()

    def desenhar(self):
        self.delete("all")
        l = self.winfo_width()
        if l < 24:
            return
        a = self.altura
        s = self.escala
        m = max(3, int(round(4 * s)))
        tem_sombra = bool(self.cor_sombra)
        dy = max(2, int(round(3 * s))) if tem_sombra else 0
        r = min(self.raio, (a - 2 * m - dy) / 2)

        preenchido = self.estilo == "preenchido"
        if preenchido:
            fundo = self.cor_hover if self.hover else self.cor_primaria
            borda = "" if not tem_sombra else fundo
            cor_txt = self.cor_texto_botao
            cor_ico = self.cor_texto_botao
        else:
            fundo = self.cor_hover_contorno if (self.hover and not self.apagado) else self.cor_cartao
            borda = (self.cor_hover if self.hover else self.cor_borda) if not self.apagado else misturar(self.cor_borda, self.cor_cartao, 0.35)
            cor_txt = misturar(self.cor_texto_escuro, self.cor_cartao, 0.40) if self.apagado else self.cor_texto_escuro
            cor_ico = misturar(self.cor_primaria, self.cor_cartao, 0.40) if self.apagado else (self.cor_hover if self.hover else self.cor_primaria)

        # sombra suave embaixo (apenas nos temas claros; no escuro evita borda vazada)
        if tem_sombra:
            retangulo_arredondado(self, m, m + dy, l - m, a - m, r,
                                  fill=self.cor_sombra if not self.apagado else misturar(self.cor_sombra, self.cor_cartao, 0.35),
                                  outline="")
        # corpo do botão
        retangulo_arredondado(self, m, m, l - m, a - m - dy, r,
                              fill=fundo, outline=borda,
                              width=0 if not borda else max(1, int(round(2 * s))))

        cy = (m + (a - m - dy)) / 2
        tam_ico = max(14, int(round(min(22 * s, a * 0.42))))
        folga = max(6, int(round(10 * s)))
        desloc_x = 0
        if self.icone_esq and not self.icone_dir:
            desloc_x = tam_ico * 0.42
        elif self.icone_dir and not self.icone_esq:
            desloc_x = -tam_ico * 0.42

        txt_id = self.create_text(l / 2 + desloc_x, cy, text=self.texto,
                                  font=self.fonte, fill=cor_txt)
        if self.icone_esq or self.icone_dir:
            x1, _, x2, _ = self.bbox(txt_id)
            if self.icone_esq:
                cx_esq = max(m + 10 + tam_ico * 0.5, x1 - folga - tam_ico * 0.5)
                desenhar_icone_vetor(self, self.icone_esq, cx_esq, cy, tam_ico, cor_ico, cor_furo=fundo)
            if self.icone_dir:
                cx_dir = min(l - m - 10 - tam_ico * 0.5, x2 + folga + tam_ico * 0.5)
                desenhar_icone_vetor(self, self.icone_dir, cx_dir, cy, tam_ico, cor_ico, cor_furo=fundo)
