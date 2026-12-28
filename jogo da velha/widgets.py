# -*- coding: utf-8 -*-
# WIDGETS - peças de interface que várias telas usam (botão, seta de voltar...)

import tkinter as tk
from imagens import carregar_imagem
from config import (FUNDO, FUNDO_CARTAO, NEON, NEON_BRILHO, BORDA_APAGADA, TEXTO_APAGADO,
                    AZUL, AZUL_HOVER, BOTAO, BOTAO_HOVER, BOTAO_ATIVO, BOTAO_NEON,
                    BOTAO_NEON_HOVER, BOTAO_NEON_BORDA, BOTAO_NEON_BRILHO,
                    LARGURA_BASE, ALTURA_BASE)


def calcular_escala(largura, altura, larg_conteudo, alt_conteudo, margem=64, min_escala=0.75):
    """Retorna 1.0 na janela inicial (560x740) e cresce suavemente quando a janela aumenta."""
    if largura <= 10 or altura <= 10:
        return 1.0
    s_base = min(largura / LARGURA_BASE, altura / ALTURA_BASE)
    s_caber = min((largura - margem) / larg_conteudo, (altura - margem) / alt_conteudo)
    excesso = max(largura / LARGURA_BASE, altura / ALTURA_BASE) - 1.0
    if excesso <= 0:
        return max(min_escala, s_base)
    bonus = min(1.0, excesso / 0.45)
    escala = s_base + bonus * max(0.0, s_caber - s_base)
    return max(min_escala, min(escala, s_caber))


