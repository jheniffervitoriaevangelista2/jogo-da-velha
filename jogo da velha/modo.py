# -*- coding: utf-8 -*-
# TELA 2: CONFIGURAR - escolha do modo, dificuldade e acesso a mais configurações.

import tkinter as tk
from config import DIFICULDADES, FONTE_MARCADOR
from widgets import calcular_escala, escalar_fonte
from estilo_visual import BotaoPilula, tema_cores


class TelaModo(tk.Frame):
    def __init__(self, janela, app):
        super().__init__(janela, bg="#FFFFFF")
        self.app = app
        self.jogo = app.jogo
        self._escala = 1.0
        self._job_redim = None

        tema = tema_cores(self.jogo.tema_atual)
        self.configure(bg=tema["fundo"])

        # seta sutil no canto superior esquerdo para voltar à entrada
        self.voltar = tk.Label(self, text="‹", font=("Arial", 30, "bold"),
                               bg=tema["fundo"], fg=tema["primaria"], cursor="hand2")
        self.voltar.place(x=16, y=10, anchor="nw")
        self.voltar.bind("<Button-1>", lambda e: app.mostrar("entrada"))
        self.voltar.bind("<Enter>", lambda e: self.voltar.config(fg=tema_cores(self.jogo.tema_atual)["hover"]))
        self.voltar.bind("<Leave>", lambda e: self.voltar.config(fg=tema_cores(self.jogo.tema_atual)["primaria"]))

        self.conteudo = tk.Frame(self, bg=tema["fundo"])
        self.conteudo.place(relx=0.5, rely=0.5, anchor="center", width=430)

        # --- ESCOLHA O MODO ---
        self.lbl_modo = tk.Label(self.conteudo, text="ESCOLHA O MODO:",
                                 font=(FONTE_MARCADOR, 14), bg=tema["fundo"],
                                 fg=tema["texto_escuro"], anchor="w")
        self.lbl_modo.pack(fill="x", pady=(0, 10))

        self.botoes_oponente = {}
        opcoes = (
            ("JOGADOR VS JOGADOR", False, "usuario", "usuario"),
            ("JOGADOR VS COMPUTADOR", True, "usuario", "computador"),
        )
        for texto, ia, icone_esq, icone_dir in opcoes:
            b = BotaoPilula(self.conteudo, texto, lambda v=ia: self.escolher_oponente(v),
                            estilo="contorno", altura=56, raio=20,
                            fonte=(FONTE_MARCADOR, 13), fundo_pai=tema["fundo"],
                            icone_esq=icone_esq, icone_dir=icone_dir)
            b.pack(fill="x", pady=(0, 12))
            self.botoes_oponente[ia] = b

        # --- DIFICULDADE ---
        self.lbl_dif = tk.Label(self.conteudo, text="DIFICULDADE:",
                                font=(FONTE_MARCADOR, 14), bg=tema["fundo"],
                                fg=tema["texto_escuro"], anchor="w")
        self.lbl_dif.pack(fill="x", pady=(20, 10))

        self.linha_dif = tk.Frame(self.conteudo, bg=tema["fundo"])
        self.linha_dif.pack(fill="x")
        self.botoes_dif = {}
        for idx, nome in enumerate(DIFICULDADES):
            b = BotaoPilula(self.linha_dif, nome.upper(),
                            lambda n=nome: self.escolher_dificuldade(n),
                            estilo="contorno", altura=46, raio=22,
                            fonte=(FONTE_MARCADOR, 12), fundo_pai=tema["fundo"])
            pad = (0, 6) if idx == 0 else ((6, 0) if idx == 2 else (3, 3))
            b.pack(side="left", expand=True, fill="x", padx=pad)
            self.botoes_dif[nome] = b

        # --- MAIS CONFIGURAÇÕES ---
        self.btn_config = BotaoPilula(self.conteudo, "MAIS CONFIGURAÇÕES",
                                      lambda: app.mostrar("config"),
                                      estilo="contorno", altura=52, raio=24,
                                      fonte=(FONTE_MARCADOR, 13), fundo_pai=tema["fundo"],
                                      icone="engrenagem")
        self.btn_config.pack(fill="x", pady=(18, 0))

        # --- COMEÇAR PARTIDA ---
        self.btn_iniciar = BotaoPilula(self.conteudo, "COMEÇAR PARTIDA",
                                       app.iniciar_partida,
                                       estilo="preenchido", altura=60, raio=28,
                                       fonte=(FONTE_MARCADOR, 16), fundo_pai=tema["fundo"])
        self.btn_iniciar.pack(fill="x", pady=(32, 0))

        self.bind("<Configure>", self._ao_redimensionar)

    def _ao_redimensionar(self, evento):
        if evento.widget is not self:
            return
        if self._job_redim is not None:
            self.after_cancel(self._job_redim)
        self._job_redim = self.after(15, self._aplicar_escala)

    def _aplicar_escala(self, forcar=False):
        self._job_redim = None
        l, a = self.winfo_width(), self.winfo_height()
        if l < 100 or a < 100:
            return
        s = calcular_escala(l, a, 430, 560, margem=48)
        larg = min(int(round(l * 0.88)), int(round(430 * s)))
        self.conteudo.place_configure(width=larg)
        if not forcar and abs(s - self._escala) < 0.015:
            return
        self._escala = s

        tema = tema_cores(self.jogo.tema_atual)
        self.configure(bg=tema["fundo"])
        self.conteudo.configure(bg=tema["fundo"])
        self.linha_dif.configure(bg=tema["fundo"])

        self.voltar.configure(bg=tema["fundo"], fg=tema["primaria"],
                              font=escalar_fonte(("Arial", 30, "bold"), s))
        self.voltar.place_configure(x=max(10, int(round(16 * s))), y=max(6, int(round(10 * s))))

        self.lbl_modo.configure(bg=tema["fundo"], fg=tema["texto_escuro"],
                                font=escalar_fonte((FONTE_MARCADOR, 14), s))
        self.lbl_modo.pack_configure(pady=(0, max(6, int(round(10 * s)))))

        for b in self.botoes_oponente.values():
            b.pack_configure(pady=(0, max(6, int(round(12 * s)))))
            b.aplicar_tema(tema, fundo_pai=tema["fundo"])
            b.atualizar_escala(s)

        self.lbl_dif.configure(bg=tema["fundo"], fg=tema["texto_escuro"],
                               font=escalar_fonte((FONTE_MARCADOR, 14), s))
        self.lbl_dif.pack_configure(pady=(max(10, int(round(20 * s))), max(6, int(round(10 * s)))))

        for idx, nome in enumerate(DIFICULDADES):
            b = self.botoes_dif[nome]
            p = max(3, int(round(6 * s)))
            pad = (0, p) if idx == 0 else ((p, 0) if idx == 2 else (p // 2, p // 2))
            b.pack_configure(padx=pad)
            b.aplicar_tema(tema, fundo_pai=tema["fundo"])
            b.atualizar_escala(s)

        self.btn_config.pack_configure(pady=(max(10, int(round(18 * s))), 0))
        self.btn_config.aplicar_tema(tema, fundo_pai=tema["fundo"])
        self.btn_config.atualizar_escala(s)

        self.btn_iniciar.pack_configure(pady=(max(16, int(round(32 * s))), 0))
        self.btn_iniciar.aplicar_tema(tema, fundo_pai=tema["fundo"])
        self.btn_iniciar.atualizar_escala(s)

    def escolher_oponente(self, vs_ia):
        self.jogo.vs_ia = vs_ia
        self.ao_mostrar()

    def escolher_dificuldade(self, nome):
        self.jogo.dificuldade = nome
        self.ao_mostrar()

    def ao_mostrar(self):
        """Atualiza cores e seleções sempre que a tela aparece."""
        self._aplicar_escala(forcar=True)
        jogo = self.jogo
        for ia, b in self.botoes_oponente.items():
            b.ajustar(estilo="preenchido" if ia == jogo.vs_ia else "contorno")
        for nome, b in self.botoes_dif.items():
            ativo = (nome == jogo.dificuldade)
            b.ajustar(estilo="preenchido" if ativo else "contorno", apagado=False)