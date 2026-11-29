"""
Gráficos: curvas de BER x Eb/N0 e x SNR, formas de onda, constelações e posição dos erros.
"""

import csv
import logging

import matplotlib
matplotlib.use("Agg")      # salva em arquivo sem precisar abrir janela
import matplotlib.pyplot as plt

import config
from src.esquemas import ESQUEMAS
from src.fonte import bits_aleatorios
from src import codificacao_linha as linha
from src.metricas import ebn0_para_snr
from src.simulacao import transmitir

CORES = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd"]


def _salvar(figura, nome_arquivo):
    config.PASTA_FIGURAS.mkdir(parents=True, exist_ok=True)
    figura.tight_layout()
    caminho = config.PASTA_FIGURAS / nome_arquivo
    figura.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(figura)
    logging.info("Figura salva em %s", caminho)


def _ler_csv(caminho):
    """Agrupa as linhas do CSV por esquema: {esquema: [(ebn0, ber), ...]}."""
    dados = {}
    with open(caminho, encoding="utf-8") as arquivo:
        for linha_csv in csv.DictReader(arquivo):
            esquema = linha_csv["esquema"]
            if esquema not in dados:
                dados[esquema] = []
            dados[esquema].append((float(linha_csv["ebn0_db"]), float(linha_csv["ber_simulada"])))
    return dados


def grafico_ber(nome_experimento, eixo_x="ebn0"):
    """
    Pontos = simulação | linha tracejada = teoria em AWGN.
    eixo_x = "ebn0": eixo horizontal em Eb/N0 (comparação justa entre esquemas)
    eixo_x = "snr" : eixo horizontal em SNR por símbolo (Es/N0), como pede o enunciado
    """
    experimento = config.EXPERIMENTOS[nome_experimento]
    dados = _ler_csv(config.PASTA_CSV / ("ber_" + nome_experimento + ".csv"))

    # Eixo fino para desenhar a curva teórica lisa (0 a 12 dB, passo 0,25).
    eixo_fino = []
    for i in range(49):
        eixo_fino.append(i * 0.25)

    figura, eixo = plt.subplots(figsize=(8, 5.5))
    for indice, nome_esquema in enumerate(experimento["esquemas"]):
        cor = CORES[indice % len(CORES)]
        nome = ESQUEMAS[nome_esquema]["nome"]
        bits_por_simbolo = ESQUEMAS[nome_esquema]["bits_por_simbolo"]

        # Para o eixo em SNR, cada esquema é deslocado de 10*log10(bits por símbolo).
        if eixo_x == "snr":
            deslocamento = ebn0_para_snr(0, bits_por_simbolo)
        else:
            deslocamento = 0

        # Pontos com BER = 0 não aparecem em escala logarítmica: são descartados.
        x_sim = []
        y_sim = []
        for ebn0, ber in dados[nome_esquema]:
            if ber > 0:
                x_sim.append(ebn0 + deslocamento)
                y_sim.append(ber)
        eixo.semilogy(x_sim, y_sim, "o-", color=cor, label=nome + " (simulado)")

        teoria = ESQUEMAS[nome_esquema]["teoria"]
        x_teo = []
        y_teo = []
        for ebn0 in eixo_fino:
            x_teo.append(ebn0 + deslocamento)
            y_teo.append(teoria(ebn0))
        eixo.semilogy(x_teo, y_teo, "--", color=cor, alpha=0.6,
                      label=nome + " (teórico AWGN)")

    if eixo_x == "snr":
        eixo.set_title(experimento["titulo"] + " (eixo em SNR)")
        eixo.set_xlabel("SNR por símbolo, Es/N0 (dB)")
        nome_arquivo = "ber_" + nome_experimento + "_snr.png"
    else:
        eixo.set_title(experimento["titulo"])
        eixo.set_xlabel("Eb/N0 (dB)")
        nome_arquivo = "ber_" + nome_experimento + ".png"

    eixo.set_ylabel("BER")
    eixo.set_ylim(1e-6, 1)
    eixo.grid(True, which="both", alpha=0.3)
    eixo.legend(fontsize=8)
    _salvar(figura, nome_arquivo)


def _degraus(simbolos, duracao):
    """Monta os pontos (x, y) de um sinal em degraus para desenhar a forma de onda."""
    x = []
    y = []
    tempo = 0.0
    for s in simbolos:
        x.append(tempo)
        y.append(s)
        tempo += duracao
        x.append(tempo)
        y.append(s)
    return x, y


