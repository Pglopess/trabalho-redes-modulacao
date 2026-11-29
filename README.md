# Simulador de Transmissão Digital com Ruído

Trabalho de Redes de Computadores: implementação e avaliação de um sistema de comunicação digital completo, da mensagem ASCII até a recuperação do texto no receptor, medindo a **taxa de erro de bits (BER)** em função da relação sinal-ruído.

O código usa apenas Python puro (listas e laços) e o `matplotlib` para os gráficos. A ideia é que cada etapa possa ser lida e explicada linha por linha.

## Vídeo

Link do vídeo de demonstração: _(https://www.youtube.com/watch?v=dCOrgHMtZSo)_

---

## 1. Fluxo do sistema

```
texto ASCII ─► bits ─► codificação de linha ou modulação ─► canal (AWGN | rajada)
                                                                  │
texto recebido ◄─ bits ◄─ decodificação / demodulação (decisão) ◄─┘
                   │
                   └─► compara com os bits originais ─► BER ─► CSV + log ─► gráficos
```

Dois experimentos principais:

| Experimento | Esquemas | Canal | Pergunta que responde |
|---|---|---|---|
| `linha` | NRZ polar, Manchester, AMI bipolar | AWGN | Como a codificação de linha (banda base) afeta a BER? |
| `modulacao` | BPSK, QPSK, 16-QAM | AWGN | Qual o custo em BER de colocar mais bits por símbolo? |
| `rajada` | BPSK, QPSK, 16-QAM | Rajada (Gilbert-Elliott) | O que muda quando o ruído não é uniforme no tempo? |

> **Por que separar codificação de linha e modulação?** NRZ, Manchester e AMI são técnicas de **banda base** (níveis de tensão no fio). BPSK, QPSK e QAM são técnicas de **banda passante** (fase/amplitude de uma portadora). A AMI tem 3 níveis e não se encaixa direto num BPSK. Por isso cada família é avaliada no seu próprio domínio.

---

## 2. Instalação

Requer Python 3.8 ou superior.

```bash
git clone <url-do-repositorio>
cd trabalho-redes-modulacao
python -m venv .venv
# Linux/Mac:  source .venv/bin/activate
# Windows:    .venv\Scripts\activate
pip install -r requirements.txt
```

---

## 3. Como usar

```bash
python main.py tudo        # roda as curvas de BER, gera os gráficos e faz a demonstração (30 s a 2 min)
```

Comandos individuais:

```bash
# Demonstração: transmite uma mensagem em todos os esquemas, mostra o sinal
# enviado/recebido do 1º caractere e o texto recebido no final
python main.py demo
python main.py demo --mensagem "Ola professor" --ebn0 3
python main.py demo --canal rajada --ebn0 8

# Curvas de BER (salvas em results/csv/)
python main.py ber                         # todos os experimentos
python main.py ber --experimento linha     # só um: linha | modulacao | rajada

# Gráficos a partir dos CSV já gerados (salvos em results/figuras/)
python main.py graficos

# Testes automáticos
python -m pytest
```

| Opção | Padrão | Descrição |
|---|---|---|
| `--mensagem` | frase de exemplo | texto ASCII (sem acentos; acentos viram `?`) |
| `--ebn0` | `5` | Eb/N0 em dB usado na demo |
| `--canal` | `awgn` | `awgn` ou `rajada` (só na demo) |
| `--experimento` | `todos` | qual curva de BER calcular |

Os demais parâmetros (faixa de Eb/N0, quantidade de bits, parâmetros da rajada, semente aleatória) ficam em **`config.py`**.

---

## 4. Estrutura do projeto

```
trabalho-redes-modulacao/
├── main.py                  # linha de comando: demo | ber | graficos | tudo
├── config.py                # todos os parâmetros da simulação
├── src/
│   ├── fonte.py             # texto <-> bits, bits aleatórios
│   ├── codificacao_linha.py # NRZ, Manchester, AMI (codificar/decodificar)
│   ├── modulacao.py         # BPSK, QPSK, 16-QAM (modular/demodular)
│   ├── canal.py             # AWGN e rajada (Gilbert-Elliott)
│   ├── metricas.py          # contagem de erros, BER, curvas teóricas
│   ├── esquemas.py          # catálogo: liga cada esquema às suas funções
│   ├── simulacao.py         # cadeia completa e laço de BER x Eb/N0
│   └── graficos.py          # todas as figuras
├── tests/test_sistema.py    # testes automáticos
└── results/
    ├── logs/                # um arquivo .log por execução
    ├── csv/                 # ber_linha.csv, ber_modulacao.csv, ber_rajada.csv
    └── figuras/             # gráficos .png
```

Todo esquema em `esquemas.py` tem o mesmo formato (`codificar`, `decodificar`, `teoria`, `bits_por_simbolo`). Para adicionar um novo, por exemplo 8-PSK, basta escrever as duas funções e acrescentar uma entrada no dicionário: o resto do programa já o trata.

---

## 5. Como cada etapa funciona

### 5.1 Fonte (`fonte.py`)
Cada caractere vira seu código ASCII em 8 bits. Exemplo: `'A' = 65 = 01000001`. Na volta, os bits são agrupados de 8 em 8. Se um erro gerar um caractere não imprimível, ele aparece como `?`.

### 5.2 Codificação de linha (`codificacao_linha.py`)

| Esquema | Regra | Símbolos/bit | Decisão no receptor |
|---|---|---|---|
| NRZ polar | 1 → +1, 0 → −1 | 1 | sinal > 0 → 1 |
| Manchester (IEEE 802.3) | 1 → [−1, +1], 0 → [+1, −1] | 2 | segunda metade > primeira → 1 |
| AMI bipolar | 0 → 0, 1 → alterna +1/−1 | 1 | \|sinal\| > 0,5 → 1 |

![Formas de onda](results/figuras/formas_de_onda.png)

### 5.3 Modulação (`modulacao.py`)
Os símbolos são números complexos: parte real = componente em fase (I), parte imaginária = quadratura (Q). As três constelações são normalizadas para energia média 1 e usam **mapeamento Gray** (símbolos vizinhos diferem em 1 bit só, então um erro de símbolo costuma custar 1 bit).

| Modulação | Bits/símbolo | Mapeamento |
|---|---|---|
| BPSK | 1 | 1 → +1, 0 → −1 |
| QPSK | 2 | 1º bit = sinal de I, 2º bit = sinal de Q |
| 16-QAM | 4 | 2 bits → nível de I, 2 bits → nível de Q (níveis −3, −1, +1, +3 em Gray) |

![Constelações](results/figuras/constelacoes.png)

### 5.4 Canal (`canal.py`)

**Eb/N0 em vez de SNR por símbolo.** Comparar modulações com SNR por símbolo seria injusto: um símbolo de 16-QAM carrega 4 bits e um de BPSK carrega 1. Por isso o eixo dos gráficos é **Eb/N0** (energia por bit de informação / densidade de ruído). O ruído é calculado a partir do próprio sinal:

```
Eb    = energia total transmitida / número de bits de informação
N0    = Eb / (Eb/N0)
sigma = raiz(N0 / 2)        (desvio padrão do ruído em cada dimensão)
```

Para converter em SNR por símbolo (Es/N0): `SNR(dB) = Eb/N0(dB) + 10·log10(bits por símbolo)`, função `ebn0_para_snr` em `metricas.py`.

| Esquema | Bits por símbolo | SNR em relação ao Eb/N0 |
|---|---|---|
| Manchester | 0,5 (2 símbolos por bit) | −3 dB |
| NRZ, AMI, BPSK | 1 | igual |
| QPSK | 2 | +3 dB |
| 16-QAM | 4 | +6 dB |

Como o enunciado pede BER × SNR, o programa gera as duas versões de cada curva: `ber_<experimento>.png` (eixo em Eb/N0) e `ber_<experimento>_snr.png` (eixo em SNR). A SNR também aparece no log, no CSV (coluna `snr_db`) e na demonstração.

**AWGN:** soma ruído gaussiano com o mesmo `sigma` em todos os símbolos.

**Rajada (Gilbert-Elliott):** o canal alterna entre dois estados.
- **Bom:** ruído correspondente ao Eb/N0 informado.
- **Ruim:** ruído 10 dB mais forte.
- A cada símbolo, a chance de entrar na rajada é 0,2% e a de sair é 5%, o que dá rajadas de ~20 símbolos em média e ~4% do tempo no estado ruim.

Nos gráficos de rajada, o Eb/N0 (e a SNR) do eixo se referem ao **estado bom**.

### 5.5 Simulação e BER (`simulacao.py`, `metricas.py`)
A mensagem ASCII tem poucas centenas de bits, o que não basta para medir BER de 10⁻⁵. Por isso as curvas usam **bits aleatórios**. Para cada valor de Eb/N0, o programa simula blocos de 10 000 bits até ter **pelo menos 100 erros e 200 000 bits**, parando em no máximo 1 000 000. Pontos com zero erros não aparecem no gráfico (escala log).

Cada curva simulada é desenhada junto da **curva teórica** (tracejada), que serve de validação:

| Esquema | BER teórica em AWGN |
|---|---|
| NRZ, Manchester, BPSK, QPSK | Q(√(2·Eb/N0)) |
| AMI (limiar em A/2) | ≈ 1,5·Q(√(Eb/N0)) |
| 16-QAM (Gray) | ≈ ¾·Q(√(0,8·Eb/N0)) |

---

## 6. Resultados e interpretação

### 6.1 Codificação de linha em AWGN
![BER codificação de linha](results/figuras/ber_linha.png)

- **NRZ e Manchester têm a mesma BER.** No Manchester, a energia do bit fica dividida nas duas metades, e o receptor compara as duas: o resultado é equivalente a um sinal antipodal com a mesma Eb. O ganho do Manchester não está na BER: é a **transição garantida no meio de cada bit**, que permite recuperar o relógio e elimina componente DC. O custo é **o dobro de banda**.
- **AMI fica ~3 dB pior** (precisa do dobro de Eb/N0 para a mesma BER). Os níveis +1 e 0 estão a uma distância de 1, e não de 2 como no NRZ. Além disso, o bit 0 pode errar para os dois lados. Em troca, a AMI não tem componente DC e permite **detectar** erros (dois pulsos seguidos com a mesma polaridade são uma violação).

![BER codificação de linha em SNR](results/figuras/ber_linha_snr.png)

- **Em SNR por símbolo, o Manchester parece 3 dB melhor que o NRZ, mas não é.** Cada símbolo Manchester é só metade de um bit: para a mesma SNR por símbolo, ele gasta o dobro de energia por bit. Esse gráfico mostra por que comparar esquemas pela SNR por símbolo engana, e por que a análise principal usa Eb/N0.

### 6.2 Modulações em AWGN
![BER modulações](results/figuras/ber_modulacao.png)

- **BPSK e QPSK têm a mesma BER por bit.** O QPSK é dois BPSK independentes, um em I e outro em Q. Ele transmite **o dobro de bits na mesma banda** sem perder desempenho, por isso é tão usado.
- **16-QAM precisa de ~4 dB a mais** para chegar na mesma BER (por exemplo, BER = 10⁻³ em ~10,5 dB contra ~6,8 dB do BPSK). Em troca, leva 4 bits por símbolo: **eficiência espectral 4× maior que a do BPSK**. É o compromisso clássico entre eficiência de potência e eficiência de banda.

| Modulação | Bits/símbolo (eficiência espectral ideal, bit/s/Hz) | Eb/N0 para BER ≈ 10⁻³ |
|---|---|---|
| BPSK | 1 | ~6,8 dB |
| QPSK | 2 | ~6,8 dB |
| 16-QAM | 4 | ~10,5 dB |

- Os pontos simulados coincidem com as curvas teóricas em todos os casos. A pequena diferença em BER muito baixa (~10⁻⁶) vem de existirem só poucos erros contados naqueles pontos.

![BER modulações em SNR](results/figuras/ber_modulacao_snr.png)

- **No eixo de SNR, as curvas se separam:** o QPSK fica 3 dB à direita do BPSK e o 16-QAM, 6 dB além do que mostrava o gráfico em Eb/N0. Para manter a mesma BER com mais bits por símbolo, cada símbolo precisa de mais potência. Ler os dois gráficos juntos mostra o compromisso: em Eb/N0, o QPSK não perde nada para o BPSK; em SNR, ele precisa de símbolos com o dobro de energia, porque cada um carrega o dobro de bits.

### 6.3 Ruído em rajada
![BER rajada](results/figuras/ber_rajada.png)

- Em AWGN a BER cai rápido com Eb/N0. Com rajadas, a curva **achata**: em 12 dB, o BPSK fica em ~1,5·10⁻³ contra ~10⁻⁸ em AWGN. Aumentar a potência quase não ajuda, porque os erros são dominados pelos intervalos em que o canal está ruim.
- O gráfico abaixo mostra a diferença na distribuição dos erros: em AWGN eles são raros e isolados, na rajada aparecem em grupos.

![Posição dos erros](results/figuras/posicao_erros.png)

- **Consequência prática:** códigos corretores simples (Hamming, por exemplo) corrigem 1 erro por bloco. Com erros agrupados, um bloco recebe vários erros de uma vez e o código falha. É por isso que sistemas reais usam **entrelaçamento (interleaving)**, que espalha os bits de cada bloco no tempo e transforma uma rajada em erros isolados.

### 6.4 Demonstração com mensagem ASCII (`python main.py demo`: Eb/N0 = 5 dB, AWGN)

A demonstração mostra cada etapa da cadeia para o 1º caractere da mensagem ('R' = 01010010): os bits, o sinal codificado/modulado, o sinal depois do ruído e os bits decididos pelo receptor. Depois mostra o resultado para a mensagem inteira.

```
Etapas de cada esquema para o 1º caractere 'R':
--- NRZ polar (1 bit(s)/símbolo, SNR = 5.0 dB) ---
   bits enviados  : 0 1 0 1 0 0 1 0
   sinal enviado  : -1.00 +1.00 -1.00 +1.00 -1.00 -1.00 +1.00 -1.00
   sinal recebido : -1.06 +0.93 -1.04 +1.28 -1.05 -1.60 +1.13 -1.11
   bits decididos : 0 1 0 1 0 0 1 0
--- Manchester (0.5 bit(s)/símbolo, SNR = 2.0 dB) ---
   bits enviados  : 0 1 0 1 0 0 1 0
   sinal enviado  : +1.00 -1.00 -1.00 +1.00 +1.00 -1.00 -1.00 +1.00 +1.00 -1.00 +1.00 -1.00 -1.00 +1.00 +1.00 -1.00
   sinal recebido : +0.58 -0.99 -1.03 +0.95 +1.01 -1.96 -0.54 +1.37 +1.64 +0.27 +0.82 -1.02 -0.99 +2.09 +0.03 -0.73
   bits decididos : 0 1 0 1 0 0 1 0
(...)
--- 16-QAM (4 bit(s)/símbolo, SNR = 11.0 dB) ---
   bits enviados  : 0 1 0 1 0 0 1 0
   sinal enviado  : -0.32-0.32j -0.95+0.95j
   sinal recebido : -0.66-0.57j -0.82+0.92j
   bits decididos : 0 0 0 1 0 0 1 0
Resumo da mensagem completa:
NRZ polar    | erros=   0 | BER=0.0000 | recebido: Redes de Computadores: transmissao digital com ruido!
Manchester   | erros=   1 | BER=0.0024 | recebido: Redes de Computadopes: transmissao digital com ruido!
AMI bipolar  | erros=  22 | BER=0.0519 | recebido: Redes de com?5tadorus:*tr?nqii3s?o?digqpal so-!ru?d?!
BPSK         | erros=   4 | BER=0.0094 | recebido: Rades de Compuuadoras: transmissao digital com rukdo!
QPSK         | erros=   3 | BER=0.0071 | recebido: Redes de Computadores: transmissao digital #?m0ruido!
16-QAM       | erros=  17 | BER=0.0401 | recebido: ?%ees te ?omputa`orms: traf3eiws!o $ioitah com rUido#
```

No 16-QAM dá para ver um erro acontecendo: o primeiro símbolo foi enviado em `-0.32-0.32j` e chegou em `-0.66-0.57j`. A parte real passou do limiar entre os níveis −1 e −3, e o receptor decidiu `0 0` no lugar de `0 1`.

Com só 424 bits, a BER da demo oscila bastante entre execuções. As conclusões vêm das curvas, que usam até 1 milhão de bits por ponto.

---

## 7. Logs e reprodutibilidade

- Cada execução grava um arquivo `results/logs/execucao_AAAAMMDD_HHMMSS.log` com todos os pontos simulados (esquema, canal, Eb/N0, SNR, bits, erros, BER simulada e teórica).
- Os valores numéricos ficam em `results/csv/`.
- A semente aleatória (`SEED` em `config.py`) garante que a mesma execução gere os mesmos resultados.

## 8. Limitações

- A simulação usa 1 amostra por símbolo, sem formatação de pulso, filtros ou portadora real. Isso é equivalente ao receptor ótimo (filtro casado) em AWGN e é a abordagem padrão para curvas de BER.
- Sincronismo de portadora e de relógio são considerados perfeitos.
- Não há código corretor de erros. NRZ, Manchester e AMI são códigos de linha, não códigos de canal no sentido de correção.
- Python puro é lento. A simulação completa leva de 30 s a 2 min, dependendo da máquina, e chegar a BER de 10⁻⁷ exigiria `MAX_BITS` muito maior.
