import os
import sys
import ctypes

PASTA_FONTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes")


def carregar_fontes():
    """Deixa as fontes da pasta 'fontes' disponíveis só para este programa."""
    if sys.platform != "win32" or not os.path.isdir(PASTA_FONTES):
        return
    FR_PRIVATE = 0x10  
    for nome in os.listdir(PASTA_FONTES):
        if nome.lower().endswith((".ttf", ".otf")):
            caminho = os.path.join(PASTA_FONTES, nome)
            ctypes.windll.gdi32.AddFontResourceExW(caminho, FR_PRIVATE, 0)