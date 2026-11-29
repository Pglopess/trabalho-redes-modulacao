"""
Métricas: contagem de erros, BER e curvas teóricas para validar a simulação.
"""

import math


def contar_erros(bits_enviados, bits_recebidos):
    erros = 0
    for i in range(len(bits_enviados)):
        if bits_enviados[i] != bits_recebidos[i]:
            erros += 1
    return erros


def calcular_ber(bits_enviados, bits_recebidos):
    return contar_erros(bits_enviados, bits_recebidos) / len(bits_enviados)


def funcao_q(x):
    """Probabilidade de uma gaussiana padrão passar de x."""
    return 0.5 * math.erfc(x / math.sqrt(2))


def db_para_linear(valor_db):
    return 10 ** (valor_db / 10)


# ---------------------------------------------------------------- curvas teóricas

def teoria_antipodal(ebn0_db):
    """NRZ polar, Manchester, BPSK e QPSK (Gray): Pb = Q(raiz(2 Eb/N0))."""
    return funcao_q(math.sqrt(2 * db_para_linear(ebn0_db)))


def teoria_ami(ebn0_db):
    """
    AMI com limiar em metade da amplitude: Pb ~ 1,5 Q(raiz(Eb/N0)).
    (bit 0 erra se o ruído passar do limiar para cima OU para baixo,
     bit 1 erra só em um sentido -> média de 2Q e Q = 1,5Q)
    """
    return 1.5 * funcao_q(math.sqrt(db_para_linear(ebn0_db)))


def teoria_16qam(ebn0_db):
    """16-QAM com Gray (aproximação): Pb ~ 3/4 Q(raiz(4/5 Eb/N0))."""
    return 0.75 * funcao_q(math.sqrt(0.8 * db_para_linear(ebn0_db)))


# ---------------------------------------------------------------- Eb/N0 <-> SNR

def ebn0_para_snr(ebn0_db, bits_por_simbolo):
    """
    SNR por símbolo (Es/N0) a partir de Eb/N0.
    Cada símbolo carrega 'bits_por_simbolo' bits, então Es = Eb * bits_por_simbolo:
        SNR(dB) = Eb/N0(dB) + 10*log10(bits_por_simbolo)
    Ex.: 16-QAM (4 bits/símbolo): SNR = Eb/N0 + 6 dB
         Manchester (0,5 bit/símbolo): SNR = Eb/N0 - 3 dB
    """
    return ebn0_db + 10 * math.log10(bits_por_simbolo)
