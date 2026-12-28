# -*- coding: utf-8 -*-
# FONTES - carrega as fontes que ficam na pasta "fontes" (ex: Permanent Marker).
# No Windows isso é automático. Em Mac/Linux, instale a fonte (clique 2x no .ttf).

import os
import sys
import ctypes

PASTA_FONTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes")


def carregar_fontes():
    """Deixa as fontes da pasta 'fontes' disponíveis só para este programa."""
    if sys.platform != "win32" or not os.path.isdir(PASTA_FONTES):
        return
    FR_PRIVATE = 0x10   # a fonte vale só enquanto o jogo estiver aberto
    for nome in os.listdir(PASTA_FONTES):
        if nome.lower().endswith((".ttf", ".otf")):
            caminho = os.path.join(PASTA_FONTES, nome)
            ctypes.windll.gdi32.AddFontResourceExW(caminho, FR_PRIVATE, 0)