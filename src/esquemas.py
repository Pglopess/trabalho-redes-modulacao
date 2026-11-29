"""
Catálogo dos esquemas de transmissão.

Todos seguem o mesmo formato, então o resto do programa trata qualquer
esquema da mesma forma: codificar -> canal -> decodificar.
"""

from src import codificacao_linha as linha
from src import modulacao as mod
from src import metricas

ESQUEMAS = {
    # ---------------- codificação de linha (banda base)
    "nrz": {
        "nome": "NRZ polar",
        "codificar": linha.nrz_codificar,
        "decodificar": linha.nrz_decodificar,
        "teoria": metricas.teoria_antipodal,
        "bits_por_simbolo": 1,
    },
    "manchester": {
        "nome": "Manchester",
        "codificar": linha.manchester_codificar,
        "decodificar": linha.manchester_decodificar,
        "teoria": metricas.teoria_antipodal,
        "bits_por_simbolo": 1,
    },
    "ami": {
        "nome": "AMI bipolar",
        "codificar": linha.ami_codificar,
        "decodificar": linha.ami_decodificar,
        "teoria": metricas.teoria_ami,
        "bits_por_simbolo": 1,
    },
    # ---------------- modulações digitais
    "bpsk": {
        "nome": "BPSK",
        "codificar": mod.bpsk_modular,
        "decodificar": mod.bpsk_demodular,
        "teoria": metricas.teoria_antipodal,
        "bits_por_simbolo": 1,
    },
    "qpsk": {
        "nome": "QPSK",
        "codificar": mod.qpsk_modular,
        "decodificar": mod.qpsk_demodular,
        "teoria": metricas.teoria_antipodal,
        "bits_por_simbolo": 2,
    },
    "16qam": {
        "nome": "16-QAM",
        "codificar": mod.qam16_modular,
        "decodificar": mod.qam16_demodular,
        "teoria": metricas.teoria_16qam,
        "bits_por_simbolo": 4,
    },
}
