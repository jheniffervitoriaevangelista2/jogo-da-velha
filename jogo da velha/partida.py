# -*- coding: utf-8 -*-
# TELA 4: PARTIDA - barra superior, placar, status, tabuleiro limpo e botão Tentar de novo.

import tkinter as tk
from config import FONTE_MARCADOR, TAM
from widgets import calcular_escala, escalar_fonte, retangulo_arredondado, misturar
from estilo_visual import BotaoPilula, tema_cores
from simbolos import desenhar_simbolo_vetor
from tabuleiro import desenhar_tabuleiro


class TelaPartida(tk.Frame):
    def __init__(self, janela, app):
        super().__init__(janela, bg="#FFFFFF")
        self.app = app
        self.jogo = app.jogo
        self.aguardando_ia = False
        self.partida_id = 0   # muda a cada partida (evita a IA jogar na partida errada)
        self._escala = 1.0
        self._job_redim = None

        tema = tema_cores(self.jogo.tema_atual)
        self.configure(bg=tema["fundo"])

        # 1) Faixa superior roxa com seta para voltar
        self.faixa_topo = tk.Frame(self, bg=tema["primaria"], height=34)
        self.faixa_topo.pack(fill="x")
        self.faixa_topo.pack_propagate(False)
        self.seta_voltar = tk.Label(self.faixa_topo, text="‹  VOLTAR", font=(FONTE_MARCADOR, 11),
                                    bg=tema["primaria"], fg="#FFFFFF", cursor="hand2")
        self.seta_voltar.pack(side="left", padx=14)
        self.seta_voltar.bind("<Button-1>", lambda e: self.voltar())

        # 2) Placar superior: VOCÊ [símbolo]: 0  |  COMPUTADOR [símbolo]: 0
        self.placar_topo = tk.Frame(self, bg=tema["fundo"])
        self.placar_topo.pack(fill="x", pady=(8, 4))
        self.caixa_placar = tk.Frame(self.placar_topo, bg=tema["fundo"])
        self.caixa_placar.pack()

        self.lbl_jog0 = tk.Label(self.caixa_placar, font=(FONTE_MARCADOR, 12),
                                 bg=tema["fundo"], fg=tema["texto_escuro"])
        self.lbl_jog0.pack(side="left", padx=(8, 4))
        self.ico_jog0 = tk.Canvas(self.caixa_placar, width=22, height=22,
                                  bg=tema["fundo"], highlightthickness=0)
        self.ico_jog0.pack(side="left")
        self.lbl_pts0 = tk.Label(self.caixa_placar, font=(FONTE_MARCADOR, 12),
                                 bg=tema["fundo"], fg=tema["texto_escuro"])
        self.lbl_pts0.pack(side="left", padx=(2, 10))

        self.lbl_sep = tk.Label(self.caixa_placar, text="|", font=("Arial", 14),
                                bg=tema["fundo"], fg="#C4B5FD")
        self.lbl_sep.pack(side="left")

        self.lbl_jog1 = tk.Label(self.caixa_placar, font=(FONTE_MARCADOR, 12),
                                 bg=tema["fundo"], fg=tema["texto_escuro"])
        self.lbl_jog1.pack(side="left", padx=(10, 4))
        self.ico_jog1 = tk.Canvas(self.caixa_placar, width=22, height=22,
                                  bg=tema["fundo"], highlightthickness=0)
        self.ico_jog1.pack(side="left")
        self.lbl_pts1 = tk.Label(self.caixa_placar, font=(FONTE_MARCADOR, 12),
                                 bg=tema["fundo"], fg=tema["texto_escuro"])
        self.lbl_pts1.pack(side="left", padx=(2, 8))

        self.divisor = tk.Frame(self, bg="#EAE2F8", height=1)
        self.divisor.pack(fill="x", padx=20, pady=(2, 6))

        # 3) Título de status ("SUA VEZ!", "VITÓRIA!", etc.)
        self.lbl_status = tk.Label(self, text="SUA VEZ!", font=(FONTE_MARCADOR, 24),
                                   bg=tema["fundo"], fg=tema["primaria"])
        self.lbl_status.pack(pady=(6, 2))

        # 4) Rodapé (colocado com side="bottom" antes do canvas para nunca sumir)
        self.rodape = tk.Frame(self, bg=tema["fundo"])
        self.rodape.pack(side="bottom", fill="x", pady=(4, 16))

        self.lbl_empates = tk.Label(self.rodape, text="EMPATES: 0",
                                    font=(FONTE_MARCADOR, 13),
                                    bg=tema["fundo"], fg=tema["texto_escuro"])
        self.lbl_empates.pack(pady=(0, 10))

        self.wrap_btn = tk.Frame(self.rodape, bg=tema["fundo"])
        self.wrap_btn.pack()
        self.btn_reiniciar = BotaoPilula(
            self.wrap_btn, "TENTAR DE NOVO", self.novo_jogo,
            estilo="preenchido", altura=56, raio=26,
            fonte=(FONTE_MARCADOR, 15), fundo_pai=tema["fundo"]
        )
        self.btn_reiniciar.configure(width=300)
        self.btn_reiniciar.pack()

        self.badge_canvas = tk.Canvas(self.rodape, width=220, height=34,
                                      bg=tema["fundo"], highlightthickness=0)
        self.badge_canvas.pack(pady=(8, 0))
        self._texto_badge = ""

        # 5) Tabuleiro no espaço central
        self.canvas = tk.Canvas(self, width=TAM, height=TAM, bg=tema["fundo"],
                                highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=14, pady=4)
        self.canvas.bind("<Configure>", lambda evento: self.desenhar())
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
        s = calcular_escala(l, a, 500, 700, margem=28)
        if not forcar and abs(s - self._escala) < 0.015:
            return
        self._escala = s

        tema = tema_cores(self.jogo.tema_atual)
        self.configure(bg=tema["fundo"])
        self.faixa_topo.configure(bg=tema["primaria"], height=max(30, int(round(34 * s))))
        self.seta_voltar.configure(bg=tema["primaria"],
                                   fg=tema.get("texto_botao", "#FFFFFF"),
                                   font=escalar_fonte((FONTE_MARCADOR, 11), s))
        self.seta_voltar.pack_configure(padx=max(10, int(round(14 * s))))

        self.placar_topo.configure(bg=tema["fundo"])
        self.placar_topo.pack_configure(pady=(max(4, int(round(8 * s))), max(2, int(round(4 * s)))))
        self.caixa_placar.configure(bg=tema["fundo"])
        f_placar = escalar_fonte((FONTE_MARCADOR, 12), s)
        tam_ico = max(18, int(round(22 * s)))
        for lbl in (self.lbl_jog0, self.lbl_pts0, self.lbl_jog1, self.lbl_pts1):
            lbl.configure(bg=tema["fundo"], font=f_placar)
        for ico in (self.ico_jog0, self.ico_jog1):
            ico.configure(bg=tema["fundo"], width=tam_ico, height=tam_ico)
        self.lbl_sep.configure(bg=tema["fundo"], fg=tema["borda"],
                               font=escalar_fonte(("Arial", 14), s))
        self.divisor.configure(bg=tema["sombra"] or misturar(tema["borda"], tema["fundo"], 0.35))
        self.divisor.pack_configure(padx=max(14, int(round(20 * s))))

        self.lbl_status.configure(bg=tema["fundo"], fg=tema.get("titulo_cor", tema["primaria"]),
                                  font=escalar_fonte((FONTE_MARCADOR, 24), s))
        self.lbl_status.pack_configure(pady=(max(4, int(round(6 * s))), max(2, int(round(2 * s)))))

        self.rodape.configure(bg=tema["fundo"])
        self.rodape.pack_configure(pady=(max(2, int(round(4 * s))), max(10, int(round(16 * s)))))
        self.wrap_btn.configure(bg=tema["fundo"])
        self.lbl_empates.configure(bg=tema["fundo"], fg=tema["texto_escuro"],
                                   font=escalar_fonte((FONTE_MARCADOR, 13), s))
        self.lbl_empates.pack_configure(pady=(0, max(6, int(round(10 * s)))))

        self.btn_reiniciar.aplicar_tema(tema, fundo_pai=tema["fundo"])
        self.btn_reiniciar.configure(width=max(220, int(round(300 * s))))
        self.btn_reiniciar.atualizar_escala(s)

        self.badge_canvas.configure(bg=tema["fundo"],
                                    width=max(160, int(round(220 * s))),
                                    height=max(26, int(round(34 * s))))
        self.badge_canvas.pack_configure(pady=(max(4, int(round(8 * s))), 0))
        self._desenhar_badge()
        self.atualizar_cabecalho()

    def ao_mostrar(self):
        self._aplicar_escala(forcar=True)

    def voltar(self):
        self.partida_id += 1      # cancela qualquer jogada da IA que estava pendente
        self._texto_badge = ""
        self._desenhar_badge()
        self.app.mostrar("modo")

    def desenhar(self):
        desenhar_tabuleiro(self.canvas, self.jogo, self.clicar)

    # ---------- Fluxo da partida ----------
    def novo_jogo(self):
        self.partida_id += 1
        self.jogo.novo_jogo()
        self.aguardando_ia = False
        self._texto_badge = ""
        self._desenhar_badge()
        self.atualizar_cabecalho()
        self.atualizar_placar()
        self.desenhar()
        if self.jogo.vez_da_ia():   # se a IA tem a 1ª peça, ela começa
            self.agendar_ia()

    def clicar(self, casa):
        if not self.jogo.pode_jogar(casa) or self.aguardando_ia:
            return
        self.jogar(casa)

    def jogar(self, casa):
        resultado = self.jogo.jogar(casa)
        self.atualizar_cabecalho()
        self.atualizar_placar()
        self.desenhar()
        if self.jogo.fim:
            self.mostrar_banner(resultado)
        elif self.jogo.vez_da_ia():
            self.agendar_ia()

    def agendar_ia(self):
        self.aguardando_ia = True
        pid = self.partida_id
        self.after(500, lambda: self.jogada_ia(pid))

    def jogada_ia(self, pid):
        if pid != self.partida_id or self.jogo.fim:
            return
        self.aguardando_ia = False
        self.jogar(self.jogo.escolher_jogada_ia())

    # ---------- Atualizar a tela ----------
    def atualizar_cabecalho(self):
        jogo = self.jogo
        tema = tema_cores(jogo.tema_atual)
        cor_ativo = tema.get("destaque_turno", tema["primaria"])
        cor0 = cor_ativo if (not jogo.fim and jogo.vez == 0) else tema["texto_escuro"]
        cor1 = cor_ativo if (not jogo.fim and jogo.vez == 1) else tema["texto_escuro"]

        self.lbl_jog0.config(text=jogo.nome_jogador(0).upper(), fg=cor0)
        self.lbl_pts0.config(text=f": {jogo.vitorias[0]}", fg=cor0)
        self.lbl_jog1.config(text=jogo.nome_jogador(1).upper(), fg=cor1)
        self.lbl_pts1.config(text=f": {jogo.vitorias[1]}", fg=cor1)

        tam_ico = max(18, int(round(22 * self._escala)))
        for ico, idx in ((self.ico_jog0, 0), (self.ico_jog1, 1)):
            ico.delete("all")
            desenhar_simbolo_vetor(ico, jogo.simbolo(idx), tam_ico / 2, tam_ico / 2,
                                   tam_ico * 0.36, jogo.cores[idx],
                                   espessura=max(2, int(round(2.8 * self._escala))),
                                   cor_fundo=tema["fundo"])

        if not jogo.fim:
            if jogo.vs_ia:
                status = "SUA VEZ!" if jogo.vez == jogo.escolha else "VEZ DO COMPUTADOR..."
            else:
                status = f"VEZ DE {jogo.nome_jogador(jogo.vez).upper()}!"
            self.lbl_status.config(text=status, fg=tema.get("titulo_cor", tema["primaria"]))

    def atualizar_placar(self):
        self.lbl_empates.config(text=f"EMPATES: {self.jogo.empates}")

    def mostrar_banner(self, resultado):
        jogo = self.jogo
        tema = tema_cores(jogo.tema_atual)
        if resultado == "empate":
            titulo = "DEU VELHA!"
            badge = "DEU VELHA!"
        elif jogo.vs_ia and resultado == jogo.indice_ia:
            titulo = "COMPUTADOR VENCEU!"
            badge = "DERROTA!"
        else:
            titulo = "VITÓRIA!" if jogo.vs_ia else f"{jogo.nome_jogador(resultado).upper()} VENCEU!"
            badge = "VITÓRIA!"

        self.lbl_status.config(text=titulo, fg=tema.get("titulo_cor", tema["primaria"]))
        self._texto_badge = badge
        self._desenhar_badge()

    def _desenhar_badge(self):
        c = self.badge_canvas
        c.delete("all")
        if not self._texto_badge:
            return
        l = int(c["width"])
        a = int(c["height"])
        s = self._escala
        tema = tema_cores(self.jogo.tema_atual)
        pad_x = max(24, int(round(32 * s)))
        retangulo_arredondado(c, pad_x, 2, l - pad_x, a - 2, (a - 4) / 2,
                              fill=tema["vitoria_fundo"], outline=tema["borda"],
                              width=max(1, int(round(1.5 * s))))
        c.create_text(l / 2, a / 2, text=self._texto_badge,
                      font=escalar_fonte((FONTE_MARCADOR, 10), s),
                      fill=tema.get("titulo_cor", tema["primaria"]))