def misturar(cor1, cor2, t):
    """Mistura duas cores (usado para fazer o brilho das letras)."""
    a = [int(cor1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(cor2[i:i + 2], 16) for i in (1, 3, 5)]
    m = [int(a[i] * t + b[i] * (1 - t)) for i in range(3)]
    return "#%02x%02x%02x" % tuple(m)


def criar_botao(pai, texto, comando, largura=22, cor=BOTAO, hover=BOTAO_HOVER, fonte=14):
    """Botão feito com Label (a Label aceita cor de fundo em qualquer computador)."""
    b = tk.Label(pai, text=texto, font=("Arial", fonte, "bold"), bg=cor, fg="white",
                 width=largura, padx=8, pady=10, cursor="hand2")
    b.cor_normal = cor
    b.bind("<Button-1>", lambda evento: comando())
    b.bind("<Enter>", lambda evento: b.config(bg=hover))
    b.bind("<Leave>", lambda evento: b.config(bg=b.cor_normal))
    return b


def marcar_botao(b, ativo):
    """Deixa o botão mais claro quando ele é a opção escolhida."""
    b.cor_normal = BOTAO_ATIVO if ativo else BOTAO
    b.config(bg=b.cor_normal)


def ligar_clique(widget, funcao):
    """Faz o widget e tudo que está dentro dele responderem ao clique."""
    widget.bind("<Button-1>", lambda evento: funcao())
    for filho in widget.winfo_children():
        ligar_clique(filho, funcao)


def escalar_fonte(fonte_base, escala):
    """Escala o tamanho de uma tupla de fonte mantendo família e estilo."""
    familia, tam = fonte_base[0], fonte_base[1]
    sinal = -1 if tam < 0 else 1
    novo_tam = max(8, int(round(abs(tam) * escala))) * sinal
    return (familia, novo_tam, *fonte_base[2:])


def criar_seta_voltar(pai, funcao, y=8):
    """A setinha ‹ no canto de cima."""
    seta = tk.Label(pai, text="‹", font=("Arial", 30), bg=FUNDO, fg="white", cursor="hand2")
    seta.place(x=14, y=y, anchor="nw")
    seta.bind("<Button-1>", lambda evento: funcao())
    return seta


def rotulo_secao(pai, texto):
    """Título de uma seção (ex: 'Dificuldade')."""
    lbl = tk.Label(pai, text=texto, font=("Arial", 15, "bold"), bg=FUNDO, fg="white",
                   anchor="w")
    lbl.pack(fill="x", padx=30, pady=(14, 6))
    return lbl


def retangulo_arredondado(c, x1, y1, x2, y2, r, **opcoes):
    """Desenha um retângulo com os cantos arredondados no canvas."""
    pontos = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
              x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
              x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(pontos, smooth=True, **opcoes)


def criar_botao_neon(pai, texto, comando, largura=360, altura=64, fonte=("Arial", 18, "bold")):
    """Botão azul com borda neon brilhante (o 'Começar jogo' da entrada)."""
    c = tk.Canvas(pai, width=largura, height=altura, bg=FUNDO, highlightthickness=0,
                  cursor="hand2")
    estado = {"largura": largura, "altura": altura, "fonte": fonte, "escala": 1.0, "hover": False}

    def desenhar(hover=None):
        if hover is not None:
            estado["hover"] = hover
        c.delete("all")
        l, a, s = estado["largura"], estado["altura"], estado["escala"]
        m = max(4, int(6 * s))
        r = max(10, int(20 * s))
        retangulo_arredondado(c, m, m, l - m, a - m, r,
                              fill=BOTAO_NEON, outline=BOTAO_NEON_BRILHO, width=max(3, int(6 * s)))
        retangulo_arredondado(c, m, m, l - m, a - m, r,
                              fill=BOTAO_NEON_HOVER if estado["hover"] else BOTAO_NEON,
                              outline=BOTAO_NEON_BORDA, width=max(1, int(2 * s)))
        c.create_text(l / 2, a / 2, text=texto, fill="white", font=estado["fonte"])

    def atualizar_escala(escala):
        estado["escala"] = escala
        estado["largura"] = int(round(largura * escala))
        estado["altura"] = int(round(altura * escala))
        estado["fonte"] = escalar_fonte(fonte, escala)
        c.config(width=estado["largura"], height=estado["altura"])
        desenhar()

    c.atualizar_escala = atualizar_escala
    desenhar()
    c.bind("<Button-1>", lambda evento: comando())
    c.bind("<Enter>", lambda evento: desenhar(True))
    c.bind("<Leave>", lambda evento: desenhar(False))
    return c


def desenhar_moldura(c):
    """Moldura neon em volta da tela (só as duas listras: roxa por fora e azul por dentro)."""
    c.delete("all")
    l, a = c.winfo_width(), c.winfo_height()
    if l < 100 or a < 100:
        return
    m = 14                      # distância da borda da janela
    d = m + 10                  # linha de dentro
    # linha de fora (roxo/rosa) e linha de dentro (azul), cada uma com seu brilho
    retangulo_arredondado(c, m, m, l - m, a - m, 28, fill="", outline="#3b1670", width=8)
    retangulo_arredondado(c, m, m, l - m, a - m, 28, fill="", outline="#c24bff", width=2)
    retangulo_arredondado(c, d, d, l - d, a - d, 20, fill="", outline="#1c2a99", width=6)
    retangulo_arredondado(c, d, d, l - d, a - d, 20, fill="", outline="#4d6bff", width=2)


def criar_moldura(pai):
    """Cria a moldura neon (as listras) atrás de todo o conteúdo da tela."""
    c = tk.Canvas(pai, bg=FUNDO, highlightthickness=0)
    c.place(x=0, y=0, relwidth=1, relheight=1)
    c.bind("<Configure>", lambda evento: desenhar_moldura(c))
    return c


def criar_cartao(pai, raio=28, folga=20):
    """Cartão com cantos arredondados. Devolve (cartao, caixa): coloque o conteúdo na 'caixa'
    e posicione o 'cartao' na tela."""
    cartao = tk.Frame(pai, bg=FUNDO)
    cartao.grid_columnconfigure(0, weight=1)
    fundo = tk.Canvas(cartao, width=1, height=1, bg=FUNDO, highlightthickness=0)
    fundo.grid(row=0, column=0, sticky="nsew")
    caixa = tk.Frame(cartao, bg=FUNDO_CARTAO)
    caixa.grid(row=0, column=0, sticky="ew", padx=folga, pady=folga)   # fica por cima do fundo

    def desenhar(evento=None):
        fundo.delete("all")
        l, a = fundo.winfo_width(), fundo.winfo_height()
        if l < 40 or a < 40:
            return
        retangulo_arredondado(fundo, 4, 4, l - 4, a - 4, raio, fill=FUNDO_CARTAO,
                              outline=NEON_BRILHO, width=6)   # brilho
        retangulo_arredondado(fundo, 4, 4, l - 4, a - 4, raio, fill=FUNDO_CARTAO,
                              outline=NEON, width=2)          # borda

    fundo.bind("<Configure>", desenhar)
    return cartao, caixa


# Aparência de cada tipo de botão redondo
ESTILOS_BOTAO = {
    "normal": {"fundo": "#1d1238", "borda": BORDA_APAGADA, "hover": "#6a4fd6",
               "texto": "#d9ccff", "brilho": None},
    "selecionado": {"fundo": "#2e1b6b", "borda": NEON, "hover": "#c084fc",
                    "texto": "white", "brilho": NEON_BRILHO},
    "principal": {"fundo": AZUL, "borda": BOTAO_NEON_BORDA, "hover": "#7ec4ff",
                  "texto": "white", "brilho": BOTAO_NEON_BRILHO},
}


class BotaoRedondo(tk.Canvas):
    """Botão de cantos redondos que estica até a largura disponível."""

    def __init__(self, pai, texto, comando, estilo="normal", altura=48, raio=18,
                 fonte=("Arial", 13, "bold"), fundo=FUNDO_CARTAO, icone_esq=None, icone_dir=None):
        super().__init__(pai, width=1, height=altura, bg=fundo, highlightthickness=0,
                         cursor="hand2")
        self.texto, self.estilo, self.altura = texto, estilo, altura
        self.raio, self.fonte = raio, fonte
        self.icone_esq, self.icone_dir = icone_esq, icone_dir   # nomes das imagens (ex: 'usuario')
        self.hover = False
        self.apagado = False
        self.bind("<Configure>", lambda evento: self.desenhar())
        self.bind("<Button-1>", lambda evento: comando())
        self.bind("<Enter>", lambda evento: self.mudar_hover(True))
        self.bind("<Leave>", lambda evento: self.mudar_hover(False))

    def mudar_hover(self, valor):
        self.hover = valor
        self.desenhar()

    def ajustar(self, texto=None, estilo=None, apagado=None):
        """Muda o texto, o estilo ou deixa o texto apagado (sem apagar o botão)."""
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
        if l < 20:
            return
        a = self.altura
        est = ESTILOS_BOTAO[self.estilo]
        fundo = AZUL_HOVER if (self.estilo == "principal" and self.hover) else est["fundo"]
        if est["brilho"]:
            retangulo_arredondado(self, 4, 4, l - 4, a - 4, self.raio, fill=fundo,
                                  outline=est["brilho"], width=5)
        retangulo_arredondado(self, 4, 4, l - 4, a - 4, self.raio, fill=fundo,
                              outline=est["hover"] if self.hover else est["borda"], width=2)
        texto = self.create_text(l / 2, a / 2, text=self.texto, font=self.fonte,
                                 fill=TEXTO_APAGADO if self.apagado else est["texto"])
        if self.icone_esq or self.icone_dir:
            x1, _, x2, _ = self.bbox(texto)          # onde o texto começa e termina
            folga, margem = 6, 8
            # a imagem encolhe se o botão estiver estreito demais
            tam = min(28, int((l - (x2 - x1) - 2 * folga - 2 * margem) / 2))
            if tam >= 14:
                esq = carregar_imagem(self.icone_esq, tam) if self.icone_esq else None
                dir_ = carregar_imagem(self.icone_dir, tam) if self.icone_dir else None
                if esq:
                    self.create_image(x1 - folga - esq.width() / 2, a / 2, image=esq)
                if dir_:
                    self.create_image(x2 + folga + dir_.width() / 2, a / 2, image=dir_)