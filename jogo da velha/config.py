# -*- coding: utf-8 -*-
# CONFIG - tudo que é "configuração fixa" do jogo: cores, temas, tabuleiros...
# Quer mudar uma cor, criar um tema novo ou ajustar um tabuleiro? É aqui!

import math

# ---------------------------------------------------------
# CORES DO VISUAL E OS 6 TEMAS (3 claros + 3 escuros)
# ---------------------------------------------------------
FUNDO = "#FFFFFF"
FUNDO_BRILHO = "#EFE7FF"
FUNDO_CASA = "#FFFFFF"
FUNDO_CARTAO = "#FFFFFF"
NEON = "#7C3AED"
NEON_BRILHO = "#DDD6FE"
DESTAQUE = "#F59E0B"
DESTAQUE_BRILHO = "#FEF3C7"
BOTAO = "#7C3AED"
BOTAO_HOVER = "#6D28D9"
BOTAO_ATIVO = "#5B21B6"
AZUL = "#7C3AED"
AZUL_HOVER = "#6D28D9"
BORDA_APAGADA = "#C4B5FD"
TEXTO_CLARO = "#5B21B6"
TEXTO_ESCURO = "#1E1338"
TEXTO_APAGADO = "#9E91BC"
CIANO = "#7C3AED"
ROSA = "#8B5CF6"
BOTAO_NEON = "#7C3AED"
BOTAO_NEON_HOVER = "#6D28D9"
BOTAO_NEON_BORDA = "#7C3AED"
BOTAO_NEON_BRILHO = "#DDD6FE"

# Casas de quem ganhou
CASA_VENCEDORA = "#EDE9FE"
BORDA_VENCEDORA = "#6D28D9"
BRILHO_VENCEDORA = "#DDD6FE"

# Fonte de letra de marcador (arquivo na pasta "fontes")
FONTE_MARCADOR = "Permanent Marker"

# Os 3 temas visuais exibidos em "Mais configurações"
TEMA_PADRAO = "Branco e Roxo"
TEMAS_VISUAIS = {
    "Clássico": {
        "fundo": "#FFFFFF",
        "cartao_fundo": "#FFFFFF",
        "brilho": "#F1F5F9",
        "primaria": "#000000",
        "hover": "#262626",
        "hover_contorno": "#EAEAEA",
        "borda": "#262626",
        "sombra": "#D4D4D8",
        "texto_escuro": "#000000",
        "grade": "#000000",
        "peca_0": "#000000",
        "peca_1": "#00A896",
        "vitoria": "#00A896",
        "vitoria_fundo": "#E0F7F4",
        "previa_a": "#FFFFFF",
        "previa_b": "#000000",
    },
    "Branco e Roxo": {
        "fundo": "#FFFFFF",
        "cartao_fundo": "#FFFFFF",
        "brilho": "#EFE7FF",
        "primaria": "#7C3AED",
        "hover": "#5B21B6",
        "hover_contorno": "#E5D9FC",
        "borda": "#8B5CF6",
        "sombra": "#DDD6FE",
        "texto_escuro": "#2E1065",
        "grade": "#6D28D9",
        "peca_0": "#DF3EA8",
        "peca_1": "#7C3AED",
        "vitoria": "#5B21B6",
        "vitoria_fundo": "#EDE9FE",
        "previa_a": "#FFFFFF",
        "previa_b": "#7C3AED",
    },
    "Branco e Verde": {
        "fundo": "#FFFFFF",
        "cartao_fundo": "#FFFFFF",
        "brilho": "#E3FFF0",
        "primaria": "#00FF7F",
        "hover": "#00D96B",
        "hover_contorno": "#E6FFF2",
        "borda": "#00C864",
        "sombra": "#B8FAD8",
        "texto_escuro": "#063B22",
        "texto_botao": "#063B22",
        "titulo_cor": "#00B85C",
        "destaque_turno": "#00B85C",
        "grade": "#00FF7F",
        "peca_0": "#00FF7F",
        "peca_1": "#065F46",
        "vitoria": "#065F46",
        "vitoria_fundo": "#DCFCE7",
        "previa_a": "#FFFFFF",
        "previa_b": "#00FF7F",
    },
}

# Os 10 símbolos disponíveis na tela de ajustes (5 clássicos + 5 novos)
SIMBOLOS_OPCOES = ("X", "O", "▲", "■", "★", "folha", "bolsa", "espada", "chama", "raio")
SIMBOLOS_DISPONIVEIS = [
    ("X", "O"),
    ("O", "X"),
    ("▲", "■"),
    ("■", "▲"),
    ("★", "O"),
]

# ---------------------------------------------------------
# OS TABULEIROS ("vitoria" = quantas peças em linha para ganhar)
# ---------------------------------------------------------
TABULEIROS = {
    "3x3": {"tipo": "quadrado", "tamanho": 3, "vitoria": 3},
    "4x4": {"tipo": "diamante", "tamanho": 4, "vitoria": 4},
    "5x5": {"tipo": "piramide", "camadas": 5, "vitoria": 4},
    "⬡ Hex": {"tipo": "hexagono", "raio": 3, "vitoria": 4},
    "♾ Infinito": {"tipo": "infinito", "vitoria": 5},
}

# Mantido por compatibilidade
TEMA_CLASSICO = TEMA_PADRAO
TEMAS = {nome: ("X", "O") for nome in TEMAS_VISUAIS}

DIFICULDADES = ("Fácil", "Médio", "Difícil")

# Direções em que dá pra formar uma linha
DIRECOES_QUADRADO = [(1, 0), (0, 1), (1, 1), (1, -1)]
DIRECOES_HEXAGONO = [(1, 0), (0, 1), (1, -1)]
DIRECOES_PIRAMIDE = [(0, 1), (1, 0), (1, 2), (1, 1)]

# As 8 linhas do 3x3 (usadas pela IA "Difícil", que nunca perde)
LINHAS_3X3 = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6),
              (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

# Tamanhos do desenho
LARGURA_BASE = 560
ALTURA_BASE = 740
TAM = 560
MARGEM = 20
LADO_MAX = 1400    # limite folgado para permitir crescer em telas grandes
ESCALA_MAX = 800
RAIZ3 = math.sqrt(3)