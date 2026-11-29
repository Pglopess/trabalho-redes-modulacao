"""
Configurações gerais do projeto.

Altere os valores aqui para mudar a simulação sem mexer no resto do código.
"""

from pathlib import Path

# Semente do gerador aleatório: com a mesma semente, os resultados se repetem.
SEED = 42

# Faixa de Eb/N0 (em dB) usada nas curvas de BER.
EBN0_DB = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]

# Critério de parada de cada ponto da curva:
# simula blocos de bits até ter pelo menos MIN_ERROS erros E pelo menos MIN_BITS bits,
# parando de qualquer forma ao chegar em MAX_BITS.
# MIN_BITS é importante no canal em rajada: lá os erros chegam em grupos, então
# 100 erros podem vir de só 2 ou 3 rajadas e a estimativa fica instável.
BITS_POR_BLOCO = 10_000
MIN_ERROS = 100
MIN_BITS = 200_000
MAX_BITS = 1_000_000

# Parâmetros do canal com ruído em rajada (modelo de Gilbert-Elliott).
# Estado "bom": ruído normal. Estado "ruim": ruído PENALIDADE_DB mais forte.
RAJADA_P_BOM_PARA_RUIM = 0.002   # chance de entrar numa rajada a cada símbolo
RAJADA_P_RUIM_PARA_BOM = 0.05    # chance de sair da rajada (duração média = 1/0.05 = 20 símbolos)
RAJADA_PENALIDADE_DB = 10        # quanto o ruído piora durante a rajada

# Experimentos de BER: quais esquemas e qual canal cada um usa.
EXPERIMENTOS = {
    "linha": {
        "titulo": "Codificação de linha (banda base) - canal AWGN",
        "esquemas": ["nrz", "manchester", "ami"],
        "canal": "awgn",
    },
    "modulacao": {
        "titulo": "Modulações digitais - canal AWGN",
        "esquemas": ["bpsk", "qpsk", "16qam"],
        "canal": "awgn",
    },
    "rajada": {
        "titulo": "Modulações digitais - canal com ruído em rajada",
        "esquemas": ["bpsk", "qpsk", "16qam"],
        "canal": "rajada",
    },
}

# Mensagem usada na demonstração (somente caracteres ASCII, sem acentos).
MENSAGEM_PADRAO = "Redes de Computadores: transmissao digital com ruido!"

# Pastas de saída.
PASTA_PROJETO = Path(__file__).parent
PASTA_RESULTADOS = PASTA_PROJETO / "results"
PASTA_LOGS = PASTA_RESULTADOS / "logs"
PASTA_CSV = PASTA_RESULTADOS / "csv"
PASTA_FIGURAS = PASTA_RESULTADOS / "figuras"
