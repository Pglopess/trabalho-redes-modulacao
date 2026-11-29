"""
Modulações digitais em banda base complexa.

Cada símbolo é um número complexo: parte real = componente em fase (I),
parte imaginária = componente em quadratura (Q).
As constelações são normalizadas para energia média 1 por símbolo.
"""

import math

# ---------------------------------------------------------------- BPSK
# 1 bit por símbolo: bit 1 -> +1 | bit 0 -> -1

def bpsk_modular(bits):
    simbolos = []
    for b in bits:
        if b == 1:
            simbolos.append(complex(1, 0))
        else:
            simbolos.append(complex(-1, 0))
    return simbolos


def bpsk_demodular(recebido):
    bits = []
    for r in recebido:
        if r.real > 0:
            bits.append(1)
        else:
            bits.append(0)
    return bits


# ---------------------------------------------------------------- QPSK
# 2 bits por símbolo: 1º bit define o sinal de I, 2º bit o sinal de Q.
# Esse mapeamento já é Gray: vizinhos diferem em apenas 1 bit.

ESCALA_QPSK = 1 / math.sqrt(2)


def qpsk_modular(bits):
    simbolos = []
    for i in range(0, len(bits), 2):
        if bits[i] == 1:
            parte_i = 1
        else:
            parte_i = -1
        if bits[i + 1] == 1:
            parte_q = 1
        else:
            parte_q = -1
        simbolos.append(complex(parte_i, parte_q) * ESCALA_QPSK)
    return simbolos


def qpsk_demodular(recebido):
    bits = []
    for r in recebido:
        if r.real > 0:
            bits.append(1)
        else:
            bits.append(0)
        if r.imag > 0:
            bits.append(1)
        else:
            bits.append(0)
    return bits


# ---------------------------------------------------------------- 16-QAM
# 4 bits por símbolo: 2 bits escolhem o nível de I e 2 bits o nível de Q.
# Níveis -3, -1, +1, +3 com código Gray (vizinhos diferem em 1 bit).

GRAY_PARA_NIVEL = {
    (0, 0): -3,
    (0, 1): -1,
    (1, 1): 1,
    (1, 0): 3,
}
ESCALA_16QAM = 1 / math.sqrt(10)   # energia média dos níveis = 10 -> normaliza para 1


def _nivel_para_bits(valor):
    """Decide o nível mais próximo (limiares em -2, 0 e +2) e devolve os 2 bits."""
    if valor < -2:
        return [0, 0]
    elif valor < 0:
        return [0, 1]
    elif valor < 2:
        return [1, 1]
    else:
        return [1, 0]


def qam16_modular(bits):
    simbolos = []
    for i in range(0, len(bits), 4):
        nivel_i = GRAY_PARA_NIVEL[(bits[i], bits[i + 1])]
        nivel_q = GRAY_PARA_NIVEL[(bits[i + 2], bits[i + 3])]
        simbolos.append(complex(nivel_i, nivel_q) * ESCALA_16QAM)
    return simbolos


def qam16_demodular(recebido):
    bits = []
    for r in recebido:
        valor_i = r.real / ESCALA_16QAM    # desfaz a normalização
        valor_q = r.imag / ESCALA_16QAM
        bits += _nivel_para_bits(valor_i)
        bits += _nivel_para_bits(valor_q)
    return bits
