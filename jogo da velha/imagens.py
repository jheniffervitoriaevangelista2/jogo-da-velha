import os
import tkinter as tk

PASTA_IMAGENS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagens")
_guardadas = {} 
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
                from PIL import Image, ImageTk
                pil = Image.open(caminho).convert("RGBA")
                pil.thumbnail((tam, tam), Image.LANCZOS)
                imagem = ImageTk.PhotoImage(pil)
            except ImportError:
                imagem = tk.PhotoImage(file=caminho)
                maior = max(imagem.width(), imagem.height())
                if maior > tam:
                    imagem = imagem.subsample(max(1, round(maior / tam)))
        except Exception:
            imagem = None   
    _guardadas[chave] = imagem
    return imagem