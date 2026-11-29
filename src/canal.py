"""
Modelos de canal: AWGN e ruído em rajada (Gilbert-Elliott).

A potência do ruído é calculada a partir do Eb/N0 desejado:
    Eb = energia total do sinal transmitido / número de bits de informação
    N0 = Eb / (Eb/N0)
    desvio padrão do ruído por dimensão: sigma = raiz(N0 / 2)

Como Eb é medido no próprio sinal, a comparação é justa entre esquemas que usam
1, 2 ou 4 bits por símbolo, ou 2 símbolos por bit (Manchester).
"""

import math
import random


def calcular_sigma(simbolos, quantidade_bits, ebn0_db):
    energia_total = 0.0
    for s in simbolos:
        energia_total += abs(s) ** 2
    eb = energia_total / quantidade_bits
    ebn0_linear = 10 ** (ebn0_db / 10)
    n0 = eb / ebn0_linear
    return math.sqrt(n0 / 2)


def _somar_ruido(simbolo, sigma):
    """Sinal complexo recebe ruído em I e em Q; sinal real só em uma dimensão."""
    if isinstance(simbolo, complex):
        ruido = complex(random.gauss(0, sigma), random.gauss(0, sigma))
    else:
        ruido = random.gauss(0, sigma)
    return simbolo + ruido


def canal_awgn(simbolos, quantidade_bits, ebn0_db):
    """Ruído branco gaussiano aditivo com a mesma potência em todos os símbolos."""
    sigma = calcular_sigma(simbolos, quantidade_bits, ebn0_db)
    recebido = []
    for s in simbolos:
        recebido.append(_somar_ruido(s, sigma))
    return recebido


def canal_rajada(simbolos, quantidade_bits, ebn0_db,
                 p_bom_para_ruim, p_ruim_para_bom, penalidade_db):
    """
    Modelo de Gilbert-Elliott com dois estados:
      - "bom":  ruído correspondente ao Eb/N0 informado
      - "ruim": ruído penalidade_db mais forte (a rajada)
    A cada símbolo, o canal pode trocar de estado com as probabilidades dadas.
    """
    sigma_bom = calcular_sigma(simbolos, quantidade_bits, ebn0_db)
    sigma_ruim = sigma_bom * 10 ** (penalidade_db / 20)

    estado = "bom"
    recebido = []
    for s in simbolos:
        sorteio = random.random()
        if estado == "bom" and sorteio < p_bom_para_ruim:
            estado = "ruim"
        elif estado == "ruim" and sorteio < p_ruim_para_bom:
            estado = "bom"

        if estado == "bom":
            recebido.append(_somar_ruido(s, sigma_bom))
        else:
            recebido.append(_somar_ruido(s, sigma_ruim))
    return recebido
