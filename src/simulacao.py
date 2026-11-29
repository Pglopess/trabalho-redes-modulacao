"""
Simulação: monta a cadeia completa e mede a BER para cada valor de Eb/N0.
"""

import csv
import logging

import config
from src.canal import canal_awgn, canal_rajada
from src.esquemas import ESQUEMAS
from src.fonte import bits_aleatorios
from src.metricas import contar_erros, ebn0_para_snr


def transmitir(bits, nome_esquema, ebn0_db, tipo_canal="awgn"):
    """
    Passa os bits por toda a cadeia: codificação/modulação -> canal -> decisão.
    Devolve (bits recebidos, símbolos enviados, símbolos recebidos).
    """
    esquema = ESQUEMAS[nome_esquema]

    # Completa com zeros se a quantidade de bits não fechar um símbolo inteiro
    # (ex.: QPSK precisa de número par de bits).
    quantidade_original = len(bits)
    bits = list(bits)
    while len(bits) % esquema["bits_por_grupo"] != 0:
        bits.append(0)

    enviados = esquema["codificar"](bits)

    if tipo_canal == "awgn":
        recebidos = canal_awgn(enviados, len(bits), ebn0_db)
    elif tipo_canal == "rajada":
        recebidos = canal_rajada(enviados, len(bits), ebn0_db,
                                 config.RAJADA_P_BOM_PARA_RUIM,
                                 config.RAJADA_P_RUIM_PARA_BOM,
                                 config.RAJADA_PENALIDADE_DB)
    else:
        raise ValueError("Canal desconhecido: " + tipo_canal)

    bits_recebidos = esquema["decodificar"](recebidos)
    return bits_recebidos[:quantidade_original], enviados, recebidos


def simular_ponto(nome_esquema, ebn0_db, tipo_canal):
    """Simula blocos de bits aleatórios até ter erros suficientes para estimar a BER."""
    erros = 0
    total_bits = 0
    while total_bits < config.MAX_BITS:
        if erros >= config.MIN_ERROS and total_bits >= config.MIN_BITS:
            break
        bits = bits_aleatorios(config.BITS_POR_BLOCO)
        recebidos, _, _ = transmitir(bits, nome_esquema, ebn0_db, tipo_canal)
        erros += contar_erros(bits, recebidos)
        total_bits += len(bits)
    return erros, total_bits


def executar_experimento(nome_experimento):
    """Roda todos os esquemas de um experimento e salva os resultados em CSV."""
    experimento = config.EXPERIMENTOS[nome_experimento]
    tipo_canal = experimento["canal"]
    logging.info("=== Experimento '%s': %s ===", nome_experimento, experimento["titulo"])

    linhas = []
    for nome_esquema in experimento["esquemas"]:
        teoria = ESQUEMAS[nome_esquema]["teoria"]
        bits_por_simbolo = ESQUEMAS[nome_esquema]["bits_por_simbolo"]
        for ebn0_db in config.EBN0_DB:
            erros, total_bits = simular_ponto(nome_esquema, ebn0_db, tipo_canal)
            ber = erros / total_bits
            ber_teorica = teoria(ebn0_db)
            snr_db = ebn0_para_snr(ebn0_db, bits_por_simbolo)
            logging.info("%-10s | canal=%-6s | Eb/N0=%2d dB | SNR=%5.1f dB | bits=%7d | "
                         "erros=%5d | BER=%.3e | teórica AWGN=%.3e",
                         nome_esquema, tipo_canal, ebn0_db, snr_db, total_bits, erros,
                         ber, ber_teorica)
            linhas.append({
                "experimento": nome_experimento,
                "esquema": nome_esquema,
                "canal": tipo_canal,
                "ebn0_db": ebn0_db,
                "snr_db": round(snr_db, 2),
                "bits": total_bits,
                "erros": erros,
                "ber_simulada": ber,
                "ber_teorica_awgn": ber_teorica,
            })

    config.PASTA_CSV.mkdir(parents=True, exist_ok=True)
    caminho = config.PASTA_CSV / ("ber_" + nome_experimento + ".csv")
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0].keys()))
        escritor.writeheader()
        escritor.writerows(linhas)
    logging.info("Resultados salvos em %s", caminho)
    return caminho
