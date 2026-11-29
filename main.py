"""
Programa principal.

Uso:
    python main.py demo                       # transmite a mensagem ASCII em todos os esquemas
    python main.py demo --ebn0 4 --canal rajada --mensagem "Ola mundo"
    python main.py ber                        # roda todos os experimentos de BER
    python main.py ber --experimento linha    # roda só um experimento
    python main.py graficos                   # gera os gráficos a partir dos CSV
    python main.py tudo                       # ber + graficos + demo
"""

import argparse
import logging
import random
from datetime import datetime

import config
from src import graficos
from src.esquemas import ESQUEMAS
from src.fonte import texto_para_bits, bits_para_texto
from src.metricas import contar_erros, ebn0_para_snr
from src.simulacao import executar_experimento, transmitir


def configurar_log():
    """Mostra as mensagens no terminal e grava uma cópia em results/logs/."""
    config.PASTA_LOGS.mkdir(parents=True, exist_ok=True)
    nome = "execucao_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(message)s",
        datefmt="%H:%M:%S",
        handlers=[
            logging.FileHandler(config.PASTA_LOGS / nome, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def formatar_simbolos(simbolos):
    """Transforma uma lista de símbolos em texto: reais como +1.00, complexos como +0.71-0.71j."""
    partes = []
    for s in simbolos:
        if isinstance(s, complex):
            partes.append("%+.2f%+.2fj" % (s.real, s.imag))
        else:
            partes.append("%+.2f" % s)
    return " ".join(partes)


def rodar_demo(mensagem, ebn0_db, tipo_canal):
    bits = texto_para_bits(mensagem)
    logging.info("=== Demonstração | canal=%s | Eb/N0=%s dB ===", tipo_canal, ebn0_db)
    logging.info("Mensagem original : %s", mensagem)
    logging.info("Bits (primeiros 32): %s ... (%d bits)",
                 "".join(str(b) for b in bits[:32]), len(bits))
    logging.info("Etapas de cada esquema para o 1º caractere '%s':", mensagem[0])

    resumo = []
    for nome_esquema in ESQUEMAS:
        esquema = ESQUEMAS[nome_esquema]
        recebidos, enviados, sinal_recebido = transmitir(bits, nome_esquema, ebn0_db, tipo_canal)
        erros = contar_erros(bits, recebidos)

        # Quantos símbolos correspondem aos 8 bits do primeiro caractere.
        n_simbolos = int(8 / esquema["bits_por_simbolo"])
        snr_db = ebn0_para_snr(ebn0_db, esquema["bits_por_simbolo"])

        logging.info("--- %s (%s bit(s)/símbolo, SNR = %.1f dB) ---",
                     esquema["nome"], esquema["bits_por_simbolo"], snr_db)
        logging.info("   bits enviados  : %s", " ".join(str(b) for b in bits[:8]))
        logging.info("   sinal enviado  : %s", formatar_simbolos(enviados[:n_simbolos]))
        logging.info("   sinal recebido : %s", formatar_simbolos(sinal_recebido[:n_simbolos]))
        logging.info("   bits decididos : %s", " ".join(str(b) for b in recebidos[:8]))
        resumo.append((esquema["nome"], erros, erros / len(bits), bits_para_texto(recebidos)))

    logging.info("Resumo da mensagem completa:")
    for nome, erros, ber, texto in resumo:
        logging.info("%-12s | erros=%4d | BER=%.4f | recebido: %s", nome, erros, ber, texto)


def rodar_ber(nome_experimento):
    if nome_experimento == "todos":
        for nome in config.EXPERIMENTOS:
            executar_experimento(nome)
    else:
        executar_experimento(nome_experimento)


def rodar_graficos():
    for nome in config.EXPERIMENTOS:
        graficos.grafico_ber(nome, eixo_x="ebn0")
        graficos.grafico_ber(nome, eixo_x="snr")
    graficos.grafico_formas_de_onda()
    graficos.grafico_constelacoes()
    graficos.grafico_posicao_erros()


def main():
    parser = argparse.ArgumentParser(description="Simulador de transmissão digital com ruído")
    parser.add_argument("comando", choices=["demo", "ber", "graficos", "tudo"])
    parser.add_argument("--mensagem", default=config.MENSAGEM_PADRAO,
                        help="texto ASCII a transmitir na demo")
    parser.add_argument("--ebn0", type=float, default=5,
                        help="Eb/N0 em dB usado na demo (padrão: 5)")
    parser.add_argument("--canal", choices=["awgn", "rajada"], default="awgn",
                        help="tipo de canal na demo (padrão: awgn)")
    parser.add_argument("--experimento", default="todos",
                        choices=["todos"] + list(config.EXPERIMENTOS.keys()),
                        help="qual experimento de BER rodar (padrão: todos)")
    argumentos = parser.parse_args()

    configurar_log()
    random.seed(config.SEED)

    if argumentos.comando == "demo":
        rodar_demo(argumentos.mensagem, argumentos.ebn0, argumentos.canal)
    elif argumentos.comando == "ber":
        rodar_ber(argumentos.experimento)
    elif argumentos.comando == "graficos":
        rodar_graficos()
    elif argumentos.comando == "tudo":
        rodar_ber("todos")
        rodar_graficos()
        rodar_demo(argumentos.mensagem, argumentos.ebn0, "awgn")
        rodar_demo(argumentos.mensagem, argumentos.ebn0, "rajada")


if __name__ == "__main__":
    main()
