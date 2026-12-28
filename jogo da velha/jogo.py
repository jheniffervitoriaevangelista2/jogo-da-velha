# -*- coding: utf-8 -*-
# JOGO - as regras e a IA. Aqui NÃO tem nada de tela, só a lógica.
# Ele guarda as configurações escolhidas, as peças no tabuleiro e o placar.

import random
from config import (TABULEIROS, TEMAS_VISUAIS, TEMA_PADRAO, SIMBOLOS_OPCOES,
                    DIRECOES_QUADRADO, DIRECOES_HEXAGONO, DIRECOES_PIRAMIDE, LINHAS_3X3)


def vencedor_3x3(tab):
    for a, b, c in LINHAS_3X3:
        if tab[a] is not None and tab[a] == tab[b] == tab[c]:
            return tab[a]
    return None


class Jogo:
    def __init__(self):
        # Configurações (valores padrão) - as telas de modo e config mudam isso
        self.vs_ia = True             # padrão: Jogador vs Computador (como no modelo)
        self.dificuldade = "Difícil"
        self.escolha = 0              # jogador humano é sempre o índice 0 na lógica
        self.simbolos = ["X", "O"]    # [símbolo jogador 1 / você, símbolo jogador 2 / computador]
        self.tema_atual = TEMA_PADRAO
        self.tab_atual = "3x3"
        self._atualizar_cores_tema()

        # Placar
        self.vitorias = [0, 0]
        self.rodadas = 0
        self.empates = 0

        self.novo_jogo()

    # ---------- Atalhos úteis ----------
    def _atualizar_cores_tema(self):
        t = TEMAS_VISUAIS.get(self.tema_atual, TEMAS_VISUAIS[TEMA_PADRAO])
        self.cores = [t["peca_0"], t["peca_1"]]

    def definir_tema(self, nome):
        self.tema_atual = nome
        self._atualizar_cores_tema()

    def definir_simbolo(self, jogador, simbolo):
        self.simbolos[jogador] = simbolo
        outro = 1 - jogador
        if self.simbolos[outro] == simbolo:
            self.simbolos[outro] = self._simbolo_oposto(simbolo)

    def _simbolo_oposto(self, simbolo):
        pares = {
            "X": "O", "O": "X",
            "▲": "■", "■": "▲",
            "★": "raio", "raio": "★",
            "folha": "chama", "chama": "folha",
            "espada": "bolsa", "bolsa": "espada",
        }
        sugestao = pares.get(simbolo)
        if sugestao and sugestao != simbolo:
            return sugestao
        return next(s for s in SIMBOLOS_OPCOES if s != simbolo)

    def escolher_simbolo_ia(self):
        """A IA escolhe seu próprio símbolo (diferente do símbolo do jogador)."""
        simbolo_jog = self.simbolos[0]
        disponiveis = [s for s in SIMBOLOS_OPCOES if s != simbolo_jog]
        if self.dificuldade == "Fácil":
            escolha = random.choice(disponiveis)
        else:
            oposto = self._simbolo_oposto(simbolo_jog)
            candidatos = [oposto] + [s for s in disponiveis if s != oposto]
            escolha = candidatos[0] if self.dificuldade == "Difícil" else random.choice(candidatos[:3])
        self.simbolos[1] = escolha
        return escolha

    @property
    def modo(self):
        return TABULEIROS[self.tab_atual]

    @property
    def indice_ia(self):
        return 1 - self.escolha

    def simbolo(self, jogador):
        return self.simbolos[jogador]

    def nome_jogador(self, jogador):
        if self.vs_ia:
            return "Você" if jogador == self.escolha else "Computador"
        return "Jogador 1" if jogador == self.escolha else "Jogador 2"

    def direcoes(self):
        tipo = self.modo["tipo"]
        if tipo == "hexagono":
            return DIRECOES_HEXAGONO
        if tipo == "piramide":
            return DIRECOES_PIRAMIDE
        return DIRECOES_QUADRADO

    # ---------- Partida ----------
    def zerar_placar(self):
        self.vitorias = [0, 0]
        self.rodadas = 0
        self.empates = 0

    def novo_jogo(self):
        self.pecas = {}              # guarda {casa: jogador}. Começa vazio
        self.vez = 0                 # quem tem a 1ª peça (X) começa
        self.fim = False
        self.linha_vencedora = []

    def vez_da_ia(self):
        return self.vs_ia and not self.fim and self.vez == self.indice_ia

    def pode_jogar(self, casa):
        return not self.fim and casa not in self.pecas

    def coordenadas_visiveis(self):
        """Lista as casas que aparecem na tela."""
        modo = self.modo
        if modo["tipo"] in ("quadrado", "diamante"):
            n = modo["tamanho"]
            return [(q, r) for r in range(n) for q in range(n)]
        if modo["tipo"] == "piramide":
            camadas = modo["camadas"]
            return [(r, c) for r in range(camadas) for c in range(2 * r + 1)]
        if modo["tipo"] == "hexagono":
            raio = modo["raio"]
            return [(q, r) for r in range(-raio, raio + 1)
                    for q in range(-raio, raio + 1) if abs(q + r) <= raio]
        # Infinito: peças jogadas + 2 casas de folga em volta (o tabuleiro cresce)
        if not self.pecas:
            qs, rs = [0], [0]
        else:
            qs = [c[0] for c in self.pecas]
            rs = [c[1] for c in self.pecas]
        min_q, max_q = min(qs) - 2, max(qs) + 2
        min_r, max_r = min(rs) - 2, max(rs) + 2
        falta = 7 - (max_q - min_q + 1)
        if falta > 0:
            min_q -= falta // 2
            max_q += falta - falta // 2
        falta = 7 - (max_r - min_r + 1)
        if falta > 0:
            min_r -= falta // 2
            max_r += falta - falta // 2
        return [(q, r) for r in range(min_r, max_r + 1)
                for q in range(min_q, max_q + 1)]

    def jogar(self, casa):
        """Faz a jogada da vez. Devolve: o número de quem ganhou, 'empate' ou None."""
        jogador = self.vez
        self.pecas[casa] = jogador
        resultado = None
        linha = self.verificar_vitoria(casa, jogador)
        if linha:
            self.fim = True
            self.linha_vencedora = linha
            resultado = jogador
            self.vitorias[jogador] += 1
        elif self.modo["tipo"] != "infinito" and len(self.pecas) == len(self.coordenadas_visiveis()):
            self.fim = True
            resultado = "empate"
            self.empates += 1
        else:
            self.vez = 1 - self.vez
        if self.fim:
            self.rodadas += 1
        return resultado

    def verificar_vitoria(self, casa, jogador):
        """Olha em volta da última jogada e conta quantas peças iguais estão em linha."""
        for dq, dr in self.direcoes():
            linha = [casa]
            for sentido in (1, -1):
                q, r = casa
                while True:
                    q += dq * sentido
                    r += dr * sentido
                    if self.pecas.get((q, r)) == jogador:
                        linha.append((q, r))
                    else:
                        break
            if len(linha) >= self.modo["vitoria"]:
                return linha
        return None

    # ---------- A IA ----------
    def valor_da_casa(self, casa, jogador):
        """Quanto vale jogar nessa casa: quanto mais peças em linha, mais pontos."""
        total = 0
        for dq, dr in self.direcoes():
            qtd = 1
            for sentido in (1, -1):
                q, r = casa
                while True:
                    q += dq * sentido
                    r += dr * sentido
                    if self.pecas.get((q, r)) == jogador:
                        qtd += 1
                    else:
                        break
            if qtd >= self.modo["vitoria"]:
                return 1_000_000   # essa jogada ganha o jogo
            total += 10 ** qtd
        return total

    def escolher_jogada_ia(self):
        livres = [k for k in self.coordenadas_visiveis() if k not in self.pecas]
        ia, humano = self.indice_ia, self.escolha
        modo = self.modo

        # FÁCIL: na maior parte das vezes joga em qualquer casa
        if self.dificuldade == "Fácil" and random.random() < 0.65:
            return random.choice(livres)

        # DIFÍCIL no 3x3: jogada perfeita (nunca perde)
        if self.dificuldade == "Difícil" and modo["tipo"] == "quadrado" and modo["tamanho"] == 3:
            return self.jogada_perfeita_3x3()

        # MÉDIO (e Difícil nos outros tabuleiros): ganha, bloqueia, joga perto do meio
        if modo["tipo"] in ("quadrado", "diamante"):
            cq = cr = (modo["tamanho"] - 1) / 2
        elif modo["tipo"] == "piramide":
            cq, cr = 2.5, 2.5
        elif self.pecas and modo["tipo"] == "infinito":
            cq = sum(c[0] for c in self.pecas) / len(self.pecas)
            cr = sum(c[1] for c in self.pecas) / len(self.pecas)
        else:
            cq = cr = 0
        defesa = 1.0 if self.dificuldade == "Difícil" else 0.9
        sorte = 0.2 if self.dificuldade == "Difícil" else 1.0

        melhor, melhor_nota = livres[0], -1
        for casa in livres:
            nota = self.valor_da_casa(casa, ia) + defesa * self.valor_da_casa(casa, humano)
            nota += max(0, 3 - (abs(casa[0] - cq) + abs(casa[1] - cr)))
            nota += random.random() * sorte
            if nota > melhor_nota:
                melhor, melhor_nota = casa, nota
        return melhor

    def jogada_perfeita_3x3(self):
        ia = self.indice_ia
        tab = tuple(self.pecas.get((i % 3, i // 3)) for i in range(9))
        memoria = {}
        melhores, melhor_valor = [], -2
        for i in range(9):
            if tab[i] is not None:
                continue
            novo = tab[:i] + (ia,) + tab[i + 1:]
            if vencedor_3x3(novo) == ia:
                return (i % 3, i // 3)   # ganha na hora
            valor = self.valor_minimax(novo, 1 - ia, ia, memoria)
            if valor > melhor_valor:
                melhor_valor, melhores = valor, [i]
            elif valor == melhor_valor:
                melhores.append(i)
        # entre as jogadas igualmente seguras, escolhe a que mais pressiona o adversário
        i = max(melhores, key=lambda k: self.valor_da_casa((k % 3, k // 3), ia)
                + self.valor_da_casa((k % 3, k // 3), 1 - ia) + random.random())
        return (i % 3, i // 3)

    def valor_minimax(self, tab, vez, ia, memoria):
        """Testa todas as jogadas possíveis: +1 se a IA ganha, 0 empate, -1 se perde."""
        chave = (tab, vez)
        if chave in memoria:
            return memoria[chave]
        v = vencedor_3x3(tab)
        if v is not None:
            res = 1 if v == ia else -1
        elif None not in tab:
            res = 0
        else:
            valores = []
            for i in range(9):
                if tab[i] is None:
                    novo = tab[:i] + (vez,) + tab[i + 1:]
                    valores.append(self.valor_minimax(novo, 1 - vez, ia, memoria))
            res = max(valores) if vez == ia else min(valores)
        memoria[chave] = res
        return res