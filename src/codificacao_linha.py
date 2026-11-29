"""
Codificação de linha (banda base).

Cada função "codificar" transforma bits em níveis de tensão (números reais).
Cada função "decodificar" recebe os níveis com ruído e decide qual bit foi enviado.
"""

# ---------------------------------------------------------------- NRZ polar
# bit 1 -> +1 V | bit 0 -> -1 V  (1 símbolo por bit)

def nrz_codificar(bits):
    simbolos = []
    for b in bits:
        if b == 1:
            simbolos.append(1.0)
        else:
            simbolos.append(-1.0)
    return simbolos


def nrz_decodificar(recebido):
    bits = []
    for r in recebido:
        if r > 0:
            bits.append(1)
        else:
            bits.append(0)
    return bits


# ---------------------------------------------------------------- Manchester
# Convenção IEEE 802.3: bit 1 -> transição baixo->alto [-1, +1]
#                       bit 0 -> transição alto->baixo [+1, -1]
# São 2 símbolos por bit: o sinal ocupa o dobro de banda do NRZ.

def manchester_codificar(bits):
    simbolos = []
    for b in bits:
        if b == 1:
            simbolos.append(-1.0)
            simbolos.append(1.0)
        else:
            simbolos.append(1.0)
            simbolos.append(-1.0)
    return simbolos


def manchester_decodificar(recebido):
    """Compara as duas metades do bit: se a segunda for maior, houve subida -> bit 1."""
    bits = []
    for i in range(0, len(recebido), 2):
        primeira_metade = recebido[i]
        segunda_metade = recebido[i + 1]
        if segunda_metade > primeira_metade:
            bits.append(1)
        else:
            bits.append(0)
    return bits


# ---------------------------------------------------------------- AMI bipolar
# bit 0 -> 0 V | bit 1 -> alterna entre +1 V e -1 V  (3 níveis, 1 símbolo por bit)

def ami_codificar(bits):
    simbolos = []
    ultimo_pulso = -1.0
    for b in bits:
        if b == 0:
            simbolos.append(0.0)
        else:
            ultimo_pulso = -ultimo_pulso      # inverte a polaridade a cada bit 1
            simbolos.append(ultimo_pulso)
    return simbolos


def ami_decodificar(recebido, limiar=0.5):
    """Se o módulo do nível passa do limiar, é um pulso (bit 1); senão, é bit 0."""
    bits = []
    for r in recebido:
        if abs(r) > limiar:
            bits.append(1)
        else:
            bits.append(0)
    return bits