def grafico_formas_de_onda(bits=None):
    """Mostra como a mesma sequência de bits fica em NRZ, Manchester e AMI."""
    if bits is None:
        bits = [1, 0, 1, 1, 0, 0, 1, 0]

    sinais = [
        ("NRZ polar", linha.nrz_codificar(bits), 1.0),
        ("Manchester", linha.manchester_codificar(bits), 0.5),   # 2 símbolos por bit
        ("AMI bipolar", linha.ami_codificar(bits), 1.0),
    ]

    figura, eixos = plt.subplots(3, 1, figsize=(9, 6), sharex=True)
    for indice in range(3):
        titulo, simbolos, duracao = sinais[indice]
        x, y = _degraus(simbolos, duracao)
        eixos[indice].plot(x, y, color=CORES[indice], linewidth=2)
        eixos[indice].set_ylabel(titulo)
        eixos[indice].set_ylim(-1.5, 1.5)
        eixos[indice].grid(True, alpha=0.3)
        for posicao in range(len(bits) + 1):
            eixos[indice].axvline(posicao, color="gray", linewidth=0.5, linestyle=":")

    for posicao in range(len(bits)):
        eixos[0].text(posicao + 0.5, 1.2, str(bits[posicao]), ha="center", fontweight="bold")
    eixos[2].set_xlabel("Tempo (em períodos de bit)")
    figura.suptitle("Codificação de linha da sequência " + "".join(str(b) for b in bits))
    _salvar(figura, "formas_de_onda.png")


def grafico_constelacoes(ebn0_db=10, quantidade_bits=4000):
    """Símbolos recebidos (com ruído) sobre os pontos ideais de cada modulação."""
    figura, eixos = plt.subplots(1, 3, figsize=(14, 5))
    for indice, nome_esquema in enumerate(["bpsk", "qpsk", "16qam"]):
        bits = bits_aleatorios(quantidade_bits)
        _, enviados, recebidos = transmitir(bits, nome_esquema, ebn0_db, "awgn")

        x_rec = []
        y_rec = []
        for r in recebidos:
            x_rec.append(r.real)
            y_rec.append(r.imag)
        x_ideal = []
        y_ideal = []
        for s in set(enviados):
            x_ideal.append(s.real)
            y_ideal.append(s.imag)

        eixo = eixos[indice]
        eixo.scatter(x_rec, y_rec, s=3, alpha=0.3, color=CORES[indice])
        eixo.scatter(x_ideal, y_ideal, s=60, color="black", marker="x")
        eixo.set_title(ESQUEMAS[nome_esquema]["nome"] + " - Eb/N0 = " + str(ebn0_db) + " dB")
        eixo.set_xlabel("Em fase (I)")
        eixo.set_ylabel("Quadratura (Q)")
        eixo.set_xlim(-1.8, 1.8)
        eixo.set_ylim(-1.8, 1.8)
        eixo.set_aspect("equal")
        eixo.grid(True, alpha=0.3)
    _salvar(figura, "constelacoes.png")


def grafico_posicao_erros(ebn0_db=8, quantidade_bits=20000):
    """Compara onde os erros acontecem: espalhados (AWGN) ou agrupados (rajada)."""
    figura, eixos = plt.subplots(2, 1, figsize=(10, 4), sharex=True)
    bits = bits_aleatorios(quantidade_bits)
    for indice, tipo_canal in enumerate(["awgn", "rajada"]):
        recebidos, _, _ = transmitir(bits, "bpsk", ebn0_db, tipo_canal)
        posicoes = []
        for i in range(len(bits)):
            if bits[i] != recebidos[i]:
                posicoes.append(i)
        eixos[indice].vlines(posicoes, 0, 1, color=CORES[indice], linewidth=0.8)
        eixos[indice].set_yticks([])
        eixos[indice].set_ylabel(tipo_canal.upper())
        eixos[indice].set_title(str(len(posicoes)) + " erros", fontsize=9, loc="right")
    eixos[1].set_xlabel("Posição do bit")
    figura.suptitle("Posição dos erros - BPSK, Eb/N0 = " + str(ebn0_db) + " dB")
    _salvar(figura, "posicao_erros.png")
