# -*- coding: utf-8 -*-
# JOGO DA VELHA - arquivo principal. É ESTE que você executa!
# Ele cria a janela, junta as 4 telas e controla qual aparece.

import tkinter as tk
from config import FUNDO
from fontes import carregar_fontes
from jogo import Jogo
from entrada import TelaEntrada
from modo import TelaModo
from telaconfig import TelaConfig
from partida import TelaPartida


class App:
    def __init__(self, janela):
        self.janela = janela
        janela.title("Jogo da Velha")
        janela.configure(bg=FUNDO)
        janela.geometry("560x740")
        janela.minsize(480, 660)

        # O "cérebro" do jogo: as telas todas usam este mesmo objeto
        self.jogo = Jogo()

        self.telas = {
            "entrada": TelaEntrada(janela, self),
            "modo": TelaModo(janela, self),
            "config": TelaConfig(janela, self),
            "partida": TelaPartida(janela, self),
        }
        self.mostrar("entrada")

    def mostrar(self, nome):
        """Esconde todas as telas e mostra só a que foi pedida."""
        for tela in self.telas.values():
            tela.pack_forget()
        tela = self.telas[nome]
        tela.pack(fill="both", expand=True)
        tela.ao_mostrar()

    def iniciar_partida(self):
        """Começar pelo menu zera o placar e abre a partida."""
        self.jogo.zerar_placar()
        self.mostrar("partida")
        self.janela.update_idletasks()   # a tela calcula o tamanho antes de desenhar
        self.telas["partida"].novo_jogo()


# ---------- Começa o programa ----------
if __name__ == "__main__":
    carregar_fontes()   # tem que ser ANTES de criar a janela
    janela = tk.Tk()
    App(janela)
    janela.mainloop()