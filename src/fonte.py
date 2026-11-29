"""
Fonte de informação: converte texto ASCII em bits e bits de volta em texto.
"""

import random


def texto_para_bits(texto):
    """Converte cada caractere em 8 bits (código ASCII)."""
    bits = []
    for caractere in texto:
        codigo = ord(caractere)
        if codigo > 127:            # caractere fora da tabela ASCII (ex.: acento)
            codigo = ord("?")
        for digito in format(codigo, "08b"):   # ex.: 'A' = 65 -> "01000001"
            bits.append(int(digito))
    return bits


def bits_para_texto(bits):
    """Junta os bits de 8 em 8 e converte cada grupo em um caractere."""
    texto = ""
    quantidade_bytes = len(bits) // 8
    for i in range(quantidade_bytes):
        grupo = bits[i * 8:(i + 1) * 8]
        binario = ""
        for b in grupo:
            binario += str(b)
        valor = int(binario, 2)
        if 32 <= valor <= 126:      # caractere imprimível
            texto += chr(valor)
        else:                       # erro gerou um caractere de controle
            texto += "?"
    return texto


def bits_aleatorios(quantidade):
    """Gera uma lista de bits 0/1 aleatórios (usada nas curvas de BER)."""
    bits = []
    for _ in range(quantidade):
        bits.append(random.randint(0, 1))
    return bits
