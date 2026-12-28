# -*- coding: utf-8 -*-
# TELA 3: MAIS CONFIGURAÇÕES - carrossel de 10 símbolos (J 1 / J 2 / IA), 6 temas e tamanho.

import tkinter as tk
from config import FONTE_MARCADOR, SIMBOLOS_OPCOES, TEMAS_VISUAIS
from widgets import calcular_escala, escalar_fonte, retangulo_arredondado, misturar
from estilo_visual import BotaoPilula, tema_cores
from simbolos import desenhar_simbolo_vetor

TAMANHOS_UI = ("3x3", "4x4", "5x5")
NOMES_TEMAS_UI = (
    "Clássico",
    "Branco e Roxo",
    "Branco e Verde",
)


class TelaConfig(tk.Frame):
    def __init__(self, janela, app):
        super().__init__(janela, bg="#FFFFFF")
        self.app = app
        self.jogo = app.jogo
        self._escala = 1.0
        self._job_redim = None

        # Controle da escolha em 2 passos (tanto J1/J2 quanto Você/IA)
        self._etapa = 0          # 0 = jogador 1 / você escolhendo, 1 = J2 ou IA, 2 = pronto
        self._ia_job_id = 0      # evita callback antigo da IA após trocar de tela
        self._pagina_simb = 0    # 0 = 5 primeiros símbolos, 1 = 5 novos símbolos

        tema = tema_cores(self.jogo.tema_atual)
        self.configure(bg=tema["fundo"])

        self._hover_simb = None
        self._hover_tema = None

        self.voltar = tk.Label(self, text="‹", font=("Arial", 30, "bold"),
                               bg=tema["fundo"], fg=tema["primaria"], cursor="hand2")
        self.voltar.place(x=16, y=10, anchor="nw")
        self.voltar.bind("<Button-1>", lambda e: self._voltar_tela())
        self.voltar.bind("<Enter>", lambda e: self.voltar.config(fg=tema_cores(self.jogo.tema_atual)["hover"]))
        self.voltar.bind("<Leave>", lambda e: self.voltar.config(fg=tema_cores(self.jogo.tema_atual)["primaria"]))

        self.conteudo = tk.Frame(self, bg=tema["fundo"])
        self.conteudo.place(relx=0.5, rely=0.5, anchor="center", width=460)

        self.titulo = tk.Label(self.conteudo, text="MAIS\nCONFIGURAÇÕES",
                               font=(FONTE_MARCADOR, 22), bg=tema["fundo"],
                               fg=tema["primaria"], justify="center")
        self.titulo.pack(pady=(0, 12))

        # --- ESCOLHA O SÍMBOLO (carrossel com 5 visíveis + setas ‹ ›) ---
        self.cab_simb = tk.Frame(self.conteudo, bg=tema["fundo"])
        self.cab_simb.pack(fill="x", pady=(0, 6))
        self.lbl_simb = tk.Label(self.cab_simb, text="ESCOLHA O SÍMBOLO:",
                                 font=(FONTE_MARCADOR, 13), bg=tema["fundo"],
                                 fg=tema["texto_escuro"], anchor="w")
        self.lbl_simb.pack(side="left", fill="x", expand=True)

        self.btn_trocar_j1 = tk.Label(self.cab_simb, text="‹ TROCAR J 1",
                                      font=("Arial", 10, "bold"), bg=tema["fundo"],
                                      fg=tema["primaria"], cursor="hand2")
        self.btn_trocar_j1.bind("<Button-1>", lambda e: self._voltar_para_etapa_0())
        self.btn_trocar_j1.bind("<Enter>", lambda e: self.btn_trocar_j1.config(fg=tema_cores(self.jogo.tema_atual)["hover"]))
        self.btn_trocar_j1.bind("<Leave>", lambda e: self.btn_trocar_j1.config(fg=tema_cores(self.jogo.tema_atual)["primaria"]))

        self.linha_simb = tk.Frame(self.conteudo, bg=tema["fundo"])
        self.linha_simb.pack(fill="x")

        self.seta_simb_esq = self._criar_seta_carrossel(self.linha_simb, "‹", lambda: self._mover_simbolos(-1))
        self.seta_simb_esq.pack(side="left", padx=(0, 2))

        self.slots_simbolo = []
        for idx in range(5):
            c = tk.Canvas(self.linha_simb, width=68, height=84, bg=tema["fundo"],
                          highlightthickness=0, cursor="hand2")
            c.pack(side="left", expand=True, fill="x", padx=3)
            c.bind("<Configure>", lambda e, k=idx: self._desenhar_cartao_simbolo(k))
            c.bind("<Button-1>", lambda e, k=idx: self.escolher_simbolo(k))
            c.bind("<Enter>", lambda e, k=idx: self._mudar_hover_simb(k))
            c.bind("<Leave>", lambda e, k=idx: self._mudar_hover_simb(None))
            self.slots_simbolo.append(c)

        self.seta_simb_dir = self._criar_seta_carrossel(self.linha_simb, "›", lambda: self._mover_simbolos(1))
        self.seta_simb_dir.pack(side="left", padx=(2, 0))

        # --- ESCOLHA O TEMA (os 3 temas lado a lado) ---
        self.lbl_tema = tk.Label(self.conteudo, text="ESCOLHA O TEMA:",
                                 font=(FONTE_MARCADOR, 13), bg=tema["fundo"],
                                 fg=tema["texto_escuro"], anchor="w")
        self.lbl_tema.pack(fill="x", pady=(16, 6))

        self.linha_tema = tk.Frame(self.conteudo, bg=tema["fundo"])
        self.linha_tema.pack(fill="x")

        self.slots_tema = []
        for idx in range(3):
            c = tk.Canvas(self.linha_tema, width=108, height=108, bg=tema["fundo"],
                          highlightthickness=0, cursor="hand2")
            c.pack(side="left", expand=True, fill="x", padx=5)
            c.bind("<Configure>", lambda e, k=idx: self._desenhar_cartao_tema(k))
            c.bind("<Button-1>", lambda e, k=idx: self.escolher_tema(k))
            c.bind("<Enter>", lambda e, k=idx: self._mudar_hover_tema(k))
            c.bind("<Leave>", lambda e, k=idx: self._mudar_hover_tema(None))
            self.slots_tema.append(c)

        # --- TAMANHO DO TABULEIRO ---
        self.lbl_tab = tk.Label(self.conteudo, text="TAMANHO DO TABULEIRO:",
                                font=(FONTE_MARCADOR, 13), bg=tema["fundo"],
                                fg=tema["texto_escuro"], anchor="w")
        self.lbl_tab.pack(fill="x", pady=(16, 6))

        self.linha_tab = tk.Frame(self.conteudo, bg=tema["fundo"])
        self.linha_tab.pack(fill="x")
        self.botoes_tab = {}
        for idx, nome in enumerate(TAMANHOS_UI):
            b = BotaoPilula(self.linha_tab, nome.upper(),
                            lambda n=nome: self.escolher_tabuleiro(n),
                            estilo="contorno", altura=46, raio=22,
                            fonte=(FONTE_MARCADOR, 12), fundo_pai=tema["fundo"])
            pad = (0, 6) if idx == 0 else ((6, 0) if idx == 2 else (3, 3))
            b.pack(side="left", expand=True, fill="x", padx=pad)
            self.botoes_tab[nome] = b

        # --- COMEÇAR PARTIDA ---
        self.btn_iniciar = BotaoPilula(self.conteudo, "COMEÇAR PARTIDA",
                                       self._ao_clicar_iniciar,
                                       estilo="preenchido", altura=56, raio=26,
                                       fonte=(FONTE_MARCADOR, 15), fundo_pai=tema["fundo"])
        self.btn_iniciar.pack(fill="x", pady=(22, 0))

        self.bind("<Configure>", self._ao_redimensionar)

    def _criar_seta_carrossel(self, pai, texto, comando):
        tema = tema_cores(self.jogo.tema_atual)
        lbl = tk.Label(pai, text=texto, font=("Arial", 26, "bold"),
                       bg=tema["fundo"], fg=tema["primaria"], cursor="hand2")
        lbl.bind("<Button-1>", lambda e: comando())
        lbl.bind("<Enter>", lambda e: lbl.config(fg=tema_cores(self.jogo.tema_atual)["hover"]))
        lbl.bind("<Leave>", lambda e: lbl.config(fg=tema_cores(self.jogo.tema_atual)["primaria"]))
        return lbl

    def _voltar_tela(self):
        self._ia_job_id += 1
        self.app.mostrar("modo")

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
        s = calcular_escala(l, a, 460, 620, margem=36)
        larg = min(int(round(l * 0.92)), int(round(460 * s)))
        self.conteudo.place_configure(width=larg)
        if not forcar and abs(s - self._escala) < 0.015:
            return
        self._escala = s

        tema = tema_cores(self.jogo.tema_atual)
        self.configure(bg=tema["fundo"])
        self.conteudo.configure(bg=tema["fundo"])
        self.cab_simb.configure(bg=tema["fundo"])
        self.linha_simb.configure(bg=tema["fundo"])
        self.linha_tema.configure(bg=tema["fundo"])
        self.linha_tab.configure(bg=tema["fundo"])

        self.voltar.configure(bg=tema["fundo"], fg=tema["primaria"],
                              font=escalar_fonte(("Arial", 30, "bold"), s))
        self.voltar.place_configure(x=max(10, int(round(16 * s))), y=max(6, int(round(10 * s))))

        self.titulo.configure(bg=tema["fundo"], fg=tema.get("titulo_cor", tema["primaria"]),
                              font=escalar_fonte((FONTE_MARCADOR, 22), s))
        self.titulo.pack_configure(pady=(0, max(6, int(round(12 * s)))))

        self.cab_simb.pack_configure(pady=(0, max(4, int(round(6 * s)))))
        self.lbl_simb.configure(bg=tema["fundo"], fg=tema["texto_escuro"],
                                font=escalar_fonte((FONTE_MARCADOR, 13), s))
        self.btn_trocar_j1.configure(bg=tema["fundo"], fg=tema["primaria"],
                                     font=escalar_fonte(("Arial", 10, "bold"), s))

        for lbl in (self.lbl_tema, self.lbl_tab):
            lbl.configure(bg=tema["fundo"], fg=tema["texto_escuro"],
                          font=escalar_fonte((FONTE_MARCADOR, 13), s))
        self.lbl_tema.pack_configure(pady=(max(8, int(round(16 * s))), max(4, int(round(6 * s)))))
        self.lbl_tab.pack_configure(pady=(max(8, int(round(16 * s))), max(4, int(round(6 * s)))))

        f_seta = escalar_fonte(("Arial", 26, "bold"), s)
        for seta in (self.seta_simb_esq, self.seta_simb_dir):
            seta.configure(bg=tema["fundo"], fg=tema["primaria"], font=f_seta)

        alt_simb = max(62, int(round(84 * s)))
        pad_s = max(2, int(round(3 * s)))
        for idx, c in enumerate(self.slots_simbolo):
            c.configure(bg=tema["fundo"], height=alt_simb)
            c.pack_configure(padx=pad_s)
            self._desenhar_cartao_simbolo(idx)

        alt_tema = max(84, int(round(108 * s)))
        pad_c = max(3, int(round(4 * s)))
        for idx, c in enumerate(self.slots_tema):
            c.configure(bg=tema["fundo"], height=alt_tema)
            c.pack_configure(padx=pad_c)
            self._desenhar_cartao_tema(idx)

        for idx, nome in enumerate(TAMANHOS_UI):
            b = self.botoes_tab[nome]
            p = max(3, int(round(6 * s)))
            pad = (0, p) if idx == 0 else ((p, 0) if idx == 2 else (p // 2, p // 2))
            b.pack_configure(padx=pad)
            b.aplicar_tema(tema, fundo_pai=tema["fundo"])
            b.atualizar_escala(s)

        self.btn_iniciar.pack_configure(pady=(max(12, int(round(22 * s))), 0))
        self.btn_iniciar.aplicar_tema(tema, fundo_pai=tema["fundo"])
        self.btn_iniciar.atualizar_escala(s)

    def _mover_simbolos(self, passo):
        self._pagina_simb = (self._pagina_simb + passo) % 2
        self._hover_simb = None
        for idx in range(5):
            self._desenhar_cartao_simbolo(idx)

    def _mudar_hover_simb(self, idx):
        ant = self._hover_simb
        self._hover_simb = idx
        if ant is not None:
            self._desenhar_cartao_simbolo(ant)
        if idx is not None:
            self._desenhar_cartao_simbolo(idx)

    def _mudar_hover_tema(self, idx):
        ant = self._hover_tema
        self._hover_tema = idx
        if ant is not None:
            self._desenhar_cartao_tema(ant)
        if idx is not None:
            self._desenhar_cartao_tema(idx)

    def _simbolo_no_slot(self, slot_idx):
        return SIMBOLOS_OPCOES[self._pagina_simb * 5 + slot_idx]

    def _tema_no_slot(self, slot_idx):
        return NOMES_TEMAS_UI[slot_idx]

    def _desenhar_cartao_simbolo(self, slot_idx):
        c = self.slots_simbolo[slot_idx]
        simb = self._simbolo_no_slot(slot_idx)
        c.delete("all")
        l, a = c.winfo_width(), c.winfo_height()
        if l < 24 or a < 24:
            return
        s = self._escala
        tema = tema_cores(self.jogo.tema_atual)
        cartao_base = tema.get("cartao_fundo", "#FFFFFF")

        etiqueta = ""
        bloqueado = False
        ativo = False
        ia_badge = False

        if self._etapa == 0:
            ativo = (simb == self.jogo.simbolos[0])
            etiqueta = ("VOCÊ" if self.jogo.vs_ia else "J 1") if ativo else ""
        else:
            if simb == self.jogo.simbolos[0]:
                bloqueado = True
                etiqueta = "VOCÊ" if self.jogo.vs_ia else "J 1"
            elif self._etapa == 2 and simb == self.jogo.simbolos[1]:
                ativo = True
                ia_badge = self.jogo.vs_ia
                etiqueta = "IA" if self.jogo.vs_ia else "J 2"

        travado = bloqueado or (self.jogo.vs_ia and self._etapa == 1)
        c.configure(cursor="arrow" if travado else "hand2")
        hover = (slot_idx == self._hover_simb) and not travado

        m = max(3, int(round(4 * s)))
        tem_sombra = bool(tema["sombra"])
        dy = max(2, int(round(3 * s))) if tem_sombra else 0
        r = max(10, int(round(15 * s)))

        cor_ativa = tema.get("destaque_turno", tema["primaria"])
        if bloqueado:
            fundo = misturar(tema["borda"], cartao_base, 0.12)
            borda = misturar(tema["borda"], cartao_base, 0.40)
            cor_simb = misturar(cor_ativa, cartao_base, 0.42)
            larg_borda = max(1, int(round(1.5 * s)))
        else:
            fundo = tema["vitoria_fundo"] if ativo else (tema["hover_contorno"] if hover else cartao_base)
            borda = tema["hover"] if hover else (cor_ativa if ativo else tema["borda"])
            cor_simb = cor_ativa
            larg_borda = max(2, int(round((3 if (ativo or hover) else 1.5) * s)))

        if ativo and not bloqueado and tem_sombra:
            retangulo_arredondado(c, m, m + dy, l - m, a - m, r, fill=tema["sombra"], outline="")
        retangulo_arredondado(c, m, m, l - m, a - m - dy, r,
                              fill=fundo, outline=borda, width=larg_borda)

        # Símbolo posicionado mais acima para deixar espaço livre para a etiqueta J 1 / J 2 / IA
        raio_simb = min(l - 12, (a - dy) * 0.62) * 0.34
        cy_simb = m + (a - dy - m) * (0.40 if etiqueta else 0.48)
        desenhar_simbolo_vetor(c, simb, l / 2, cy_simb, raio_simb, cor_simb,
                               espessura=max(3, int(round(4.2 * s))), cor_fundo=fundo)

        if etiqueta:
            # Pílula separada na parte inferior com fonte limpa e espaçada ("J 1", "J 2", "IA")
            bw = max(32, int(round(min(l - 16, 44 * s))))
            bh = max(15, int(round(18 * s)))
            bx1, bx2 = l / 2 - bw / 2, l / 2 + bw / 2
            by2 = a - m - dy - max(4, int(round(5 * s)))
            by1 = by2 - bh
            cor_pil = misturar(tema["primaria"], cartao_base, 0.35) if bloqueado else tema["primaria"]
            if ia_badge:
                cor_pil = tema["hover"]
            retangulo_arredondado(c, bx1, by1, bx2, by2, bh / 2, fill=cor_pil, outline="")
            c.create_text(l / 2, (by1 + by2) / 2, text=etiqueta,
                          font=escalar_fonte(("Arial", 8, "bold"), s),
                          fill=tema.get("texto_botao", "#FFFFFF"))

    def _desenhar_cartao_tema(self, slot_idx):
        c = self.slots_tema[slot_idx]
        nome = self._tema_no_slot(slot_idx)
        c.delete("all")
        l, a = c.winfo_width(), c.winfo_height()
        if l < 36 or a < 36:
            return
        s = self._escala
        tema_atual = tema_cores(self.jogo.tema_atual)
        cartao_base = tema_atual.get("cartao_fundo", "#FFFFFF")
        info = TEMAS_VISUAIS[nome]
        ativo = (nome == self.jogo.tema_atual)
        hover = (slot_idx == self._hover_tema)
        m = max(3, int(round(4 * s)))
        tem_sombra = bool(tema_atual["sombra"])
        dy = max(2, int(round(3 * s))) if tem_sombra else 0
        r = max(10, int(round(15 * s)))

        fundo = tema_atual["hover_contorno"] if (hover and not ativo) else cartao_base
        borda = tema_atual["hover"] if hover else (tema_atual["primaria"] if ativo else tema_atual["borda"])
        if ativo and tem_sombra:
            retangulo_arredondado(c, m, m + dy, l - m, a - m, r, fill=tema_atual["sombra"], outline="")
        retangulo_arredondado(c, m, m, l - m, a - m - dy, r,
                              fill=fundo, outline=borda,
                              width=max(2, int(round((3 if (ativo or hover) else 1.5) * s))))

        pad = max(8, int(round(10 * s)))
        y_texto = a - max(15, int(round(20 * s)))
        mx1, my1, mx2, my2 = m + pad, m + pad, l - m - pad, y_texto - max(6, int(round(8 * s)))
        rm = max(6, int(round(10 * s)))
        retangulo_arredondado(c, mx1, my1, mx2, my2, rm,
                              fill=info["previa_a"], outline=tema_atual["borda"], width=1)
        if mx2 - mx1 > 16 and my2 - my1 > 16:
            c.create_polygon(mx1 + rm, my2 - 2, mx2 - 2, my1 + rm, mx2 - 2, my2 - 2,
                             fill=info["previa_b"], outline="")

        c.create_text(l / 2, y_texto, text=nome.upper(),
                      font=escalar_fonte(("Arial", 7, "bold"), s),
                      fill=tema_atual["texto_escuro"])

    def _voltar_para_etapa_0(self):
        self._ia_job_id += 1
        self._etapa = 0
        self._atualizar_tela()

    def escolher_simbolo(self, slot_idx):
        simb = self._simbolo_no_slot(slot_idx)
        if self.jogo.vs_ia:
            if self._etapa == 1:
                return   # aguarda a IA terminar de escolher
            self.jogo.definir_simbolo(0, simb)
            self._etapa = 1
            self._atualizar_tela()
            self._ia_job_id += 1
            jid = self._ia_job_id
            self.after(550, lambda: self._ia_escolher_simbolo(jid))
        else:
            if self._etapa == 0:
                self.jogo.definir_simbolo(0, simb)
                self._etapa = 1
                self._atualizar_tela()
            else:
                if simb == self.jogo.simbolos[0]:
                    return
                self.jogo.definir_simbolo(1, simb)
                self._etapa = 2
                self._atualizar_tela()

    def _ia_escolher_simbolo(self, jid):
        if jid != self._ia_job_id or not self.jogo.vs_ia:
            return
        simb_ia = self.jogo.escolher_simbolo_ia()
        self._etapa = 2
        # Se o símbolo escolhido pela IA estiver na outra página, mostra para o usuário ver
        idx_global = SIMBOLOS_OPCOES.index(simb_ia)
        self._pagina_simb = idx_global // 5
        self._atualizar_tela()

    def escolher_tema(self, slot_idx):
        self.jogo.definir_tema(self._tema_no_slot(slot_idx))
        self._atualizar_tela()

    def escolher_tabuleiro(self, nome):
        self.jogo.tab_atual = nome
        self._atualizar_tela()

    def _ao_clicar_iniciar(self):
        if self._etapa != 2:
            return
        self.app.iniciar_partida()

    def _atualizar_tela(self):
        self._aplicar_escala(forcar=True)
        if self.jogo.vs_ia:
            if self._etapa == 0:
                self.lbl_simb.config(text="VOCÊ - ESCOLHA O SÍMBOLO:")
                self.btn_trocar_j1.pack_forget()
                self.btn_iniciar.ajustar(texto="VOCÊ: ESCOLHA SEU SÍMBOLO",
                                         estilo="contorno", apagado=True)
            elif self._etapa == 1:
                self.lbl_simb.config(text="COMPUTADOR (IA) ESCOLHENDO...")
                self.btn_trocar_j1.pack_forget()
                self.btn_iniciar.ajustar(texto="AGUARDE A IA ESCOLHER...",
                                         estilo="contorno", apagado=True)
            else:
                self.lbl_simb.config(text="IA ESCOLHEU O SÍMBOLO!")
                self.btn_trocar_j1.config(text="‹ TROCAR MEU")
                self.btn_trocar_j1.pack(side="right")
                self.btn_iniciar.ajustar(texto="COMEÇAR PARTIDA",
                                         estilo="preenchido", apagado=False)
        else:
            if self._etapa == 0:
                self.lbl_simb.config(text="JOGADOR 1 - ESCOLHA O SÍMBOLO:")
                self.btn_trocar_j1.pack_forget()
                self.btn_iniciar.ajustar(texto="JOGADOR 1: ESCOLHA O SÍMBOLO",
                                         estilo="contorno", apagado=True)
            elif self._etapa == 1:
                self.lbl_simb.config(text="JOGADOR 2 - ESCOLHA O SÍMBOLO:")
                self.btn_trocar_j1.config(text="‹ TROCAR J 1")
                self.btn_trocar_j1.pack(side="right")
                self.btn_iniciar.ajustar(texto="JOGADOR 2: ESCOLHA O SÍMBOLO",
                                         estilo="contorno", apagado=True)
            else:
                self.lbl_simb.config(text="JOGADOR 2 - ESCOLHA O SÍMBOLO:")
                self.btn_trocar_j1.config(text="‹ TROCAR J 1")
                self.btn_trocar_j1.pack(side="right")
                self.btn_iniciar.ajustar(texto="COMEÇAR PARTIDA",
                                         estilo="preenchido", apagado=False)

        for idx in range(5):
            self._desenhar_cartao_simbolo(idx)
        for idx in range(3):
            self._desenhar_cartao_tema(idx)
        for nome, b in self.botoes_tab.items():
            b.ajustar(estilo="preenchido" if nome == self.jogo.tab_atual else "contorno")

    def ao_mostrar(self):
        """Chamada quando a tela é aberta: inicia sempre na etapa 1 de escolha de símbolo."""
        self._ia_job_id += 1
        self._etapa = 0
        self._atualizar_tela()
