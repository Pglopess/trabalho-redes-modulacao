"""
Testes básicos. Rodar na raiz do projeto com:  python -m pytest
"""

import random

from src.canal import canal_awgn, calcular_sigma
from src.esquemas import ESQUEMAS
from src.fonte import texto_para_bits, bits_para_texto, bits_aleatorios
from src.metricas import contar_erros, teoria_antipodal
from src.simulacao import transmitir


def test_texto_ida_e_volta():
    texto = "Redes 2026!"
    assert bits_para_texto(texto_para_bits(texto)) == texto


def test_letra_a_em_bits():
    assert texto_para_bits("A") == [0, 1, 0, 0, 0, 0, 0, 1]


def test_todos_esquemas_sem_ruido_nao_erram():
    """Sem ruído, decodificar(codificar(bits)) precisa devolver os mesmos bits."""
    bits = bits_aleatorios(400)
    for nome, esquema in ESQUEMAS.items():
        recebidos = esquema["decodificar"](esquema["codificar"](bits))
        assert recebidos == bits, nome


def test_ruido_muito_baixo_nao_erra():
    bits = bits_aleatorios(2000)
    for nome in ESQUEMAS:
        recebidos, _, _ = transmitir(bits, nome, ebn0_db=40)
        assert contar_erros(bits, recebidos) == 0, nome


def test_sigma_bpsk():
    """BPSK com Eb = 1 e Eb/N0 = 0 dB -> N0 = 1 -> sigma = raiz(0,5)."""
    sigma = calcular_sigma([1.0, -1.0, 1.0, -1.0], 4, 0)
    assert abs(sigma - 0.5 ** 0.5) < 1e-12


def test_bpsk_bate_com_teoria():
    random.seed(1)
    bits = bits_aleatorios(100_000)
    recebidos, _, _ = transmitir(bits, "bpsk", ebn0_db=4)
    ber = contar_erros(bits, recebidos) / len(bits)
    teoria = teoria_antipodal(4)          # ~1,25e-2
    assert abs(ber - teoria) / teoria < 0.1


def test_ami_alterna_polaridade():
    assert ESQUEMAS["ami"]["codificar"]([1, 0, 1, 1]) == [1.0, 0.0, -1.0, 1.0]


def test_qpsk_completa_bits_impares():
    bits = [1, 0, 1]
    recebidos, _, _ = transmitir(bits, "qpsk", ebn0_db=40)
    assert recebidos == bits


def test_bits_por_simbolo_coerente():
    """Quantidade de símbolos gerados = bits / bits_por_simbolo, em todos os esquemas."""
    bits = bits_aleatorios(400)
    for nome, esquema in ESQUEMAS.items():
        simbolos = esquema["codificar"](bits)
        assert len(simbolos) * esquema["bits_por_simbolo"] == len(bits), nome


def test_conversao_snr():
    from src.metricas import ebn0_para_snr
    assert ebn0_para_snr(10, 1) == 10
    assert abs(ebn0_para_snr(10, 4) - 16.02) < 0.01      # 16-QAM: +6 dB
    assert abs(ebn0_para_snr(10, 0.5) - 6.99) < 0.01     # Manchester: -3 dB
