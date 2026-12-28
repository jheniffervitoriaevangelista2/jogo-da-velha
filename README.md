# Jogo da Velha

Aplicativo desktop para computador e notebook, desenvolvido em Python com interface gráfica em Tkinter.  
O jogo roda localmente no seu computador (online e offline, funciona com ou sem internet), permitindo jogar contra o computador (IA) ou em 2 jogadores no mesmo computador.

---

## Capturas de Tela

| ![Tela Inicial](<img width="1917" height="1107" alt="print1" src="https://github.com/user-attachments/assets/fd03258d-3b92-4146-8bc2-473210739a26" />) |

| ![Escolha do Modo](<img width="1917" height="1107" alt="print2" src="https://github.com/user-attachments/assets/3ffa0112-d793-4d05-8f29-7eba0edb2bf9" />) |

| ![Mais Configurações](<img width="1917" height="1106" alt="print3" src="https://github.com/user-attachments/assets/775dcf98-7c83-484c-8102-65405f708e91" />) |

| ![Partida](<img width="1917" height="1106" alt="print4" src="https://github.com/user-attachments/assets/5466b31e-277e-43d7-9f35-a79b989fee24" />) |

---

## Identidade Visual

Toda a direção visual do projeto foi **idealizada por mim**, incluindo:
- O layout completo das 4 telas (Entrada, Configuração, Mais Configurações e Partida).
- A definição das paletas de cores e os 3 temas visuais (`Clássico`, `Branco e Roxo` e `Branco e Verde`).
- A criação e seleção dos **10 símbolos** personalizados (`X`, `O`, triângulo, quadrado, estrela, folha, bolsa de dinheiro, espada, chama e raio).
- A ideia e o modelo dos tabuleiros diferenciados **4x4 (Losango Diamante)** e **5x5 (Pirâmide Triangular)**.

---

## Funcionalidades

- **Aplicativo Desktop:** feito exclusivamente para computador e notebook (Windows, macOS e Linux com Python 3).
- **Offline e Local:** não requer conexão com a internet.
- **2 Modos de Jogo:**
  - **Jogador vs Jogador:** dois jogadores alternam turnos no mesmo computador (cada um escolhe seu próprio símbolo antes da partida).
  - **Jogador vs Computador:** jogue contra a Inteligência Artificial em 3 níveis de dificuldade (após você escolher seu símbolo, a IA escolhe o dela automaticamente).
- **3 Níveis de Dificuldade:**
  - **Fácil:** faz jogadas mais aleatórias.
  - **Médio:** avalia pontuações por casa para atacar e bloquear linhas.
  - **Difícil:** usa o algoritmo **Minimax** no tabuleiro `3x3` (joga de forma perfeita e nunca perde) e heurística avançada nos tabuleiros maiores.
- **3 Formatos de Tabuleiro:**
  - **3x3:** grade tradicional (`#`), vence com 3 em linha.
  - **4x4 — Losango Diamante:** tabuleiro diagonal rotacionado em 45° (16 casas), vence com 4 em linha.
  - **5x5 — Pirâmide Triangular:** formato em 5 camadas triangulares (`25` casas no total), vence com 4 em linha.
- **10 Símbolos:**
  - `X`, `O`, triângulo, quadrado, estrela, folha, bolsa de dinheiro, espada, chama e raio.
- **3 Temas Visuais:**
  - **Clássico** (preto e turquesa)
  - **Branco e Roxo**
  - **Branco e Verde**
- **Layout Responsivo:** abre em uma janela compacta (`560x740`) e se adapta proporcionalmente quando maximizada.

---

## Tecnologias Utilizadas

- Python 3
- Tkinter *(biblioteca gráfica padrão que já vem instalada com o Python)*
- Pillow *(opcional, usada para renderizar os símbolos e tabuleiros com suavização 4x anti-aliasing)*

---

## Como Executar no seu Computador

1. Certifique-se de ter o Python 3 instalado no computador.
   ```
3. *(Opcional, recomendado para melhor qualidade visual)* Instale a dependência do `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```
4. Execute o arquivo principal:
   ```bash
   python jogodavelha.py
   ```

---

## Estrutura dos Arquivos

| Arquivo | Função |
|---|---|
| `jogodavelha.py` | Arquivo principal que cria a janela e gerencia as 4 telas. |
| `jogo.py` | Regras do jogo, placar, verificação de vitória e a IA (heurística + Minimax). |
| `config.py` | Paletas dos 3 temas, lista dos 10 símbolos e definições dos tabuleiros. |
| `entrada.py` | Tela 1 — Tela inicial com tabuleiro inclinado e botão de início. |
| `modo.py` | Tela 2 — Escolha do modo de jogo e nível de dificuldade. |
| `telaconfig.py` | Tela 3 — Escolha dos símbolos (J1/J2 ou Você/IA), tema e tamanho do tabuleiro. |
| `partida.py` | Tela 4 — Placar, aviso de turno, tabuleiro e controle da partida. |
| `tabuleiro.py` | Desenho dos tabuleiros `3x3`, `4x4` Diamante e `5x5` Pirâmide. |
| `simbolos.py` | Desenho vetorial em alta nitidez dos 10 símbolos. |
| `estilo_visual.py` | Botões em pílula, hover, fundo suave e ícones de interface. |
| `widgets.py` | Funções de escala responsiva, mistura de cores e desenho arredondado. |
| `fontes.py` | Carregamento privado da fonte `PermanentMarker-Regular.ttf` no Windows. |
| `imagens.py` | Carregador auxiliar de imagens da pasta `imagens/`. |

---

## Desenvolvimento e Observações

- **Desenvolvimento:** projeto desenvolvido em Python com código organizado em módulos separados para facilitar o estudo e a manutenção, unindo criação visual própria com implementação de interface responsiva e algoritmo Minimax.
- **Observações:**
  - Aplicação totalmente desktop (não é executada diretamente no navegador nem em celulares).
  - Não possui modo multiplayer online pela internet; no modo 2 jogadores, as jogadas são feitas alternadamente no mesmo dispositivo.
  - A fonte `PermanentMarker-Regular.ttf` é carregada apenas temporariamente na memória no Windows (`fontes.py`); em macOS ou Linux, recomenda-se instalá-la no sistema.
