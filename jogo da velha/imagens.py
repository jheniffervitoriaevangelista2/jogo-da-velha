# -*- coding: utf-8 -*-
# IMAGENS - carrega as SUAS imagens da pasta "imagens" (usuario.png e computador.png).
# Se uma imagem não existir, simplesmente não aparece nada no lugar (o jogo não quebra).

import os
import tkinter as tk

PASTA_IMAGENS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagens")
_guardadas = {}   # o tkinter "esquece" imagens que não ficam guardadas, por isso este dicionário
ALIASES_IMAGENS = {
    "usuario": ("usuario.png", "user.png", "usuario.jpg", "user.jpg"),
    "computador": ("computador.png", "teladecomputador.png", "computador.jpg", "teladecomputador.jpg"),
}


def _achar_caminho_imagem(nome):
    candidatos = ALIASES_IMAGENS.get(nome, (nome + ".png", nome + ".jpg"))
    for arquivo in candidatos:
        caminho = os.path.join(PASTA_IMAGENS, arquivo)
        if os.path.isfile(caminho):
            return caminho
    return None


def carregar_imagem(nome, tam):
    """Procura a imagem na pasta imagens/ e devolve com no máximo 'tam' pixels (ou None)."""
    chave = (nome, tam)
    if chave in _guardadas:
        return _guardadas[chave]
    caminho = _achar_caminho_imagem(nome)
    imagem = None
    if caminho:
        try:
            try:
                # COM a Pillow: a imagem é reduzida com qualidade, qualquer que seja o tamanho dela
                from PIL import Image, ImageTk
                pil = Image.open(caminho).convert("RGBA")
                pil.thumbnail((tam, tam), Image.LANCZOS)
                imagem = ImageTk.PhotoImage(pil)
            except ImportError:
                # SEM a Pillow: o tkinter abre o PNG normalmente. Só não consegue reduzir
                # com qualidade (só divide por números inteiros: 2, 3, 4...)
                imagem = tk.PhotoImage(file=caminho)
                maior = max(imagem.width(), imagem.height())
                if maior > tam:
                    imagem = imagem.subsample(max(1, round(maior / tam)))
        except Exception:
            imagem = None   # arquivo com problema: não mostra nada
    _guardadas[chave] = imagem
    return imagem