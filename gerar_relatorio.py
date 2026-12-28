#!/usr/bin/env python3
"""Gera o quadrinho de vendas por forma de pagamento + o texto do WhatsApp.

Entrada : o PDF "Vendas por forma de pagamento - por dia" do Cloud Commerce.
Saidas  : vendas_card.png, texto_whatsapp.txt e formas_agrupadas.csv.

Uso:
    python3 gerar_relatorio.py relatorio.pdf
    python3 gerar_relatorio.py relatorio.pdf --dia 04/09/2026
    python3 gerar_relatorio.py relatorio.pdf --entrada entrada.json
"""

import argparse
import calendar
import csv as csvmod
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import OrderedDict

# ---------------------------------------------------------------------------
# Regras de agrupamento pedidas pela Hylary. A chave e o nome que fica na
# linha final (o nome do primeiro da dupla); os valores sao as formas que
# entram nela. Para desfazer um agrupamento, apague a linha correspondente.
# ---------------------------------------------------------------------------
GRUPOS = OrderedDict([
    ('TEF - DEBITO',             ['TEF - DEBITO', 'CARTAO DEBITO']),
    ('TEF - CREDITO',            ['TEF - CREDITO', 'CARTAO CREDITO']),
    # Pix de TEF: mesma liquidacao e mesma taxa zero do PIX MAQUININHA.
    # Sem estar aqui, fica fora da previsao.
    #   PIX - TEF  nasceu em 07/10/2026 na BIGGS 07, e em 09/10 chegou na
    #              BIGGS 11;
    #   TEF - PIX  e o MESMO meio com outro nome, na BIGGS 01, desde 09/10
    #              (R$ 159,58 em 3 cupons, teste) e cheio a partir de 10/10.
    # Sao dois rotulos para a mesma coisa: o Cloudfy nomeia conforme a loja.
    ('PIX MAQUININHA',           ['PIX MAQUININHA', 'PIX - TEF', 'TEF - PIX']),
    ('VOUCHER IFOOD (DESCONTO)', ['VOUCHER IFOOD (DESCONTO)', 'IFOOD']),
    # DECISAO DELA, 30/11: *"o tef ticket e voucher. Soma junto no card"*.
    # Desfaz a separacao que ela mesma tinha pedido -- a TICKET e vale no TEF,
    # mesma familia da ALELO, VR e PLUXEE que ja caem aqui. O VOUCHER (vale
    # lancado direto no caixa) continua em linha propria: e outro canal.
    # Nao muda previsao nenhuma, porque FORMAS_VOUCHER ja somava as tres.
    ('TEF - VOUCHER',            ['TEF - VOUCHER', 'TEF - TICKET']),
])

# Toda forma que o Cloudfy ja mandou. Serve so para o script GRITAR quando
# aparecer uma nova: forma desconhecida nao entra em parcela nenhuma e sai
# calada da previsao, que foi o que aconteceu com PIX - TEF em 07/10.
# O Pix de TEF esta sendo implantado LOJA A LOJA, e com nomes diferentes
# conforme a loja. Saber o nome nao basta: quando uma loja NOVA estreia, o
# script tem de avisar (pedido dela em 14/10). O caderno abaixo guarda quem ja
# estreou; quem nao estiver nele sai como ATENCAO no console e e gravado.
FORMAS_PIX_TEF = ('PIX - TEF', 'TEF - PIX')
LOJAS_PIX_TEF_PADRAO = 'pix_tef_lojas.csv'

# Caderno de TODO dia que ja passou pelo script, ja agrupado por GRUPOS.
# Existe para o voucher D+30 nao depender dela reenviar o relatorio de um mes
# atras: ela ja mandou aquele dia uma vez, e isso basta. Ver FILIAIS_MINIMAS.
HISTORICO_VENDAS_PADRAO = 'historico_vendas.csv'
# O caderno de PREVISOES, para medir onde a previsao fura quando ela manda o
# realizado. Pedido dela em 04/11: *"vamos precisar tentar afinar um pouco
# mais a previsao. vou compartilhando o realizado, pra gente ver onde que pode
# estar furando"* -- e, no mesmo dia, *"fica uns dias avaliando e daqui 7 dias
# a gente movimenta alguma mudanca"*. Sem gravar, daqui a uma semana eu estaria
# reconstruindo previsao de cabeca, que e exatamente o erro de 29/10.
HISTORICO_PREVISAO_PADRAO = 'historico_previsao.csv'

# Um relatorio de cupons com poucas filiais e um arquivo FILTRADO POR LOJA, nao
# o dia inteiro -- aconteceu em 28/10/2026, quando o 27/09 veio so com a ROBS
# (132 cupons, R$ 6.658,66 contra os ~R$ 215 mil de um domingo). Gravar aquilo
# no historico envenenaria o voucher D+30 de um mes inteiro depois, sem ninguem
# perceber. Abaixo disso o script avisa e NAO grava.
#
# ERA 10, E A MIGRACAO PASSOU POR BAIXO DELE -- baixado para 3 em 11/12/2026.
# O numero foi escolhido quando o Cloudfy tinha 16 ou 17 filiais; com SETE
# lojas no Teknisa ele tem 10 em dia util e 9 em fim de semana ou feriado, e o
# 10/12 (9 filiais, porque a MAPOLI tambem nao veio) foi barrado sendo o dia
# inteiro. Falso positivo aqui nao avisa: ele CALA o caderno, e o dia some do
# voucher D+15 de 15 dias depois sem ninguem ver.
#
# O 3 preserva o caso que criou a trava (um arquivo com UMA loja) e nao
# encosta em nenhum dia legitimo, mesmo que mais lojas migrem. Em troca, ele
# ja nao serve de conferencia: **a conferencia que vale e contar as filiais
# contra a tabela do CLAUDE.md e rodar o `conferir_lojas.py` quando o numero
# vier diferente**. Foi assim que a saida da BIGG'S 07 apareceu, nao por aqui.
FILIAIS_MINIMAS = 3

FORMAS_CONHECIDAS = {
    'TEF - CREDITO', 'TEF - DEBITO', 'CARTAO CREDITO', 'CARTAO DEBITO',
    'PIX MAQUININHA', 'PIX - TEF', 'TEF - PIX',
    'VOUCHER', 'TEF - VOUCHER', 'TEF - TICKET',
    'DINHEIRO', 'VENDA A PRAZO', 'PAGAMENTO ONLINE', 'IFOOD',
    'VOUCHER IFOOD (DESCONTO)',
    # DELIVERY DIRETO fica com o PROPRIO NOME no card -- decisao dela em
    # 07/12 (*"coloca delivery direto entao no nome"*), depois de perguntar
    # de qual caixa vinha a linha. Em 03/12 ela tinha mandado chamar de
    # "sem forma definida"; o nome mudou, o tratamento NAO: e canal, nao
    # forma, porque o PDV registra a venda mas nao registra em que ela foi
    # paga. Entra na VENDA BRUTA e fica FORA da entrada prevista, porque sem
    # a forma nao da para dizer quando liquida nem com que taxa.
    'DELIVERY DIRETO',
}

# VOUCHER, TEF - VOUCHER e TEF - TICKET ficam separados de proposito.

# ---------------------------------------------------------------------------
# Entrada prevista. Nomes JA AGRUPADOS (portanto 'TEF - CREDITO' ja carrega
# CARTAO CREDITO dentro dele).
#
# Cartao + Pix: o que liquida rapido e entra na previsao do proximo dia.
# PAGAMENTO ONLINE fica fora daqui porque tem repasse proprio -- ver IFOOD.
CARTAO_E_PIX = ['TEF - CREDITO', 'TEF - DEBITO', 'PIX MAQUININHA']
# O Pix cai no MESMO DIA da venda (D+0) -- o cartao e que e D+1. Entao o Pix
# que entra na previsao de hoje e o de HOJE, que ainda nao foi vendido quando
# o relatorio sai de manha: a parte da madrugada e conhecida (foi vendida
# depois da meia-noite e ja e hoje no calendario) e o resto do dia sai
# estimado do historico, pela mediana do mesmo dia da semana.
FORMAS_CARTAO = ['TEF - CREDITO', 'TEF - DEBITO']
# Ela pediu em 30/09 para voltar ao modelo antigo: o Pix entra como a VENDA
# DE ONTEM, na mesma linha de credito e debito, sem estimativa. A maquinaria
# do D+0 (estimativa pelo historico, fim de semana caindo na segunda) fica no
# codigo e volta com --pix-d0.
PIX_D0_PADRAO = False
FORMA_PIX = 'PIX MAQUININHA'
HISTORICO_PADRAO = 'historico_pix.csv'
PIX_AMOSTRAS = 4          # quantos mesmos-dias-da-semana entram na mediana
# O Pix e uma fatia muito estavel da venda (8,68% a 10,51% em 12 dos 13 dias
# medidos). Quando foge disso, nao foi o cliente que mudou: foi problema de
# operacao -- em 22/09 caiu para 4,97% e o debito bateu recorde, 23,58%. Isso
# quebra a estimativa do dia seguinte, entao o script acende a luz.
PIX_DESVIO_ALERTA = 0.25

# como cada forma aparece no texto do WhatsApp: ela pediu o previsto aberto,
# uma linha por forma, em vez de um valor unico de cartao + pix
ROTULO_TEXTO = {
    'TEF - CREDITO':  'crédito',
    'TEF - DEBITO':   'débito',
    'PIX MAQUININHA': 'Pix',
}

# os mesmos nomes do fechamento de caixa que ela manda, para casar direto
SLUG_FORMA = {'TEF - CREDITO': 'credito', 'TEF - DEBITO': 'debito',
              FORMA_PIX: 'pix'}

# ---------------------------------------------------------------------------
# Corte da meia-noite.
#
# O relatorio do Cloudfy fecha o dia as 02h: o que foi vendido depois da
# meia-noite entra no dia anterior. Para a VENDA isso esta certo -- e a mesma
# noite de operacao. Para o RECEBIMENTO nao: a adquirente carimba a transacao
# pela data do calendario, entao o cartao passado 00h30 liquida junto com o dia
# seguinte. Esse pedaco nao entra na previsao de amanha; entra na de depois.
#
# Entao o valor depois do corte sai da previsao do dia e fica GRAVADO em
# pos_meia_noite.csv, para entrar sozinho na previsao do dia seguinte.
#
# O PDF de vendas por forma de pagamento NAO tem hora: o valor depois do corte
# vem informado em --pos-meia-noite.
HORA_CORTE = '00:00'
# O Cloudfy NAO vira o dia: a venda feita depois da meia-noite continua
# gravada na data do dia anterior. Entao tudo o que tem hora antes da
# abertura das lojas e madrugada -- venda do dia seguinte no calendario.
HORA_ABERTURA = 5
POS_MEIA_NOITE_PADRAO = 'pos_meia_noite.csv'

# apelidos aceitos em --pos-meia-noite, para nao ter que digitar o nome exato
APELIDOS_FORMA = {
    'credito': 'TEF - CREDITO', 'credito ': 'TEF - CREDITO',
    'cartao credito': 'TEF - CREDITO', 'tef - credito': 'TEF - CREDITO',
    'debito': 'TEF - DEBITO', 'cartao debito': 'TEF - DEBITO',
    'tef - debito': 'TEF - DEBITO',
    'pix': 'PIX MAQUININHA', 'pix maquininha': 'PIX MAQUININHA',
}

# PAGAMENTO ONLINE e o iFood. O repasse cai na QUARTA, referente a semana
# fechada de segunda a domingo anterior (quarta 09/09 -> 31/08 a 06/09). Entao
# so entra na previsao quando o dia previsto e uma quarta-feira.
# O recebimento do iFood NAO da para tirar do Cloudfy: o PAGAMENTO ONLINE de
# lá é a venda, não o repasse, e a diferença medida foi de 24,72% (bem mais que
# a taxa). Então o valor vem NA MAO, em --ifood-valor, e chega por entidade
# (Grupo Ragga, Dell Iris). Valor informado assim JA E LIQUIDO: nao aplicar
# taxa de novo. A janela seg-dom e a regra da quarta continuam valendo para
# dizer a que semana o repasse se refere.
IFOOD_FORMA = 'PAGAMENTO ONLINE'

# datetime.date.weekday(): segunda=0 ... domingo=6
SEGUNDA, TERCA, QUARTA = 0, 1, 2

# A semana do iFood fecha no DOMINGO e o repasse cai na QUARTA. Logo:
#   - na SEGUNDA ja da para CALCULAR o valor (a semana fechou ontem), mas ele
#     NAO e entrada de segunda: e uma PREVIA do que entra na quarta. Vai no
#     texto como bloco separado, FORA do total do dia;
#   - na QUARTA o dinheiro entra de verdade e vira parcela do total, com o
#     valor real informado em --ifood-valor.
# Contar a previa de segunda dentro do total do dia contaria o mesmo dinheiro
# duas vezes -- por isso ela fica de fora da soma.

# ---------------------------------------------------------------------------
# Taxas para estimar o LIQUIDO da entrada prevista. Sao estimativas, nao a
# taxa real de cada transacao -- a taxa real sai do EDI (skill ragga-conciliacao).
# Aplicadas sobre o bruto de cada forma. Para mudar uma taxa, e aqui.
# ---------------------------------------------------------------------------
# SEGUNDA RENEGOCIACAO DO SICREDI, vigente de 14/12/2026 (recado que ela
# repassou em 14/12, vigencia de 12 meses, formalizacao do contrato ate 18/12):
#
#   DEBITO          Master/Visa 0,75% -> 0,60%
#   CREDITO A VISTA Master/Visa (com antecipacao) 2,40% -> 2,33%
#
# A tabela e por bandeira; o que entra aqui e a media ponderada pelo mix
# medido nos extratos de 21 e 22/10. ELO, AMEX e Cabal NAO foram citados no
# recado, entao ficam como estavam -- se tambem cairam, esta taxa esta um fio
# alta e a previsao sai um fio baixa.
#
#   DEBITO   Master/Visa 0,60% | ELO 1,05% | Cabal 1,10%
#            mix: Master 58,6% + Visa 33,2% + ELO 8,1%        -> 0,636%
#   CREDITO  Master/Visa 0,87% de MDR | ELO/AMEX 1,35% | Cabal 1,40%
#            (0,87% = os 2,33% de hoje menos a antecipacao de 1,46%)
#            mix: Master 63,9% + Visa 33,2% + ELO 2,8%        -> 0,884% de MDR
#            + antecipacao automatica 1,46%                   -> 2,344%
#
# A tabela ANTERIOR, de 27/10 (quadro medido venda a venda, igual nas 17
# lojas), era Master/Visa 0,75% de debito e 0,91% + 1,46% de credito, ou seja
# 0,774% e 2,383% ponderados. E antes dela a antecipacao era 1,53-1,54% e o
# credito com antecipacao 2,60-2,90%.
TAXAS = {
    'TEF - CREDITO': 0.0235,   # 2,35% = 0,826% de MDR + 1,52% de antecipacao
    'TEF - DEBITO': 0.0060,    # 0,60%
    'PIX MAQUININHA': 0.0000,  # sem taxa
}
SICREDI_ANTECIPACAO = 0.0152   # antecipacao automatica, ja dentro do credito

# O quadro de MDR que ela mandou em 15/12 da o MDR PURO, por bandeira -- em
# 14/12 eu tive de derivar isso do "credito a vista com antecipacao 2,33%", e
# errei 0,06 ponto (derivei 0,87%, e o quadro diz 0,81%).
#
#                       DEBITO   CREDITO   PARC 2-6   PARC 7-12   VOUCHER
#     VISA E MASTER      0,58%    0,81%      3,05%      3,39%        -
#     DEMAIS BANDEIRAS   0,89%    1,35%      4,05%      4,39%        -
#
# Ponderado pelo mix medido nos extratos de 21 e 22/10:
#     debito   0,58 x 91,8% + 0,89 x 8,1% = 0,605%
#     credito  0,81 x 97,1% + 1,35 x 2,9% = 0,826%, + 1,52% = 2,346%
#
# A antecipacao de 1,52% e DERIVADA: 2,33% (o total do recado de 14/12, para
# Master/Visa) menos os 0,81% de MDR deste quadro. O quadro nao traz coluna de
# antecipacao. Se ela continuar sendo 1,46%, o credito cai para 2,29%.
#
# O PARCELADO nao entra: medido em tres arquivos de cupons (~3.400 cupons de
# credito), 100% vem com Nr. parc = 1. Se aparecer parcelado, o credito sobe
# muito -- 3,05% a 4,39% contra 0,81%.
#
# A coluna VOUCHER vem VAZIA, o que confirma que o Sicredi nao cobra vale: a
# TAXA_VOUCHER de 3,60% e cobrada pela operadora (medida na Alelo e na VR).

# iFood: taxa EFETIVA MEDIDA sobre o faturado do Cloudfy (PAGAMENTO ONLINE).
#
# Nao e a soma das taxas de tabela. Medida na semana 07-13/09/2026, cruzando o
# relatorio de pedidos do iFood com o Cloudfy:
#     base Cloudfy (PAGAMENTO ONLINE)  R$ 555.505,94
#     recebido do iFood (ja liquido)   R$ 416.274,00
#     -> desconto efetivo              25,064%
#
# Os 12,02% de tabela (8% + 2,60% + 1,59%) erravam em R$ 72.451,79 nessa semana,
# porque ignoravam a taxa fixa por pedido, o incentivo promocional bancado pela
# loja e os pedidos pagos em vale.
#
# AMOSTRA DE UMA SEMANA SO. Recalibrar conforme os pares forem acumulando.
IFOOD_DESCONTO_EFETIVO = 0.25064

# Antecipacao, usada a parte: o relatorio de pedidos entrega o liquido ANTES
# dela, entao ela incide sobre aquele total. Ja esta dentro do efetivo acima.
IFOOD_ANTECIPACAO = 0.0159


def liquido_ifood(bruto):
    """Estimativa do repasse a partir do faturado do Cloudfy."""
    return bruto * (1 - IFOOD_DESCONTO_EFETIVO)


def taxa_efetiva_ifood():
    """Desconto efetivo, para exibir."""
    return IFOOD_DESCONTO_EFETIVO

# Vale-refeicao (Alelo, Pluxee, Ticket, Fepas): 3,60%, o TETO LEGAL do Decreto
# 12.712/2025. Era 6,90% ate 07/12 -- a maior taxa entre as operadoras, escolha
# conservadora dela para o previsto nao sair otimista. Com 14 dias de previsto x
# realizado medidos (03 a 19/11 e 04/12) a conservadoria virou erro de um lado
# so: a deducao implicita no voucher e NEGATIVA (-4,18%), ou seja o realizado
# chega ACIMA do bruto vendido nos dias que a janela aponta. Mesmo com taxa ZERO
# o modelo fica 4,18% curto, entao baixar a taxa nao tem como passar do ponto --
# so encurta o erro, nunca inverte. Com 6,90% o modelo ficava 11,90% curto; com
# 3,60% fica 8,07%. O que sobra e a JANELA de dias, que nao se ajusta sem o
# extrato de uma operadora com a data da venda ao lado da data do credito.
TAXA_VOUCHER = 0.036

# A venda a prazo entra BRUTA: e boleto, sem adquirente no meio.

# Voucher: liquida em D+30, entao o previsto de hoje sai das vendas de voucher
# do mesmo periodo do mes anterior (--mes-anterior).
FORMAS_VOUCHER = ['VOUCHER', 'TEF - VOUCHER', 'TEF - TICKET']

# A PERNA DO VALE GASTO DENTRO DO IFOOD (07/12). Diagnostico dela: *"o voucher
# entra tanto pela maquininha quanto o pagamento online. Entao, ali dentro do
# pagamento online, a gente nao tem essa separacao do que e voucher"* -- e, em
# seguida, *"o iFood ele nao repassa esse valor. Vem pela propria adquirente
# mesmo. La no iFood ele desconta isso como pago na entrega"*.
#
# Esse dinheiro NAO estava contado duas vezes: nao estava contado NENHUMA. No
# Cloudfy ele cai em PAGAMENTO ONLINE sem rotulo de voucher, entao o caderno de
# FORMAS_VOUCHER nunca o viu; no repasse do iFood ele nao vem; e na conta ele
# entra, creditado pela operadora.
#
# O relatorio de pedidos prova a mecanica na coluna FORMA DE PAGAMENTO: as
# linhas de vale do PAT saem com VALOR LIQUIDO **negativo** (o iFood cobra a
# comissao e nao repassa a comida), enquanto Dinheiro e Pgto na Entrega saem
# positivos -- esses dois ele repassa e nao precisam de ajuste.
#
# Vale ~R$ 3.000/dia, e sai de voucher_ifood.csv, que o ler_pedidos_ifood.py
# escreve a partir do relatorio de pedidos de terca. **So entra na entrada
# prevista, nunca na venda bruta** -- ali ja esta dentro do PAGAMENTO ONLINE.
VOUCHER_IFOOD_PADRAO = 'voucher_ifood.csv'

# Venda a prazo (BGs, Casaria, iKI etc.): tabela de recebiveis com data de
# vencimento em vendas_a_prazo.csv. O titulo NAO entra no dia da venda -- essa ja
# foi na venda bruta -- e tambem nao entra no dia do vencimento: e BOLETO, que
# compensa em D+1. Entao o titulo entra na previsao do DIA SEGUINTE ao vencimento
# (vence 20/09 -> entra na previsao de 21/09).
A_PRAZO_COMPENSACAO = 1   # dias entre o vencimento do boleto e o credito
A_PRAZO_PADRAO = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              'vendas_a_prazo.csv')

ROW_RE = re.compile(r'^(.+?)\s+R\$\s*([\d\.]+,\d{2})\s+([\d\.]+,?\d*)\s+R\$\s*([\d\.]+,\d{2})$')
DAY_RE = re.compile(r'^Data:\s*(\d{2}/\d{2}/\d{4})')
CNPJ_RE = re.compile(r'^\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}$')

CHROME_CANDIDATES = [
    os.environ.get('CHROME_PATH', ''),
    '/opt/pw-browsers/chromium-1194/chrome-linux/chrome',
    '/opt/pw-browsers/chromium/chrome-linux/chrome',
]


def brl(valor, casas=2):
    """1234.5 -> '1.234,50' (padrao brasileiro)."""
    return f"{valor:,.{casas}f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def to_float(texto):
    """'1.234,50' -> 1234.5"""
    return float(texto.replace('.', '').replace(',', '.'))


def achar_chrome():
    for caminho in CHROME_CANDIDATES:
        if caminho and os.path.isfile(caminho):
            return caminho
    for nome in ('chromium', 'chromium-browser', 'google-chrome', 'chrome'):
        caminho = shutil.which(nome)
        if caminho:
            return caminho
    return None


def ler_pdf(caminho):
    """Devolve (dias, cnpj). dias = {'04/09/2026': {forma: total}}.

    O nome da loja no cabecalho do PDF ("ROBS") e erro do relatorio: o valor e
    de todas as filiais. Por isso nao e lido nem usado no quadrinho.
    """
    import pdfplumber

    linhas = []
    with pdfplumber.open(caminho) as pdf:
        for pagina in pdf.pages:
            linhas.extend((pagina.extract_text() or '').splitlines())

    dias, dia_atual, cnpj = OrderedDict(), None, ''
    for linha in linhas:
        linha = linha.strip()
        if not cnpj and CNPJ_RE.match(linha):
            cnpj = linha
        achou_dia = DAY_RE.match(linha)
        if achou_dia:
            dia_atual = achou_dia.group(1)
            dias.setdefault(dia_atual, OrderedDict())
            continue
        achou_linha = ROW_RE.match(linha)
        if achou_linha and dia_atual:
            forma = achou_linha.group(1).strip()
            # a coluna 2 e o TOTAL; qtde. clientes e ticket medio sao descartados
            valor = to_float(achou_linha.group(2))
            dias[dia_atual][forma] = dias[dia_atual].get(forma, 0.0) + valor
    return dias, cnpj


def ler_ifood_manual(entradas):
    """Le os --ifood-valor no formato "[ROTULO=]VALOR". Valores JA LIQUIDOS."""
    itens = []
    for bruto in entradas:
        rotulo, _, texto = bruto.rpartition('=')
        texto = texto.strip()
        try:
            valor = to_float(texto) if ',' in texto else float(texto)
        except ValueError:
            raise SystemExit(f'ERRO: valor invalido em --ifood-valor: {bruto!r}')
        itens.append((rotulo.strip() or 'repasse', valor))
    return itens


def janela_ifood(dia_previsto):
    """Semana de referencia do repasse do iFood para uma data prevista.

    Devolve (segunda, domingo) como date na SEGUNDA (estimativa do faturado
    que acabou de fechar) e na QUARTA (dia em que o repasse cai). Nos demais
    dias devolve None. Segunda e a quarta seguinte apontam para a mesma semana.
    """
    data = datetime.datetime.strptime(dia_previsto, '%d/%m/%Y').date()
    if data.weekday() == QUARTA:       # dia do repasse
        domingo = data - datetime.timedelta(days=3)
    elif eh_previa_ifood(data):        # semana fechou, o dinheiro vem na quarta
        domingo = data - datetime.timedelta(days=data.weekday() + 1)
    else:
        return None
    return domingo - datetime.timedelta(days=6), domingo


def eh_previa_ifood(data):
    """A previa do iFood sai na SEGUNDA ou na TERCA.

    Era so na segunda, e a terca entrou primeiro como excecao de feriado: em
    02/11 (Finados) nao saiu texto nenhum e a previa da semana 26/10 a 01/11
    ficaria sem dia, porque a quarta ja e o repasse. Ela cobrou em 03/11
    (*"cade o texto de hoje com o ifood de amanha?"*).

    Em 10/11 a terca virou a regra, a pedido dela: *"poe o bloco do ifood
    hoje, vou mudar pra terca"*. O motivo esta medido -- nas tres vezes em que
    o relatorio de pedidos foi puxado na terca (13/10, 28/10 e 03/11) ele veio
    praticamente fechado (1, 0 e 7 pedidos sem liquidar), e a parcela mais
    fragil da previa, o chute de 72% sobre os nao liquidados, desaparece.

    Os dois dias continuam valendo: a previa fica FORA do total, entao sair
    nos dois nao conta dinheiro duas vezes -- so repete o bloco.
    """
    return data.weekday() in (SEGUNDA, TERCA)


def proxima_quarta(data):
    """A quarta em que o repasse cai, a partir de um dia de previa."""
    return data + datetime.timedelta(days=(QUARTA - data.weekday()) % 7)


def somar_ifood(pdfs, janela):
    """Soma PAGAMENTO ONLINE dos dias dentro da janela. Devolve (total, faltando)."""
    esperados = [janela[0] + datetime.timedelta(days=n) for n in range(7)]
    por_dia = {}
    for caminho in pdfs:
        dias, _ = ler_pdf(caminho)
        for texto_dia, formas in dias.items():
            data = datetime.datetime.strptime(texto_dia, '%d/%m/%Y').date()
            if janela[0] <= data <= janela[1]:
                por_dia[data] = formas.get(IFOOD_FORMA, 0.0)
            else:
                print(f'AVISO: {texto_dia} esta fora da janela do iFood '
                      f'({janela[0]:%d/%m} a {janela[1]:%d/%m}) e foi ignorado.',
                      file=sys.stderr)
    faltando = [d for d in esperados if d not in por_dia]
    return sum(por_dia.values()), faltando


def ler_a_prazo(caminho):
    """Le a tabela de vendas a prazo. Devolve [] se o arquivo nao existir."""
    if not caminho or not os.path.isfile(caminho):
        return []
    titulos = []
    with open(caminho, newline='', encoding='utf-8') as arquivo:
        for numero, linha in enumerate(csvmod.DictReader(arquivo, delimiter=';'), start=2):
            valor = (linha.get('VALOR') or '').strip()
            vencimento = (linha.get('VENCIMENTO') or '').strip()
            if not valor or not vencimento:
                continue
            try:
                titulos.append({
                    'razao': (linha.get('RAZAO SOCIAL') or '').strip(),
                    'valor': to_float(valor),
                    'vencimento': vencimento,
                    'forma': (linha.get('FORMA') or 'BOLETO').strip() or 'BOLETO',
                    'origem': (linha.get('ORIGEM DO CONSUMO') or '').strip(),
                    'obs': (linha.get('OBS') or '').strip(),
                })
            except ValueError:
                print(f'AVISO: valor invalido na linha {numero} de {caminho}: {valor!r}',
                      file=sys.stderr)
    return titulos


def aplicar_grupos(formas):
    """Mapeia as formas de um dia pelos GRUPOS, sem mexer no total."""
    membro_para_grupo = {m: destino for destino, ms in GRUPOS.items() for m in ms}
    saida = OrderedDict()
    for forma, valor in formas.items():
        destino = membro_para_grupo.get(forma, forma)
        saida[destino] = saida.get(destino, 0.0) + valor
    return saida


def agrupar(dias, rotulo='PDF do periodo'):
    """Consolida os dias num bloco unico e aplica GRUPOS. Valida a soma."""
    membro_para_grupo = {m: destino for destino, ms in GRUPOS.items() for m in ms}
    bruto, agrupado, composicao = OrderedDict(), OrderedDict(), OrderedDict()

    for formas in dias.values():
        for forma, valor in formas.items():
            bruto[forma] = bruto.get(forma, 0.0) + valor
            destino = membro_para_grupo.get(forma, forma)
            agrupado[destino] = agrupado.get(destino, 0.0) + valor
            composicao.setdefault(destino, OrderedDict())
            composicao[destino][forma] = composicao[destino].get(forma, 0.0) + valor

    # trava de seguranca: agrupar nao pode criar nem perder dinheiro
    if abs(sum(bruto.values()) - sum(agrupado.values())) > 0.005:
        raise SystemExit('ERRO: a soma mudou depois do agrupamento.')

    ignorados = [m for ms in GRUPOS.values() for m in ms if m not in bruto]
    if ignorados:
        print(f'AVISO: {rotulo}: formas de GRUPOS que nao aparecem nele: '
              f'{", ".join(ignorados)}', file=sys.stderr)

    novas = [f for f in bruto if f not in FORMAS_CONHECIDAS]
    if novas:
        print(f'ATENCAO: {rotulo}: FORMA NOVA que o script nao conhece: ' +
              ', '.join(f'{f} (R$ {brl(bruto[f])})' for f in novas) +
              '. Ela NAO entra na entrada prevista enquanto nao for '
              'classificada em GRUPOS/CARTAO_E_PIX.', file=sys.stderr)

    return agrupado, composicao


def montar_html(linhas, total, subtitulo):
    corpo = '\n'.join(
        f'      <tr><td class="f">{forma}</td>'
        f'<td class="v">R$ {brl(valor)}</td>'
        f'<td class="p">{brl(valor / total * 100)}%</td></tr>'
        for forma, valor in linhas
    )
    return f"""<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 18px; background: #ffffff;
          font-family: "Segoe UI", Calibri, Arial, Helvetica, sans-serif; }}
  table {{ border-collapse: collapse; width: 620px; }}
  caption {{ background: #E4DDF6; border: 1px solid #8B76C4; border-bottom: none;
             padding: 7px 10px 8px; }}
  .t1 {{ font-size: 16px; font-weight: 700; color: #2B2140; }}
  .t2 {{ font-size: 12px; color: #6B5E8A; margin-top: 2px; }}
  th {{ background: #EDE8F9; border: 1px solid #8B76C4; color: #2B2140;
        font-size: 12.5px; font-weight: 700; padding: 6px 10px; line-height: 1.25;
        vertical-align: bottom; }}
  th.c1 {{ text-align: left; }}
  th.c2 {{ text-align: right; width: 165px; }}
  th.c3 {{ text-align: right; width: 120px; }}
  td {{ border: 1px solid #8B76C4; font-size: 13.5px; color: #1B1B1B; padding: 5px 10px; }}
  td.f {{ text-align: left; }}
  td.v, td.p {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tbody tr:nth-child(even) td {{ background: #FAF8FE; }}
  tfoot td {{ background: #EDE8F9; font-weight: 700; font-size: 14px; }}
</style>
<table>
  <caption>
    <div class="t1">Composi&ccedil;&atilde;o da venda &mdash; por forma de pagamento</div>
    <div class="t2">{subtitulo}</div>
  </caption>
  <thead>
    <tr>
      <th class="c1">Forma de Pagamento</th>
      <th class="c2">Composi&ccedil;&atilde;o de Venda</th>
      <th class="c3">% Venda por<br>Forma de Pag.</th>
    </tr>
  </thead>
  <tbody>
{corpo}
  </tbody>
  <tfoot>
    <tr><td class="f">Total</td><td class="v">R$ {brl(total)}</td><td class="p">100,00%</td></tr>
  </tfoot>
</table>
"""


def renderizar_png(html, destino):
    chrome = achar_chrome()
    if not chrome:
        print('AVISO: Chromium nao encontrado; gerei so o .html.', file=sys.stderr)
        return False

    with tempfile.TemporaryDirectory() as tmp:
        pagina = os.path.join(tmp, 'card.html')
        with open(pagina, 'w') as arquivo:
            arquivo.write(html)
        subprocess.run(
            [chrome, '--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
             '--force-device-scale-factor=2', '--window-size=660,900',
             f'--screenshot={destino}', f'file://{pagina}'],
            check=True, capture_output=True,
        )

    try:  # recorta a sobra branca para o print sair justo
        from PIL import Image, ImageChops
        imagem = Image.open(destino).convert('RGB')
        caixa = ImageChops.difference(imagem, Image.new('RGB', imagem.size, (255, 255, 255))).getbbox()
        if caixa:
            pad, (esq, topo, dir_, baixo) = 32, caixa
            imagem.crop((max(0, esq - pad), max(0, topo - pad),
                         min(imagem.width, dir_ + pad),
                         min(imagem.height, baixo + pad))).save(destino)
    except ImportError:
        pass
    return True


PARCELAS = ('vendas', 'pos_meia_noite', 'pix', 'voucher', 'ifood',
            'a_prazo')


def normaliza_forma(texto):
    """Aceita 'credito', 'Cartao Debito', 'PIX' e devolve o nome ja agrupado."""
    limpo = ' '.join(texto.strip().lower().split())
    limpo = (limpo.replace('é', 'e').replace('É', 'e')
                  .replace('ó', 'o').replace('í', 'i').replace('á', 'a'))
    if limpo in APELIDOS_FORMA:
        return APELIDOS_FORMA[limpo]
    for forma in CARTAO_E_PIX:
        if limpo == forma.lower():
            return forma
    raise SystemExit(f'ERRO: forma "{texto}" nao vale em --pos-meia-noite. '
                     f'Use credito, debito ou pix.')


def ler_pos_meia_noite_args(entradas, agrupado):
    """--pos-meia-noite [FORMA=]VALOR -> {forma: valor}.

    Sem forma, o valor e rateado entre credito, debito e pix na proporcao do
    proprio dia -- e o melhor palpite quando so se sabe o total do periodo.
    """
    porforma, solto = {}, 0.0
    for bruto in entradas:
        rotulo, _, valor = bruto.rpartition('=')
        try:   # aceita 1.652,52 e 1652.52
            numero = to_float(valor) if ',' in valor else float(valor)
        except Exception:
            raise SystemExit(f'ERRO: nao entendi o valor em --pos-meia-noite {bruto!r}.')
        if rotulo.strip():
            forma = normaliza_forma(rotulo)
            porforma[forma] = porforma.get(forma, 0.0) + numero
        else:
            solto += numero

    if solto:
        base = sum(agrupado.get(f, 0.0) for f in CARTAO_E_PIX)
        if base <= 0:
            raise SystemExit('ERRO: sem cartao e pix no dia para ratear o '
                             '--pos-meia-noite sem forma.')
        for forma in CARTAO_E_PIX:
            peso = agrupado.get(forma, 0.0) / base
            if peso:
                porforma[forma] = porforma.get(forma, 0.0) + solto * peso

    for forma, valor in porforma.items():
        if valor > agrupado.get(forma, 0.0) + 0.005:
            raise SystemExit(f'ERRO: --pos-meia-noite de {forma} (R$ {brl(valor)}) '
                             f'e maior que a venda do dia (R$ {brl(agrupado.get(forma, 0.0))}).')
    return porforma


def um_mes_antes(data_br):
    """'27/10/2026' -> '27/09/2026'. Mes curto cai no ultimo dia dele."""
    d = datetime.datetime.strptime(data_br, '%d/%m/%Y').date()
    ano, mes = (d.year - 1, 12) if d.month == 1 else (d.year, d.month - 1)
    ultimo = calendar.monthrange(ano, mes)[1]
    return d.replace(year=ano, month=mes, day=min(d.day, ultimo)).strftime('%d/%m/%Y')


def alvos_do_voucher(dias):
    """Os dias de onde sai o voucher D+30: o MESMO DIA do mes anterior.

    E o espelho do periodo, que e como ela exporta na mao: o par de
    30/10 a 02/11 e 30/09 a 02/10. Mes curto encolhe o espelho -- 30/10 e
    31/10 caem os dois em 30/09, porque setembro nao tem dia 31, entao o
    bloco de quatro dias sai com tres de voucher. O alvo repetido entra UMA
    vez, igual ao arquivo que ela manda, e o aviso de desproporcao avisa.

    NAO deslocar o alvo repetido para o dia seguinte: isso empurra a fila e
    rouba do relatorio seguinte o par dele. Em 03/11 eu fiz isso e pedi a
    ela o 03/10, que e o par de 03/11, nao deste bloco.
    """
    alvos = []
    for d in dias:
        alvo = um_mes_antes(d)
        if alvo not in alvos:
            alvos.append(alvo)
    return alvos


def ler_historico_vendas(caminho):
    """{'dd/mm/aaaa': {forma: valor}} do caderno de dias ja vistos."""
    historico = OrderedDict()
    if not os.path.exists(caminho):
        return historico
    with open(caminho, encoding='utf-8') as arquivo:
        for linha in csvmod.DictReader(arquivo, delimiter=';'):
            data = (linha.get('DATA') or '').strip()
            forma = (linha.get('FORMA') or '').strip()
            if not data or not forma:
                continue
            try:
                valor = to_float(linha.get('VALOR') or '0')
            except Exception:
                continue
            historico.setdefault(data, OrderedDict())[forma] = valor
    return historico



def ler_voucher_ifood(caminho):
    """Le o voucher_ifood.csv (DATA;VALOR) -> {'dd/mm/aaaa': valor}.

    E o vale do PAT gasto DENTRO do iFood, por dia de calendario do pedido.
    Quem escreve e o ler_pedidos_ifood.py. Arquivo que nao existe devolve {},
    porque a perna e opcional: sem ela o voucher volta a ser so a maquininha.
    """
    if not os.path.exists(caminho):
        return {}
    guardado = OrderedDict()
    with open(caminho, encoding='utf-8') as arquivo:
        for linha in csvmod.DictReader(arquivo, delimiter=';'):
            data = (linha.get('DATA') or '').strip()
            if not data:
                continue
            try:
                guardado[data] = to_float(linha.get('VALOR') or '0')
            except Exception:
                continue
    return guardado

def gravar_historico_vendas(caminho, dias, filiais=None, minimas=None):
    """Grava (ou regrava) cada dia do periodo no caderno, ja agrupado."""
    historico = ler_historico_vendas(caminho)
    filiais = filiais or {}
    minimas = FILIAIS_MINIMAS if minimas is None else minimas
    quantas = {}
    if os.path.exists(caminho):
        with open(caminho, encoding='utf-8') as arquivo:
            for linha in csvmod.DictReader(arquivo, delimiter=';'):
                data = (linha.get('DATA') or '').strip()
                if data:
                    quantas[data] = (linha.get('FILIAIS') or '').strip()
    novos = []
    for data, formas in dias.items():
        n = filiais.get(data)
        if n is not None and n < minimas:
            print(f'ATENCAO: {data} veio com {n} filial(is) -- parece relatorio '
                  f'FILTRADO POR LOJA, nao o dia inteiro. Nao gravei no historico.',
                  file=sys.stderr)
            continue
        if data not in historico:
            novos.append(data)
        historico[data] = aplicar_grupos(formas)
        quantas[data] = '' if n is None else str(n)
    def chave(data):
        return datetime.datetime.strptime(data, '%d/%m/%Y').date()
    with open(caminho, 'w', encoding='utf-8', newline='') as arquivo:
        escritor = csvmod.writer(arquivo, delimiter=';')
        escritor.writerow(['DATA', 'FORMA', 'VALOR', 'FILIAIS'])
        for data in sorted(historico, key=chave):
            formas = historico[data]
            for forma in sorted(formas, key=lambda f: -formas[f]):
                escritor.writerow([data, forma, brl(formas[forma]),
                                   quantas.get(data, '')])
    return novos


# ---------------------------------------------------------------------------
# O PDV NOVO DA BIGG'S 07 (migracao de sistema, 19 ou 20/11/2026)
#
# A BIGG'S 07 saiu do Cloudfy e o relatorio de cupons deixou de trazer ela --
# por isso o bloco de 20 a 22/11 veio com 15 filiais em vez de 17. O sistema
# novo exporta o "Vendas-por-Tipo-de-Recebimento", com um layout proprio:
#
#   Unidade | Tipo de Recebimento | Entrada | Saida | Valor Total | Perc.(%)
#
# Uma linha por forma, `Valor Total` = `Entrada` - `Saida` (a saida e o troco,
# que so aparece no DINHEIRO) e `Perc.(%)` fechando 100%.
#
# A diferenca que importa: ele nomeia a forma POR BANDEIRA, enquanto o Cloudfy
# agrupa tudo em TEF - CREDITO / TEF - DEBITO. Este mapa traduz um no outro,
# para a venda da BIGG'S 07 passar pelo mesmo GRUPOS, pelas mesmas taxas e
# pela mesma entrada prevista do resto da rede.
#
# O NOME VEM COM O CANAL ENTRE PARENTESES -- `(POS)` ou `(TEF)` -- e o mapa
# ignora esse sufixo. O arquivo de 19 a 22/11 trouxe `MASTER CREDITO (TEF)` e
# `TICKET ALIMENTACAO (TEF)`, que o de 20 a 22 nao tinha: so o 19/11, o dia da
# virada, ainda teve TEF. Enumerar bandeira x canal cresceria sem fim, entao a
# chave e o nome SEM o canal. Nome realmente novo continua gritando.
FORMAS_OUTRO_SISTEMA = {
    'VISA DEBITO':         'TEF - DEBITO',
    'MASTER DEBITO':       'TEF - DEBITO',
    'ELO DEBITO':          'TEF - DEBITO',
    'DEBITO TEF':          'TEF - DEBITO',
    'VISA CREDITO':        'TEF - CREDITO',
    'MASTER CREDITO':      'TEF - CREDITO',
    'ELO CREDITO':         'TEF - CREDITO',
    'HIPERCARD':           'TEF - CREDITO',
    'AMEX':                'TEF - CREDITO',
    'CREDITO TEF':         'TEF - CREDITO',
    'PIX':                 'PIX MAQUININHA',
    'ALELO REFEICAO':      'TEF - VOUCHER',
    'ALELO ALIMENTACAO':   'TEF - VOUCHER',
    'VR REFEICAO':         'TEF - VOUCHER',
    # Vale-refeicao no TEF SEM a operadora informada -- mesmo caso do
    # 'DEBITO TEF' e do 'CREDITO TEF' acima. Apareceu em 04/12 (R$ 41,90).
    'REFEICAO TEF':        'TEF - VOUCHER',
    'VR ALIMENTACAO':      'TEF - VOUCHER',
    # O par do 'REFEICAO TEF', do lado da alimentacao: vale-alimentacao no TEF
    # sem a operadora no rotulo. Apareceu em 22/12 (R$ 14,66), e nao existe em
    # nenhum arquivo anterior. Entrou pela regra de 26/11, sem perguntar --
    # mesma familia da ALELO ALIMENTACAO e da VR ALIMENTACAO, que ja estavam.
    'ALIMENTACAO TEF':     'TEF - VOUCHER',
    'PLUXEE':              'TEF - VOUCHER',
    'GOOD CARD':           'TEF - VOUCHER',
    # Vale na bandeira, sem a operadora no rotulo -- apareceram em 11 a 14/12
    # (VISA VOUCHER R$ 275,80, ELO VOUCHER R$ 349,24). Mesma familia dos de
    # cima pela regra de 26/11: o rotulo ja diz VOUCHER, e a linha de destino
    # e a dos vales. Avisado a ela, pedindo correcao se liquidarem diferente.
    'VISA VOUCHER':        'TEF - VOUCHER',
    'ELO VOUCHER':         'TEF - VOUCHER',
    # O mesmo caso em 17/12 (R$ 192,97), so que com a ordem das palavras
    # INVERTIDA: 'VOUCHER MASTER' em vez de 'MASTER VOUCHER'. O PDV nao e
    # consistente no rotulo, entao nao da para derivar a chave da bandeira --
    # cada grafia nova tem de entrar na mao.
    'VOUCHER MASTER':      'TEF - VOUCHER',
    'DELIVERY DIRETO':     'DELIVERY DIRETO',   # ver FORMAS_CONHECIDAS
    'TICKET REFEICAO':     'TEF - TICKET',
    'TICKET ALIMENTACAO':  'TEF - TICKET',
    'IFOOD':               'PAGAMENTO ONLINE',
    'A PRAZO':             'VENDA A PRAZO',
    'DINHEIRO':            'DINHEIRO',
}

# FORMA QUE NAO E RECEBIMENTO -- decisao dela em 01/12: *"funcionario diurno e
# noturno a gente nao recebe, entao salva pra nao considerar"* e, logo depois,
# *"taxa extra tambem nao nem cortesia"*.
#
# Nao e o mesmo que forma desconhecida. A desconhecida GRITA, porque pode ser
# dinheiro de verdade caindo fora da conta (foi assim que o PIX - TEF passou
# batido em 07/10). Estas quatro sao consumo interno e ajuste de caixa: o
# funcionario vai a R$ 0,01 por item, a cortesia e brinde e a taxa extra nao
# chega como recebivel. Ficam fora da venda bruta E da entrada prevista, e
# ficam CALADAS -- senao o console enche de aviso que ninguem precisa ler.
#
# DELIVERY DIRETO continua fora da lista de proposito: ela nao falou dele, e
# ate hoje nao se sabe como liquida. Continua gritando.
FORMAS_IGNORADAS = {
    'FUNCIONARIO DIURNO',
    'FUNCIONARIO NOTURNO',
    'TAXA EXTRA',
    'CORTESIA',
}

CANAL_OUTRO_SISTEMA = re.compile(r'\s*\((?:POS|TEF)\)\s*$')


def grupo_do_outro_sistema(nome):
    """A forma do PDV novo no nome do Cloudfy, ignorando o canal do sufixo."""
    nome = (nome or '').strip().upper()
    if nome in FORMAS_OUTRO_SISTEMA:
        return FORMAS_OUTRO_SISTEMA[nome]
    return FORMAS_OUTRO_SISTEMA.get(CANAL_OUTRO_SISTEMA.sub('', nome))


def ler_outro_sistema(caminho):
    """Le o Vendas-por-Tipo-de-Recebimento_*.xlsx do PDV novo.

    Devolve ({forma JA no padrao do Cloudfy: valor}, total, [desconhecidas]).
    O arquivo NAO TEM DATA nem hora: quem diz a que dia ele pertence e o
    rotulo do --outro-sistema, e sem hora nao da para separar a madrugada
    dessa loja.
    """
    try:
        import openpyxl
    except ImportError:
        raise SystemExit('ERRO: ler o PDV novo precisa do openpyxl '
                         '(pip install openpyxl).')

    livro = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    aba = livro[livro.sheetnames[0]]
    try:
        aba.reset_dimensions()
    except AttributeError:
        pass
    linhas = aba.iter_rows(values_only=True)
    cab = [str(c or '').strip().lower() for c in next(linhas)]

    def coluna(*nomes):
        for i, titulo in enumerate(cab):
            if any(titulo.startswith(n) for n in nomes):
                return i
        raise SystemExit(f'ERRO: coluna {nomes[0]!r} nao achada em {caminho}. '
                         f'Cabecalho: {", ".join(cab)}')

    i_forma = coluna('tipo de recebimento', 'tipo')
    i_valor = coluna('valor total', 'valor')

    formas = OrderedDict()
    total = 0.0
    desconhecidas = []
    ignoradas = {}
    for linha in linhas:
        if linha is None or linha[i_forma] in (None, ''):
            continue
        nome = str(linha[i_forma]).strip().upper()
        try:
            valor = float(linha[i_valor] or 0)
        except (TypeError, ValueError):
            continue
        if not valor:
            continue
        # consumo interno e ajuste de caixa: nao e recebimento, nao grita
        if CANAL_OUTRO_SISTEMA.sub('', nome) in FORMAS_IGNORADAS:
            ignoradas[nome] = ignoradas.get(nome, 0.0) + valor
            continue
        total += valor
        destino = grupo_do_outro_sistema(nome)
        if destino is None:
            # Forma que o mapa nao conhece ENTRA NA VENDA BRUTA com o proprio
            # nome, e nao some. Ela continua gritando e continua fora da
            # entrada prevista -- nao se sabe como liquida --, mas o que foi
            # vendido tem de aparecer no quadrinho. Antes daqui ela entrava no
            # `total` e nao nas `formas`, entao sumia do card em silencio:
            # foi assim que o GOOD CARD (R$ 131,20) ficou de fora em 02/12.
            desconhecidas.append((nome, valor))
            destino = nome
        formas[destino] = formas.get(destino, 0.0) + valor
    if ignoradas:
        print('   (fora da conta, nao e recebimento: '
              + ', '.join(f'{n} R$ {brl(v)}'
                          for n, v in sorted(ignoradas.items(), key=lambda i: -i[1]))
              + ')')
    return formas, total, desconhecidas


def juntar_outro_sistema(dias, pedidos):
    """Soma a venda do PDV novo nos dias do bloco.

    `pedidos` e a lista crua do --outro-sistema, cada item `[DATA=]arquivo`.
    Com DATA, a venda entra NAQUELE dia e segue para o caderno junto com o
    resto. Sem DATA (o export cobre o bloco inteiro e nao diz os dias), ela
    entra so no ULTIMO dia para o quadrinho e a previsao fecharem, e o dia a
    dia do caderno fica sem ela -- o que o console avisa, porque e isso que
    faz falta no voucher de 15 e 30 dias depois.
    """
    sem_data = []
    for pedido in pedidos:
        data, _, caminho = pedido.rpartition('=')
        data = data.strip()
        caminho = caminho.strip()
        formas, total, desconhecidas = ler_outro_sistema(caminho)
        rotulo = os.path.basename(caminho)
        for nome, valor in desconhecidas:
            print(f'ATENCAO: FORMA NOVA no PDV novo, fora do mapa: {nome} '
                  f'(R$ {brl(valor)}) -- ela ENTRA na venda bruta com esse nome, mas fica fora da entrada prevista.',
                  file=sys.stderr)
        if data:
            if data not in dias:
                # 24/12/2026: as 10 lojas do Cloudfy ficaram fechadas e so as 7
                # do Teknisa venderam (madrugada). Antes isso era ERRO, porque
                # o script foi escrito quando todo dia tinha Cloudfy. Hoje o
                # dia pode existir so no PDV novo -- entao ele e CRIADO, com
                # aviso alto, para nao mascarar uma data digitada errada.
                print(f'ATENCAO: {data} nao esta no relatorio de cupons -- o '
                      f'dia entra SO com a venda do PDV novo. Confira se a '
                      f'data esta certa.', file=sys.stderr)
                dias[data] = {}
                # O dia criado entra no fim do dict, e varias coisas leem o
                # ULTIMO dia do bloco (a data prevista, a madrugada do
                # arrasto). Sem reordenar, um dia criado no meio do periodo
                # vira o ultimo e a previsao sai no dia errado.
                def _chave(d):
                    return datetime.datetime.strptime(d, '%d/%m/%Y').date()
                for _d in sorted(dias, key=_chave):
                    dias[_d] = dias.pop(_d)
            alvo = data
        else:
            alvo = list(dias)[-1]
            sem_data.append(rotulo)
        for forma, valor in formas.items():
            dias[alvo][forma] = dias[alvo].get(forma, 0.0) + valor
        print(f'PDV novo ({rotulo}): R$ {brl(total)} somados em {alvo}')
    if sem_data:
        print('ATENCAO: o export do PDV novo nao tem data, entao a venda dele '
              'entrou toda no ultimo dia do bloco.', file=sys.stderr)
        print('   A previsao do dia fecha certo; o dia a dia do caderno, nao. '
              'Peca um export POR DIA e passe --outro-sistema "dd/mm/aaaa=arquivo".',
              file=sys.stderr)
    return dias


def contar_filiais(caminho):
    """{'dd/mm/aaaa': quantas filiais} do xlsx de cupons. PDF nao tem filial."""
    if not caminho.lower().endswith(('.xlsx', '.xls')):
        return {}
    try:
        import openpyxl
    except ImportError:
        return {}
    livro = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    aba = livro[livro.sheetnames[0]]
    try:
        aba.reset_dimensions()
    except AttributeError:
        pass
    linhas = aba.iter_rows(values_only=True)
    cabecalho = [str(c or '').strip().lower() for c in next(linhas)]

    def coluna(*nomes):
        for i, titulo in enumerate(cabecalho):
            if any(titulo.startswith(n) for n in nomes):
                return i
        return None

    i_data, i_filial = coluna('data'), coluna('filial', 'loja')
    if i_data is None or i_filial is None:
        return {}
    lojas = {}
    for linha in linhas:
        if not linha or len(linha) <= max(i_data, i_filial):
            continue
        if linha[i_data] is None or linha[i_filial] is None:
            continue
        bruto = linha[i_data]
        data = (bruto.strftime('%d/%m/%Y') if hasattr(bruto, 'strftime')
                else str(bruto).strip())
        lojas.setdefault(data, set()).add(str(linha[i_filial]).strip())
    livro.close()
    return {data: len(nomes) for data, nomes in lojas.items()}


def ler_lojas_pix_tef(caminho):
    """Quem ja estreou o Pix de TEF: {(loja, forma): primeiro dia}."""
    conhecidas = {}
    try:
        with open(caminho, encoding='utf-8') as f:
            for numero, linha in enumerate(f, 1):
                partes = [p.strip() for p in linha.rstrip('\n').split(';')]
                if numero == 1 and partes and partes[0].upper() == 'LOJA':
                    continue
                if len(partes) < 3 or not partes[0]:
                    continue
                conhecidas[(partes[0], partes[1])] = partes[2]
    except FileNotFoundError:
        pass
    return conhecidas


def avisar_pix_tef(caminho, visto):
    """Grita quando uma LOJA NOVA estreia o Pix de TEF, e grava a estreia.

    Pedido dela em 14/10: o aviso de FORMA nova nao pega loja nova usando um
    nome ja conhecido, e a implantacao esta correndo loja a loja.
    """
    if not visto:
        return
    conhecidas = ler_lojas_pix_tef(caminho)
    novas = [(loja, forma, dia, valor)
             for (loja, forma), (dia, valor) in visto.items()
             if (loja, forma) not in conhecidas]
    if novas:
        print('', file=sys.stderr)
        print('ATENCAO: PIX DE TEF ESTREOU EM LOJA NOVA:', file=sys.stderr)
        for loja, forma, dia, valor in sorted(novas):
            print(f'   {loja} -- {forma}, desde {dia}, R$ {brl(valor)} no periodo',
                  file=sys.stderr)
        print('   Ja esta agrupado no PIX MAQUININHA e dentro da previsao.',
              file=sys.stderr)
        print('', file=sys.stderr)
        existia = os.path.exists(caminho)
        with open(caminho, 'a', encoding='utf-8') as f:
            if not existia:
                f.write('LOJA;FORMA;PRIMEIRO DIA;VALOR NO PRIMEIRO RELATORIO\n')
            for loja, forma, dia, valor in sorted(novas):
                f.write(f'{loja};{forma};{dia};{brl(valor)}\n')


def chave_dia(d):
    try:
        return datetime.datetime.strptime(d, '%d/%m/%Y')
    except ValueError:
        return datetime.datetime.min


def ler_cupons(caminho):
    """Le o Relatriodecuponsdevendas_*.xlsx: cupom a cupom, com hora e forma.

    Devolve (dias, madrugada, total_geral, madrugadas):

    dias      -> {dd/mm/aaaa: {forma CRUA: valor}}, no mesmo formato que
                 ler_pdf() entrega, para passar pelo mesmo agrupar()
    madrugada -> {forma JA AGRUPADA: valor} do que foi vendido da meia-noite
                 ate HORA_ABERTURA: ja e o dia seguinte no calendario e
                 liquida com ele
    total     -> soma de tudo, para conferir com o PDF quando os dois vierem
    madrugadas-> a madrugada de CADA dia, para o historico
    """
    try:
        import openpyxl
    except ImportError:
        raise SystemExit('ERRO: ler cupons precisa do openpyxl (pip install openpyxl).')

    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    try:                      # alguns exports vem sem a dimensao declarada
        ws.reset_dimensions()
    except AttributeError:
        pass
    linhas = ws.iter_rows(values_only=True)
    cab = [str(c or '').strip().lower() for c in next(linhas)]

    def coluna(*nomes):
        for i, titulo in enumerate(cab):
            if any(titulo.startswith(n) for n in nomes):
                return i
        raise SystemExit(f'ERRO: coluna {nomes[0]!r} nao achada em {caminho}. '
                         f'Cabecalho: {", ".join(cab)}')

    cD, cH = coluna('data'), coluna('hora')
    cF, cV = coluna('desc. pagam', 'forma'), coluna('vl. pagamento', 'valor')

    try:
        cL = coluna('filial', 'loja')
    except SystemExit:
        cL = None                      # export sem filial: o aviso nao roda

    dias, madrugadas, total = OrderedDict(), OrderedDict(), 0.0
    pix_tef = OrderedDict()            # (loja, forma) -> [primeiro dia, valor]
    for linha in linhas:
        if not linha or linha[cV] is None:
            continue
        valor = float(linha[cV] or 0)
        forma = str(linha[cF] or '').strip().upper()
        if cL is not None and forma in FORMAS_PIX_TEF:
            loja = str(linha[cL] or '').strip()
            bruto_dia = linha[cD]
            d = (bruto_dia.strftime('%d/%m/%Y') if hasattr(bruto_dia, 'strftime')
                 else str(bruto_dia).strip())
            item = pix_tef.setdefault((loja, forma), [d, 0.0])
            item[1] += valor
            if chave_dia(d) < chave_dia(item[0]):
                item[0] = d
        bruto = linha[cD]
        dia = (bruto.strftime('%d/%m/%Y') if hasattr(bruto, 'strftime')
               else str(bruto).strip())
        formas = dias.setdefault(dia, OrderedDict())
        formas[forma] = formas.get(forma, 0.0) + valor
        total += valor

        hora = str(linha[cH] or '00:00:00')[:2]
        if hora.isdigit() and int(hora) < HORA_ABERTURA:
            agrupada = forma
            for destino, membros in GRUPOS.items():
                if forma in membros:
                    agrupada = destino
                    break
            doDia = madrugadas.setdefault(dia, OrderedDict())
            doDia[agrupada] = doDia.get(agrupada, 0.0) + valor

    dias = OrderedDict(sorted(dias.items(), key=lambda i: chave_dia(i[0])))
    # num bloco de varios dias, so a madrugada do ultimo dia fica para o dia
    # seguinte: as do meio do periodo liquidam dentro do proprio bloco
    ultimo = list(dias)[-1] if dias else None
    return (dias, madrugadas.get(ultimo, OrderedDict()), total, madrugadas,
            pix_tef)


def ler_fonte(caminho):
    """Le o dia a dia do PDF ou do xlsx de cupons, o que vier."""
    if caminho.lower().endswith(('.xlsx', '.xls')):
        dias, madrugada, _total, madrugadas, ptef = ler_cupons(caminho)
        return dias, None, madrugada, madrugadas, ptef
    dias, cnpj = ler_pdf(caminho)
    return dias, cnpj, None, {}, {}

# Feriado nao liquida nada: cartao, boleto e voucher param igual a domingo.
# Em 12/10/2026 (Nossa Senhora Aparecida, numa segunda) nada caiu, e tudo o
# que estava marcado para aquele dia acumulou para a terca 13/10. O script
# nao sabia disso e datava o arrasto em cima do feriado, onde ele ficava
# parado para sempre -- o script nunca olha para tras.
#
# Sao so os feriados NACIONAIS com liquidacao parada; feriado municipal de
# Londrina/Maringa entra aqui quando ela confirmar. Formato: (dia, mes, ano).
FERIADOS = {
    datetime.date(2026, 1, 1),    # Confraternizacao Universal
    datetime.date(2026, 2, 17),   # Carnaval
    datetime.date(2026, 4, 3),    # Sexta-feira Santa
    datetime.date(2026, 4, 21),   # Tiradentes
    datetime.date(2026, 5, 1),    # Dia do Trabalho
    datetime.date(2026, 6, 4),    # Corpus Christi
    datetime.date(2026, 9, 7),    # Independencia
    datetime.date(2026, 10, 12),  # Nossa Senhora Aparecida
    datetime.date(2026, 11, 2),   # Finados
    datetime.date(2026, 11, 15),  # Proclamacao da Republica
    datetime.date(2026, 11, 20),  # Consciencia Negra
    # FERIADO MUNICIPAL, o primeiro desta lista -- ela confirmou em 11/12:
    # *"Dia 10 e feriado municipal"*, e no mesmo recado mandou somar 09 e
    # 10/12 num bloco so, *"igual do fim de semana"*. E 10/12 e o aniversario
    # de Londrina, onde esta a maior parte da rede.
    #
    # Ate aqui a lista so tinha nacional, com a nota de que municipal entraria
    # *"quando ela confirmar quais param a liquidacao"*. Confirmou.
    datetime.date(2026, 12, 10),  # Aniversario de Londrina (municipal)
    datetime.date(2026, 12, 25),  # Natal
    # 24 e 31/12 NAO SAO FERIADO, mas nao liquidam -- entraram em 28/12.
    #
    # 24/12: medido no proprio dado dela. O voucher de 23/12 veio
    # R$ 23.154,60 contra R$ 12.701,49 do modelo (-45,14%); com 24/12 parado,
    # e SO com isso (beta e k intactos), o modelo da R$ 22.117,63, erro de
    # -4,48%. Ou seja, o D+15 que caia em 24/12 nao esperou: a operadora pagou
    # na vespera, que e o que `util_anterior()` ja faz em dia parado.
    # Ela confirmou o lado da operacao em 28/12: *"dia 24 nao teve
    # expediente"*, e o Cloudyf daquele dia vem com zero cupom.
    #
    # 31/12: Febraban -- nao ha atendimento nem compensacao bancaria, nem TED.
    # O ultimo dia de expediente completo de 2026 e 30/12. Isso joga o cartao
    # de 30/12 para 04/01, porque 01/01 e feriado e 02 e 03 sao fim de semana.
    datetime.date(2026, 12, 24),
    datetime.date(2026, 12, 31),
    datetime.date(2027, 1, 1),
}


def dia_parado(data):
    """Fim de semana ou feriado: nao ha liquidacao."""
    return data.weekday() >= 5 or data in FERIADOS


def proximo_util(data):
    """Sabado, domingo e feriado nao tem credito: joga para o proximo util."""
    while dia_parado(data):
        data += datetime.timedelta(days=1)
    return data


def util_anterior(data):
    """O dia util imediatamente ANTES de `data` (ou ela mesma, se for util)."""
    while dia_parado(data):
        data -= datetime.timedelta(days=1)
    return data


# ---------------------------------------------------------------------------
# O VOUCHER: DE D+30 PARA D+15, COM DATA DE CORTE
#
# O Decreto 12.712/2025 encurtou o repasse do vale de 30 para 15 dias corridos,
# e a virada apareceu no realizado antes de qualquer aviso. Medido contra o
# caderno (63 dias, 08/09 a 09/11) e o historico_realizado.csv:
#
#   03/11  fecha com a perna de 30 dias SOZINHA        +1,81%
#   04/11  so fecha com as DUAS pernas                 +1,76%
#   05/11  so fecha com as DUAS pernas                 +1,05%
#   06/11  nao fecha com nenhuma das duas             -46,62%
#
# O unico parametro do modelo e a data de corte -- venda ate VOUCHER_CORTE paga
# em 30 dias, dai em diante em 15 -- e o erro tem um minimo unico e agudo em
# 19/10/2026: um dia para tras ou para frente e o ajuste desmonta.
#
# A consequencia e automatica e nao exige segunda mudanca: a ultima venda de
# 30 dias (19/10) cai em 18/11, entao de 19/11 em diante so existe a perna de
# 15 dias. O periodo de fluxo dobrado e 03/11 a 18/11.
#
# CONFIRMADO NO MESMO DIA PELO EXTRATO DA ALELO: a taxa real medida em 2.137
# transacoes e 3,6001% (bruto 115.584,62 / liquido 111.423,45), e o prazo e
# D+15 corrido rolando para o proximo dia util -- liquida_voucher_em() reproduz
# 1.522 de 1.522 transacoes da maquininha fisica. Ou seja: VOUCHER_PRAZO_NOVO
# e o proximo_util() estao CERTOS, nao mexer. O que sobra de erro e (a) o vale
# usado DENTRO do iFood, que o Cloudfy poe em PAGAMENTO ONLINE e vale +31% em
# cima da venda fisica, e (b) o prazo das outras tres operadoras, ainda nao
# medido. Ver CLAUDE.md, "O EXTRATO DA ALELO CHEGOU".
#
# A TAXA FOI MEXIDA EM 07/12, e so ela: 6,90% -> 3,60%, o teto legal. O que
# autorizou foi a janela de 14 dias (03 a 19/11 e 04/12), onde o modelo fica
# curto mesmo com taxa ZERO -- entao baixar a taxa nao corre o risco de
# "dois erros que se anulam" que segurava a mudanca antes: os dois erros
# apontam para o mesmo lado. Ver o comentario de TAXA_VOUCHER.
#
# O QUE CONTINUA EM ABERTO e a JANELA. Com taxa 0 o modelo ainda fica 4,18%
# curto em 14 dias, ou seja faltam dias apontados. E no regime de uma perna so
# (19/11 em diante) ele aponta cerca de METADE: 19/11 previu 7.223,52 e
# entraram 20.582,22; 04/12 previu 8.616,33 e entraram 17.817,22. Dois pontos
# nao fazem um lag -- NAO ajustar por tentativa. So o extrato de uma operadora
# com a data da venda ao lado da data do credito resolve.
VOUCHER_PRAZO = 30
VOUCHER_PRAZO_NOVO = 15
VOUCHER_CORTE = datetime.date(2026, 10, 19)

# A VESPERA DE DIA PARADO ANTECIPA (21/12) -- pedido dela: *"quero que ajuste o
# voucher por enquanto. [...] Esse e o maior furo quando a gente olha o dia a
# dia de previsao, mesmo que o dinheiro esteja em outro dia. Eu preciso saber
# que naquele dia vai cair x e cair"*.
#
# Com a janela 07 a 18/12 fechada inteira (nove dias uteis medidos), o erro do
# voucher se separa em dois:
#
#   1. DISTRIBUICAO. Parte do vale cujo D+15 cai em sabado, domingo ou feriado
#      e paga no dia util ANTERIOR, nao no seguinte. O mecanismo ja estava
#      escrito aqui em 23/11 (*"a sexta e o dia que vaza, e a segunda e onde
#      ele deveria estar"*) -- veio antes do dado que o confirma, entao nao e
#      ajuste circular. Em 23/11 testei antecipar TUDO (beta = 1, erra 82,8%) e
#      so o sabado; o parcial nunca tinha sido testado, e nem podia, porque
#      faltavam a perna do vale do iFood e a taxa de 3,60%.
#
#      beta  erro medio/dia   pior dia   vies na soma
#      0,00      28,6%          77,2%       +17,0%
#      0,10      17,7%          36,3%       +11,8%
#      0,20      12,2%          36,3%        +7,1%
#      0,30      14,0%          36,3%        +2,8%
#      1,00      82,8%         305,6%       -19,9%
#
#      Leave-one-out: o beta otimo fica em 0,20 ou 0,25 tirando qualquer um dos
#      11 dias medidos. Nao e um ponto segurando o ajuste.
#
#   2. NIVEL. Os quatro dias da janela SEM nenhum dia parado no caminho (08,
#      15, 16 e 17/12) -- onde o beta nao mexe em nada -- dao 1,1395. Nao e a
#      taxa: com taxa ZERO o modelo ainda ficaria ~9,6% abaixo do bruto
#      vendido. Chega mais dinheiro do que o caderno tem nas fontes apontadas,
#      e a causa NAO tem nome ainda.
#
# VOUCHER_CALIBRA e calibracao declarada, nao taxa -- por isso ele e constante
# propria e NUNCA entra em TAXA_VOUCHER, que esta provada em duas operadoras
# (Alelo 3,6001% em 2.137 transacoes, VR 3,5991% em 10 dias). E a mesma regra
# de 04/12 sobre nao enfiar residuo em parametro que se sabe certo.
#
# Os dois juntos levam o erro medio por dia de 28,6% para 8,8%, e o pior dia de
# 77,2% para 27,3%. Valem da previsao de 22/12 em diante -- NADA e reprocessado
# para tras: o historico_previsao.csv guarda o que foi mandado.
#
# QUANDO MEXER: so com janela fechada nova (uma sequencia de dias uteis
# contiguos de realizado), refazendo a medida inteira. Nao reajustar por um dia
# solto -- em 21/12 de manha, com 6 dias, o melhor multiplicador sozinho era
# 1,3445; o 14/12 (o primeiro dia da serie a vir ABAIXO do modelo) derrubou
# para 1,19 e mostrou que multiplicador sozinho nao resolve.
VOUCHER_ANTECIPA = 0.20
VOUCHER_CALIBRA = 1.07


def liquida_voucher_em(venda, corte=VOUCHER_CORTE):
    """Quando cai o voucher vendido em `venda`. Dia parado acumula."""
    prazo = VOUCHER_PRAZO if venda <= corte else VOUCHER_PRAZO_NOVO
    return proximo_util(venda + datetime.timedelta(days=prazo))


def pesos_do_voucher(dia_previsto, corte=VOUCHER_CORTE,
                     antecipa=None):
    """Os dias de venda que liquidam em `dia_previsto`, e COM QUE PESO.

    Sem `antecipa` (ou com 0) cada dia entra inteiro, como antes. Com
    `antecipa` = beta, o vale cujo D+15 cai em dia parado se divide: beta no
    dia util ANTERIOR e (1 - beta) no proximo util. Ver o bloco de
    VOUCHER_ANTECIPA.

    Varre o calendario, nao o caderno: assim os dias que FALTAM no caderno
    aparecem como aviso em vez de sumirem calados da previsao.
    """
    beta = VOUCHER_ANTECIPA if antecipa is None else antecipa
    alvo = datetime.datetime.strptime(dia_previsto, '%d/%m/%Y').date()
    pesos = {}
    for atras in range(VOUCHER_PRAZO_NOVO - 10, VOUCHER_PRAZO + 11):
        venda = alvo - datetime.timedelta(days=atras)
        prazo = VOUCHER_PRAZO if venda <= corte else VOUCHER_PRAZO_NOVO
        bruto = venda + datetime.timedelta(days=prazo)
        if not dia_parado(bruto):
            if bruto == alvo:
                pesos[venda] = 1.0
            continue
        if beta and util_anterior(bruto) == alvo:
            pesos[venda] = pesos.get(venda, 0.0) + beta
        if proximo_util(bruto) == alvo:
            pesos[venda] = pesos.get(venda, 0.0) + (1.0 - beta)
    return OrderedDict((d.strftime('%d/%m/%Y'), p)
                       for d, p in sorted(pesos.items()) if p > 0)


def vendas_do_voucher(dia_previsto, corte=VOUCHER_CORTE, antecipa=None):
    """So os dias, sem o peso -- ver pesos_do_voucher()."""
    return list(pesos_do_voucher(dia_previsto, corte, antecipa))


def entrada_do_titulo(vencimento, forma='BOLETO'):
    """Quando o dinheiro de um titulo a prazo cai, pela forma de pagamento.

    Boleto compensa em D+1 (entrada_do_boleto). Pix cai NA HORA, inclusive em
    fim de semana. TED cai no mesmo dia, mas so em dia util. Ela passou o
    calendario de outubro em 06/10 com as tres formas misturadas, e tratar
    tudo como boleto jogava 42% do valor um dia para a frente.

    DIA PARADO SEGURA O PIX -- FERIADO E FIM DE SEMANA. O trilho do Pix nao
    para, mas quem manda o Pix e o financeiro da empresa que paga, e nesses
    dias ele esta fechado. Ela apontou o feriado em 19/11, com os titulos das
    empresas do grupo vencendo na sexta 20/11 (Consciencia Negra): "se vence
    dia 20 ela vai pagar na segunda". Ficou escrito aqui que o mesmo argumento
    valia igual para o sabado e que era para perguntar antes de assumir --
    perguntei em 21/12, com o MEL de R$ 17.280,85 vencendo no sabado 20/12, e
    a resposta foi "dia 20, vai pro proximo dia util". Entao Pix e TED passam
    a ser a mesma regra: cai no proprio dia se for util, senao no proximo.
    Isso desfaz a parte de fim de semana da decisao dela de 06/10.
    """
    forma = (forma or 'BOLETO').strip().upper()
    venc = datetime.datetime.strptime(vencimento, '%d/%m/%Y').date()
    if forma in ('PIX', 'TED'):
        return proximo_util(venc)
    return entrada_do_boleto(vencimento)


def entrada_do_boleto(vencimento):
    """Quando o dinheiro do boleto cai, a partir da data de vencimento.

    Vencimento no fim de semana so e pago no proximo dia util -- ela confirmou
    em 21/09, com os titulos que venceram no domingo 20/09: pagam na segunda e
    cai na terca. Dai vale a compensacao de D+1, que tambem pula o fim de
    semana.
    """
    venc = datetime.datetime.strptime(vencimento, '%d/%m/%Y').date()
    pago = proximo_util(venc)
    return proximo_util(pago + datetime.timedelta(days=A_PRAZO_COMPENSACAO))


def ler_historico(caminho):
    """Le o historico de Pix por dia: {dd/mm/aaaa: (diurno, madrugada)}."""
    if not os.path.exists(caminho):
        return OrderedDict()
    historico = OrderedDict()
    with open(caminho, encoding='utf-8') as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if not linha or linha.upper().startswith('DATA'):
                continue
            partes = linha.split(';')
            if len(partes) < 3:
                continue
            venda = to_float(partes[4]) if len(partes) > 4 and partes[4].strip() else 0.0
            historico[partes[0].strip()] = (to_float(partes[1]), to_float(partes[2]), venda)
    return OrderedDict(sorted(historico.items(),
                              key=lambda i: datetime.datetime.strptime(i[0], '%d/%m/%Y')))


def gravar_historico(caminho, historico, novos):
    """Acrescenta (ou corrige) os dias desta rodada e regrava o arquivo."""
    historico = OrderedDict(historico)
    historico.update(novos)
    ordenado = sorted(historico.items(),
                      key=lambda i: datetime.datetime.strptime(i[0], '%d/%m/%Y'))
    with open(caminho, 'w', encoding='utf-8') as arquivo:
        arquivo.write('DATA;DIURNO;MADRUGADA;TOTAL;VENDA DO DIA;% DA VENDA\n')
        for dia, valores in ordenado:
            diurno, madrugada = valores[0], valores[1]
            venda = valores[2] if len(valores) > 2 else 0.0
            pix = diurno + madrugada
            fatia = brl(pix / venda * 100) if venda else ''
            arquivo.write(f'{dia};{brl(diurno)};{brl(madrugada)};{brl(pix)};'
                          f'{brl(venda) if venda else ""};{fatia}\n')
    return OrderedDict(ordenado)


def mediana(valores):
    ordem = sorted(valores)
    meio = len(ordem) // 2
    if not ordem:
        return 0.0
    return ordem[meio] if len(ordem) % 2 else (ordem[meio - 1] + ordem[meio]) / 2


def liquida_pix_em(calendario):
    """Em que dia o Pix vendido nesse dia de calendario cai.

    Pix e D+0, mas NAO cai em fim de semana: sabado e domingo so entram na
    segunda, juntos com a propria segunda.
    """
    return proximo_util(calendario)


def dias_do_pix(alvo):
    """Quais dias de CALENDARIO liquidam no dia alvo -- [] se nada liquida."""
    if alvo.weekday() >= 5:            # sabado e domingo nao recebem Pix
        return []
    if alvo.weekday() == SEGUNDA:      # segunda carrega o fim de semana
        return [alvo - datetime.timedelta(days=2),
                alvo - datetime.timedelta(days=1), alvo]
    return [alvo]


def pix_do_calendario(historico, dia, estimativa=None):
    """O Pix vendido num dia de CALENDARIO: a madrugada do dia anterior no
    Cloudfy (que ja e hoje no relogio) mais o resto do dia.

    Devolve (valor, tem_estimativa).
    """
    anterior = (dia - datetime.timedelta(days=1)).strftime('%d/%m/%Y')
    madrugada = historico.get(anterior, (0.0, 0.0))[1]
    chave = dia.strftime('%d/%m/%Y')
    if chave in historico:
        return madrugada + historico[chave][0], False
    return madrugada + (estimativa or 0.0), True


def fatia_do_pix(historico, fora=()):
    """A fatia que o Pix costuma ser da venda do dia -- mediana do historico."""
    fatias = [(v[0] + v[1]) / v[2] for d, v in historico.items()
              if d not in fora and len(v) > 2 and v[2]]
    return mediana(fatias) if fatias else None


def dia_anomalo(historico, dia, faixa):
    """O Pix daquele dia fugiu da fatia habitual da venda?

    Dia de instabilidade nao serve de base para estimar: em 22/09 o Pix foi
    4,97% da venda e em 23/09 1,75%, contra ~9,5% de sempre. Deixar esses dias
    na mediana puxa a previsao para baixo por um motivo que ja passou.
    """
    v = historico.get(dia)
    if not faixa or not v or len(v) < 3 or not v[2]:
        return False
    return abs((v[0] + v[1]) / v[2] / faixa - 1) > PIX_DESVIO_ALERTA


def estimar_pix(historico, alvo):
    """Quanto de Pix a operacao deve vender no dia ALVO (fora a madrugada).

    Pix liquida no mesmo dia, entao a previsao de hoje precisa do Pix de hoje
    -- que ainda nao aconteceu. A mediana do MESMO DIA DA SEMANA e o melhor
    palpite: segunda nao parece com sabado, e o mesmo dia da semana repete com
    1% a 5% de diferenca de um mes para o outro.

    Os dias de instabilidade ficam FORA da conta -- eles medem um problema de
    operacao, nao o habito do cliente.

    Devolve (valor, quantas amostras, criterio) ou (None, 0, '') sem historico.
    """
    if not historico:
        return None, 0, ''
    faixa = fatia_do_pix(historico)
    dias = [(datetime.datetime.strptime(d, '%d/%m/%Y').date(), v[0], d)
            for d, v in historico.items()]
    dias = [(d, v) for d, v, chave in dias
            if d < alvo and not dia_anomalo(historico, chave, faixa)]
    if not dias:
        return None, 0, ''
    dias.sort(key=lambda i: i[0])

    SEMANAS = [nome for nome in ('segunda', 'terca', 'quarta', 'quinta',
                                 'sexta', 'sabado', 'domingo')]
    mesmo_dia = [v for d, v in dias if d.weekday() == alvo.weekday()][-PIX_AMOSTRAS:]
    if mesmo_dia:      # uma amostra do mesmo dia ja vale mais que sete dias mistos
        quantos = len(mesmo_dia)
        nome = SEMANAS[alvo.weekday()] + ('s' if quantos > 1 else '')
        return (mediana(mesmo_dia), quantos,
                f'mediana de {quantos} {nome}' if quantos > 1 else f'a unica {nome} do historico')
    ultimos = [v for _d, v in dias][-7:]
    return (mediana(ultimos), len(ultimos),
            f'mediana dos ultimos {len(ultimos)} dias (sem {SEMANAS[alvo.weekday()]} '
            f'no historico)')


def ler_arrasto(caminho):
    """Le o arquivo de vendas depois do corte que ficaram para o dia seguinte."""
    if not os.path.exists(caminho):
        return []
    registros = []
    with open(caminho, encoding='utf-8') as arquivo:
        for numero, linha in enumerate(arquivo, 1):
            linha = linha.strip()
            if not linha or linha.upper().startswith('DATA DE ENTRADA'):
                continue
            partes = linha.split(';')
            if len(partes) < 4:
                print(f'AVISO: linha {numero} de {caminho} ignorada: {linha!r}',
                      file=sys.stderr)
                continue
            registros.append({'entrada': partes[0].strip(), 'forma': partes[1].strip(),
                              'valor': to_float(partes[2]), 'origem': partes[3].strip(),
                              'corte': partes[4].strip() if len(partes) > 4 else HORA_CORTE})
    return registros


def gravar_arrasto(caminho, registros, origem, porforma, datas, corte):
    """Regrava o arquivo trocando as linhas desta origem -- rodar duas vezes
    o mesmo dia nao pode dobrar o valor.

    'datas' diz em que dia cada forma entra: o cartao e D+1, o Pix e D+0 e
    por isso cai ja no proprio dia previsto.
    """
    mantidos = [r for r in registros if r['origem'] != origem]
    novos = [{'entrada': datas[forma], 'forma': forma, 'valor': valor,
              'origem': origem, 'corte': corte}
             for forma, valor in porforma.items() if valor]
    todos = mantidos + novos
    todos.sort(key=lambda r: (datetime.datetime.strptime(r['entrada'], '%d/%m/%Y'),
                              r['forma']))
    with open(caminho, 'w', encoding='utf-8') as arquivo:
        arquivo.write('DATA DE ENTRADA;FORMA;VALOR;ORIGEM;CORTE\n')
        for r in todos:
            arquivo.write(f'{r["entrada"]};{r["forma"]};{brl(r["valor"])};'
                          f'{r["origem"]};{r["corte"]}\n')
    return novos


def ler_ifood_descontos(entradas):
    """--ifood-desconto [ROTULO=]VALOR -> [(rotulo, valor, aproximado)].

    Um ~ na frente do valor marca estimativa, e o texto sai com o ~ junto.
    """
    saida = []
    for bruto in entradas:
        rotulo, _, valor = bruto.rpartition('=')
        valor = valor.strip()
        aprox = valor.startswith('~')
        valor = valor.lstrip('~')
        try:
            numero = to_float(valor) if ',' in valor else float(valor)
        except Exception:
            raise SystemExit(f'ERRO: nao entendi o valor em --ifood-desconto {bruto!r}.')
        saida.append((rotulo.strip() or 'Retido', numero, aprox))
    return saida


def calcular_entrada(agrupado, agrupado_anterior, titulos, dia_previsto,
                     ifood=None, override=None, liquido=True,
                     ifood_manual=None, ifood_entra=True, arrasto=None,
                     pix=None, ifood_descontos=None, ifood_retidos=None,
                     voucher_ifood=0.0, calibra_voucher=VOUCHER_CALIBRA):
    """Monta as parcelas da entrada prevista.

    vendas   -> credito + debito do periodo atual (cartao, D+1)
    pix      -> Pix do PROPRIO dia previsto (D+0): a madrugada ja vendida mais
                a estimativa do resto do dia
    voucher  -> voucher do mesmo periodo do mes anterior (D+30)
    ifood    -> repasse do iFood, so quando a data prevista e QUARTA

    Com liquido=True (padrao) cartao, voucher e a estimativa de iFood saem
    liquidos das taxas. A venda a prazo sai bruta (boleto, sem adquirente).
    a_prazo  -> boletos que venceram no dia anterior (compensam em D+1).
                Decisao dela em 02/10: B2B e venda a prazo sao a MESMA coisa,
                a iKI e so mais um cliente da tabela -- nao ha parcela
                separada de B2B.
    """
    # boleto compensa em D+1 do pagamento, e vencimento em fim de semana so e
    # pago na segunda
    alvo = datetime.datetime.strptime(dia_previsto, '%d/%m/%Y').date()
    vencendo = [t for t in titulos
                if entrada_do_titulo(t['vencimento'], t.get('forma')) == alvo]

    # detalhe por forma, para poder auditar bruto -> taxa -> liquido
    formas_do_dia = FORMAS_CARTAO if pix else CARTAO_E_PIX
    detalhe = []
    for forma in formas_do_dia:
        bruto = agrupado.get(forma, 0.0)
        taxa = TAXAS.get(forma, 0.0) if liquido else 0.0
        detalhe.append((forma, bruto, taxa, bruto * (1 - taxa)))

    # valor informado na mao ja vem liquido: taxa zero, sem bruto de referencia
    if ifood_manual:
        taxa_ifood, ifood_bruto = 0.0, None
        ifood_valor = sum(valor for _, valor in ifood_manual)
    else:
        taxa_ifood, ifood_bruto = (taxa_efetiva_ifood() if liquido else 0.0), ifood
        ifood_valor = None if ifood is None else (liquido_ifood(ifood) if liquido else ifood)

    # DECISAO DELA, 14/10: no TOTAL do dia entra o REPASSE PREVISTO, nao o
    # liquido. A Amanda olha primeiro o que entrou e so depois os descontos,
    # que ficam abertos no bloco do iFood logo abaixo. O retido e segurado
    # antes do credito e a parcela do emprestimo e debitada a parte, depois --
    # por isso os dois nao pertencem a linha de entrada.
    # O RETIDO SAI DO TOTAL; os outros descontos ficam. O retido e segurado
    # antes do credito, entao aquele dinheiro nunca chega na conta e nao
    # pertence a linha de entrada do dia. Ja a taxa de antecipacao e a parcela
    # do emprestimo sao debitadas depois: passam pela conta e continuam dentro
    # do total.
    #
    # Ela confirmou isso em 28/10, depois de uma ida e volta no mesmo dia
    # ("o total tambem tem que ser o cheio" / "desculpa, o texto tem que ser
    # sem o retido mesmo, vc tava certo"). NAO mexer nisso de novo sem ela
    # pedir com essas palavras.
    ifood_descontos = ifood_descontos or []
    ifood_retidos = ifood_retidos or []
    ifood_bruto_repasse = ifood_valor
    ifood_na_conta = ifood_valor
    if ifood_valor is not None and ifood_retidos:
        ifood_na_conta = ifood_valor - sum(r[1] for r in ifood_retidos)
    ifood_liquido = ifood_na_conta
    if ifood_na_conta is not None and ifood_descontos:
        ifood_liquido = ifood_na_conta - sum(d[1] for d in ifood_descontos)
    # arrasto: vendas depois do corte da meia-noite do dia anterior, que
    # liquidam junto com hoje
    detalhe_arrasto = []
    for forma, bruto in (arrasto or []):
        taxa = TAXAS.get(forma, 0.0) if liquido else 0.0
        detalhe_arrasto.append((forma, bruto, taxa, bruto * (1 - taxa)))

    pix = pix or {}
    taxa_pix = TAXAS.get(FORMA_PIX, 0.0) if liquido else 0.0
    pix_bruto = sum(valor for _dia, valor, _est in pix.get('parcelas', []))

    entrada = {
        'vendas': sum(item[3] for item in detalhe),
        'pix': (pix_bruto * (1 - taxa_pix)) if pix else None,
        'pix_parcelas': pix.get('parcelas', []),
        'pix_criterio': pix.get('criterio', ''),
        'taxa_pix': taxa_pix,
        'detalhe_vendas': detalhe,
        'pos_meia_noite': (sum(item[3] for item in detalhe_arrasto)
                           if detalhe_arrasto else None),
        'detalhe_arrasto': detalhe_arrasto,
        'ifood_bruto': ifood_bruto,
        'taxa_ifood': taxa_ifood,
        'ifood_manual': ifood_manual or [],
        # duas pernas, a mesma taxa e o mesmo prazo: a maquininha (o caderno
        # de FORMAS_VOUCHER) e o vale gasto dentro do iFood (voucher_ifood.csv)
        'voucher': ((sum(agrupado_anterior.get(f, 0.0) for f in FORMAS_VOUCHER)
                     + voucher_ifood)
                    * (1 - (TAXA_VOUCHER if liquido else 0.0))
                    * calibra_voucher
                    if agrupado_anterior is not None else None),
        'voucher_ifood': (voucher_ifood * (1 - (TAXA_VOUCHER if liquido else 0.0))
                          * calibra_voucher
                          if agrupado_anterior is not None else None),
        'taxa_voucher': TAXA_VOUCHER if liquido else 0.0,
        'calibra_voucher': calibra_voucher,
        # DECISAO DELA, 05/11: no total do dia entra o LIQUIDO do iFood, nao o
        # que entra na conta. *"para o ifood, nos proximos vc coloca o ifood
        # liquido na linha das entradas tabom. Dai embaixo vc faz o bloco do
        # ifood destacando cada entrada e saida dele, como ja faz. No dessa
        # semana por exemplo, os 326 entraria ali no entrada prevista"*
        'ifood': ifood_liquido,                # o que entra no total do dia
        'ifood_na_conta': ifood_na_conta,      # repasse menos retido
        'ifood_repasse_bruto': ifood_bruto_repasse,
        'ifood_liquido': ifood_liquido,        # o que sobra depois dos descontos
        'ifood_descontos': ifood_descontos,
        'ifood_retidos': ifood_retidos,
        'a_prazo': sum(t['valor'] for t in vencendo) if vencendo else None,
        'titulos_a_prazo': vencendo,
        'vencimento_a_prazo': ', '.join(sorted({t['vencimento'] for t in vencendo})),
        # OBS da tabela: nota curta que acompanha o titulo ("reagendado de terca").
        # Vai para o texto porque quem le precisa saber por que o dia esta diferente.
        'obs_a_prazo': ', '.join(sorted({t['obs'] for t in vencendo if t.get('obs')})),
    }
    if override:
        entrada.update({k: v for k, v in override.items() if k in PARCELAS})
    # Na segunda o iFood e so previa do que cai na quarta: sai do total.
    if not ifood_entra:
        # previa: fica FORA do total, entao mostra o que vai sobrar de fato
        entrada['ifood_previa'] = entrada['ifood_liquido']
        entrada['ifood'] = None
    else:
        entrada['ifood_previa'] = None

    entrada['total'] = sum(entrada[p] for p in PARCELAS if entrada[p] is not None)
    return entrada


DIA_SEMANA = ('segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado',
              'domingo')


def rotulo_dias_pix(dias):
    """'de sábado, domingo e segunda' -- quando a segunda carrega o fim de
    semana, quem le na ponta precisa saber que sao tres dias."""
    nomes = [DIA_SEMANA[d.weekday()] for d in dias]
    return 'de ' + ', '.join(nomes[:-1]) + ' e ' + nomes[-1]


def previsto_por_forma(entrada):
    """Quanto cada forma deve entrar, como o texto mostra: cartao e Pix do
    periodo mais o arrasto da madrugada, somados na propria forma."""
    por_forma = OrderedDict()
    for forma, _bruto, _taxa, liq in entrada['detalhe_vendas']:
        por_forma[forma] = por_forma.get(forma, 0.0) + liq
    for forma, _bruto, _taxa, liq in entrada.get('detalhe_arrasto') or []:
        por_forma[forma] = por_forma.get(forma, 0.0) + liq
    if entrada.get('pix'):
        por_forma[FORMA_PIX] = por_forma.get(FORMA_PIX, 0.0) + entrada['pix']
    return por_forma


def gravar_previsao(caminho, dia_previsto, entrada):
    """Grava (ou regrava) a previsao do dia, parcela a parcela.

    Uma linha por forma, com os mesmos numeros que vao no texto, para casar
    direto com o fechamento de caixa que ela manda depois.
    """
    linhas, vistos = [], False
    if os.path.exists(caminho):
        with open(caminho, newline='', encoding='utf-8') as arquivo:
            leitor = csvmod.reader(arquivo, delimiter=";")
            next(leitor, None)
            linhas = [l for l in leitor if l and l[0] != dia_previsto]
            vistos = True
    novas = []
    for forma, liq in previsto_por_forma(entrada).items():
        if liq:
            novas.append([dia_previsto, SLUG_FORMA.get(forma, forma), f'{liq:.2f}'])
    for parcela in ('voucher', 'ifood', 'a_prazo'):
        if entrada.get(parcela):
            novas.append([dia_previsto, parcela, f'{entrada[parcela]:.2f}'])
    novas.append([dia_previsto, 'total', f'{entrada["total"]:.2f}'])
    with open(caminho, 'w', newline='', encoding='utf-8') as arquivo:
        escritor = csvmod.writer(arquivo, delimiter=";")
        escritor.writerow(['DATA', 'PARCELA', 'PREVISTO'])
        escritor.writerows(linhas + novas)
    return len(novas), vistos


def montar_texto(dias_usados, total, entrada, dia_previsto, notas=()):
    """Texto pronto para colar no WhatsApp.

    So entram no texto as parcelas que tem numero. O que falta sai no console,
    para nao mandar "[PREENCHER]" para a diretoria.

    `notas` sai como rodape, em italico, depois de tudo: e para o dia que foge
    do normal e precisa de uma linha de explicacao junto do numero. Pedido dela
    em 23/11, quando a BIGG'S 07 apareceu com o fim de semana quase zerado no
    PDV novo e ela mandou compilar assim mesmo.
    """
    primeiro, ultimo = dias_usados[0], dias_usados[-1]

    if primeiro == ultimo:
        cabecalho = f'📊 *VENDA BRUTA DO DIA | {primeiro[:5]}*'
        referencia = 'do dia'
    else:
        cabecalho = f'📊 *VENDA BRUTA | {primeiro[:5]} a {ultimo[:5]}*'
        referencia = 'do período'

    partes = [cabecalho, '', f'R$ {brl(total)}', '',
              f'💰 *ENTRADA PREVISTA PRO DIA {dia_previsto[:5]}*', '',
              f'*R$ {brl(entrada["total"])}*', '']

    # a madrugada do dia anterior entra somada a forma dela: em linha separada
    # confunde quem le na ponta. A memoria de calculo fica no console.
    por_forma = previsto_por_forma(entrada)
    for forma, liq in por_forma.items():
        if not liq:
            continue
        rotulo = ROTULO_TEXTO.get(forma, forma.title())
        quando = referencia
        if forma == FORMA_PIX:
            # o Pix de um dia so le igual as outras formas ("do dia"); na
            # segunda, que carrega o fim de semana, os tres dias sao nomeados
            dias_pix = [d for d, _v, _e in entrada.get('pix_parcelas') or []]
            if len(dias_pix) > 1:
                quando = rotulo_dias_pix(dias_pix)
        partes.append(f'· R$ {brl(liq)} de {rotulo} {quando};')

    if entrada['voucher'] is not None:
        partes.append(f'· R$ {brl(entrada["voucher"])} de recebimento de períodos '
                      f'anteriores (Voucher);')

    if entrada['ifood'] is not None:
        janela = entrada['janela_ifood']
        referencia = (f', referente a {janela[0]:%d/%m} a {janela[1]:%d/%m}'
                      if janela else '')
        partes.append(f'· R$ {brl(entrada["ifood"])} de repasse do iFood'
                      f'{referencia};')

    if entrada['a_prazo'] is not None:
        quantos = len(entrada['titulos_a_prazo'])
        venc = entrada.get('vencimento_a_prazo', dia_previsto)
        # `venc` pode trazer VARIAS datas separadas por virgula. Cortar em
        # [:5] mostrava so a primeira, e o dia inteiro saia rotulado com um
        # vencimento que nao era de todos os titulos -- e a tag de OBS de um
        # deles parecia valer para a linha toda (a queixa dela de 15/12).
        datas = ', '.join(d.strip()[:5] for d in venc.split(',') if d.strip())
        obs = entrada.get('obs_a_prazo') or ''
        nota = f' — {obs}' if obs else ''
        partes.append(f'· R$ {brl(entrada["a_prazo"])} de vendas a prazo com '
                      f'vencimento em {datas or venc[:5]} ({quantos} títulos){nota};')

    partes[-1] = partes[-1].rstrip(';') + '.'  # a ultima linha fecha com ponto

    # O bloco do iFood abre a conta do repasse: faturamento da semana, o que o
    # iFood retem e o que sobra. Na segunda e previa e fica FORA do total (o
    # dinheiro so entra na quarta); na quarta o valor ja esta na linha acima,
    # e o bloco so mostra de onde ele veio.
    valor_ifood = entrada.get('ifood_previa')
    ja_no_total = valor_ifood is None
    if ja_no_total and entrada.get('ifood') is not None:
        # na quarta o total leva o repasse cheio; aqui sai o que sobra
        valor_ifood = entrada.get('ifood_liquido')
    tem_memoria = (entrada.get('ifood_faturado') or entrada.get('ifood_descontos')
                   or entrada.get('ifood_retidos'))
    if valor_ifood is not None and tem_memoria:
        janela = entrada['janela_ifood']
        partes += ['', f'🛵 *IFOOD — SEMANA {janela[0]:%d/%m} A {janela[1]:%d/%m}*', '']
        if entrada.get('ifood_faturado'):
            partes.append(f'· Faturamento: R$ {brl(entrada["ifood_faturado"])}')
        retidos = entrada.get('ifood_retidos') or []
        descontos = entrada.get('ifood_descontos') or []
        if retidos or descontos:
            partes.append(f'· Repasse previsto: R$ {brl(entrada["ifood_repasse_bruto"])}')
            for linha in list(retidos) + list(descontos):
                rotulo, valor = linha[0], linha[1]
                # valor com ~ no comando sai com ~ no texto: e estimativa
                til = '~' if len(linha) > 2 and linha[2] else ''
                # valor NEGATIVO e credito: ele soma, e o texto tem de dizer
                # isso. Serve para a ponta que ENTRA (loja de 30 dias que
                # completa o prazo hoje, subsidio do iFood).
                sinal, mostrar = ('−', valor) if valor >= 0 else ('+', -valor)
                partes.append(f'· {rotulo}: {sinal}{til}R$ {brl(mostrar)}')
        # na quarta o numero ja e o liquido que sobra; na segunda ainda e previa
        rotulo_sobra = ('Líquido de recebimento' if ja_no_total
                        else 'Previsão de recebimento')
        partes.append(f'· {rotulo_sobra}: *R$ {brl(valor_ifood)}*')
        if ja_no_total:
            # nao e parcela nova: e a abertura da linha que ja entrou no total.
            # O total leva o LIQUIDO, ja abatido de tudo -- o bloco acima e a
            # memoria de calculo dele.
            if retidos or descontos:
                partes.append(f'· Entra hoje, {entrada["data_repasse"]:%d/%m}. '
                              f'No total acima está o líquido, '
                              f'R$ {brl(entrada["ifood"])}; '
                              f'o bloco acima abre a conta.')
            else:
                partes.append(f'· Entra hoje, {entrada["data_repasse"]:%d/%m}, '
                              f'e já está no total acima.')
        else:
            partes.append(f'· Entra na quarta, {entrada["data_repasse"]:%d/%m}'
                          f' — fica fora do total acima.')

    notas = [n.strip() for n in notas if n and n.strip()]
    if notas:
        partes.append('')
        partes.append('—')
        for nota in notas:
            partes.append(f'_{nota}_')

    return '\n'.join(partes) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pdf', metavar='ARQUIVO',
                        help='PDF de vendas por forma de pagamento ou o xlsx '
                             'de cupons (do xlsx sai tambem o corte da madrugada)')
    parser.add_argument('--dia', help='usar so este dia (dd/mm/aaaa); padrao: todos somados')
    parser.add_argument('--lojas-pix-tef', default=LOJAS_PIX_TEF_PADRAO,
                        help='caderno das lojas que ja estrearam o Pix de TEF '
                             f'(padrao: {LOJAS_PIX_TEF_PADRAO})')
    parser.add_argument('--saida', default='.', help='pasta de saida (padrao: atual)')
    parser.add_argument('--mes-anterior', dest='mes_anterior',
                        help='PDF do MESMO periodo do mes anterior, para o voucher D+30. '
                             'Sem ele, o script procura esses dias no historico_vendas.csv')
    parser.add_argument('--voucher-espelho', dest='voucher_espelho',
                        action='store_true',
                        help='volta ao modelo antigo do voucher: o espelho do periodo '
                             'um mes atras (D+30 para tudo)')
    parser.add_argument('--voucher-corte', dest='voucher_corte',
                        help='dd/mm/aaaa: venda ate essa data liquida em D+30, depois '
                             f'em D+15 (padrao: {VOUCHER_CORTE:%d/%m/%Y})')
    parser.add_argument('--voucher-antecipa', dest='voucher_antecipa', type=float,
                        help='fracao do vale cujo D+15 cai em dia parado que e paga '
                             'no dia util ANTERIOR em vez de rolar para o proximo '
                             f'(padrao: {VOUCHER_ANTECIPA:.2f}; 0 volta ao modelo '
                             'que so rolava para a frente)')
    parser.add_argument('--voucher-calibra', dest='voucher_calibra', type=float,
                        help='multiplicador de nivel do voucher, medido na janela '
                             f'fechada de 07 a 18/12 (padrao: {VOUCHER_CALIBRA:.2f}; '
                             '1 desliga)')
    parser.add_argument('--historico-vendas', dest='historico_vendas',
                        default=HISTORICO_VENDAS_PADRAO,
                        help='caderno dos dias ja vistos, de onde sai o voucher D+30 '
                             f'quando falta --mes-anterior (padrao: {HISTORICO_VENDAS_PADRAO})')
    parser.add_argument('--voucher-ifood', dest='voucher_ifood',
                        default=VOUCHER_IFOOD_PADRAO,
                        help='caderno do vale gasto DENTRO do iFood, por dia '
                             f'(padrao: {VOUCHER_IFOOD_PADRAO}); quem escreve e '
                             'o ler_pedidos_ifood.py')
    parser.add_argument('--sem-voucher-ifood', dest='sem_voucher_ifood',
                        action='store_true',
                        help='deixa a perna do vale do iFood de fora do voucher')
    parser.add_argument('--filiais-minimas', dest='filiais_minimas', type=int,
                        default=FILIAIS_MINIMAS,
                        help='abaixo disso o dia nao e gravado no caderno '
                             '(padrao %(default)s). Baixar so em dia de '
                             'fechamento legitimo, como 25/12')
    parser.add_argument('--sem-historico-vendas', dest='sem_historico_vendas',
                        action='store_true',
                        help='nao grava nem le o historico_vendas.csv nesta rodada')
    parser.add_argument('--historico-previsao', default=HISTORICO_PREVISAO_PADRAO,
                        help=f'caderno de previsoes, para medir o furo depois '
                             f'(padrao: {HISTORICO_PREVISAO_PADRAO})')
    parser.add_argument('--sem-historico-previsao', action='store_true',
                        help='nao grava a previsao do dia no caderno')
    parser.add_argument('--ifood', action='append', default=[], metavar='PDF',
                        help='PDF(s) cobrindo a semana seg-dom do repasse do iFood; '
                             'pode repetir a flag. So vale quando a data prevista e quarta')
    parser.add_argument('--ifood-valor', dest='ifood_valores', action='append',
                        default=[], metavar='[ROTULO=]VALOR',
                        help='repasse do iFood JA LIQUIDO, informado na mao; pode repetir '
                             '(ex.: --ifood-valor "Grupo Ragga=401827.58"). Tem precedencia '
                             'sobre --ifood')
    parser.add_argument('--ifood-liquido', dest='ifood_liquido', action='append',
                        default=[], metavar='[ROTULO=]VALOR',
                        help='liquido do relatorio de pedidos, ANTES da antecipacao: '
                             'o script aplica os 1,59% sozinho. Use este em vez de '
                             '--ifood-valor quando o numero vier do relatorio.')
    parser.add_argument('--ifood-retido', dest='ifood_retidos', action='append',
                        default=[], metavar='[ROTULO=]VALOR',
                        help='o que o iFood SEGURA antes de creditar (dividas de '
                             'banco: Santander, Safra). Esse dinheiro nunca entra na '
                             'conta, entao SAI DO TOTAL do dia -- a linha do total '
                             'leva repasse menos retido. Pode repetir.')
    parser.add_argument('--ifood-desconto', dest='ifood_descontos', action='append',
                        default=[], metavar='[ROTULO=]VALOR',
                        help='o que e debitado DEPOIS do credito (parcela do '
                             'emprestimo, taxa de antecipacao). Entra na conta e sai '
                             'a parte, entao continua dentro do total do dia e sai '
                             'como linha propria no texto. Pode repetir.')
    parser.add_argument('--ifood-faturado', dest='ifood_faturado', type=float,
                        help='faturamento bruto da semana do iFood, para mostrar junto da previa')
    parser.add_argument('--a-prazo', dest='a_prazo', default=A_PRAZO_PADRAO,
                        help='CSV de vendas a prazo (padrao: vendas_a_prazo.csv do projeto)')
    parser.add_argument('--dia-previsto', dest='dia_previsto',
                        help='data da entrada prevista (dd/mm/aaaa); padrao: dia seguinte')
    parser.add_argument('--bruto', action='store_true',
                        help='nao aplicar taxas: entrada prevista no bruto')
    parser.add_argument('--entrada', help='JSON para forcar vendas, voucher ou a_prazo')
    parser.add_argument('--pos-meia-noite', dest='pos_meia_noite', action='append',
                        default=[], metavar='[FORMA=]VALOR',
                        help='venda feita depois do corte (entra na previsao do dia '
                             'seguinte, nao na de amanha). Aceita credito=, debito=, '
                             'pix= ou so o total, que e rateado. Pode repetir.')
    parser.add_argument('--nota', dest='notas', action='append', default=[],
                        metavar='TEXTO',
                        help='nota de rodape no texto do WhatsApp, em italico, '
                             'depois de tudo. Pode repetir. Use para o dia que '
                             'foge do normal e precisa de uma linha de '
                             'explicacao junto do numero.')
    parser.add_argument('--outro-sistema', dest='outro_sistema', action='append',
                        default=[], metavar='[DATA=]XLSX',
                        help='Vendas-por-Tipo-de-Recebimento_*.xlsx do PDV novo '
                             '(BIGGS 07 desde 20/11/2026), que nao sai mais no '
                             'relatorio de cupons. Pode repetir. Com DATA '
                             '(dd/mm/aaaa=arquivo.xlsx) a venda entra naquele dia '
                             'e vai para o caderno; sem DATA ela entra no ultimo '
                             'dia do bloco e o caderno fica sem ela.')
    parser.add_argument('--cupons', metavar='XLSX',
                        help='Relatriodecuponsdevendas_*.xlsx do Cloudfy: o corte '
                             'da meia-noite sai dele, sem informar valor na mao')
    parser.add_argument('--corte', default=HORA_CORTE, metavar='HH:MM',
                        help=f'horario do corte (padrao: {HORA_CORTE})')
    parser.add_argument('--historico', default=HISTORICO_PADRAO, metavar='CSV',
                        help=f'historico de Pix por dia, de onde sai a estimativa do '
                             f'Pix de hoje (padrao: {HISTORICO_PADRAO})')
    parser.add_argument('--pix-hoje', dest='pix_hoje', metavar='VALOR',
                        help='forca a estimativa do Pix do dia previsto, no lugar da '
                             'mediana do historico')
    parser.add_argument('--pix-d0', dest='pix_d0', action='store_true',
                        default=PIX_D0_PADRAO,
                        help='trata o Pix como D+0: parcela propria, estimada pelo '
                             'historico, com o fim de semana caindo na segunda. '
                             'Por padrao o Pix entra como a venda do dia, junto '
                             'com credito e debito')
    parser.add_argument('--sem-pix', dest='sem_pix', action='store_true',
                        help='nao estima o Pix do dia (so vale com --pix-d0)')
    parser.add_argument('--arrasto', default=POS_MEIA_NOITE_PADRAO, metavar='CSV',
                        help=f'arquivo do arrasto (padrao: {POS_MEIA_NOITE_PADRAO})')
    parser.add_argument('--sem-arrasto', dest='sem_arrasto', action='store_true',
                        help='ignora o que ficou gravado de ontem')
    args = parser.parse_args()

    dias, cnpj, madrugada_fonte, madrugadas_fonte, ptef = ler_fonte(args.pdf)
    avisar_pix_tef(args.lojas_pix_tef, ptef)
    if not dias:
        raise SystemExit(f'ERRO: nenhum dia encontrado em {args.pdf}. O layout mudou?')

    # A BIGG'S 07 saiu do Cloudfy na migracao de sistema: a venda dela chega
    # num export proprio e precisa ser somada antes de qualquer conta.
    if args.outro_sistema:
        dias = juntar_outro_sistema(dias, args.outro_sistema)

    # o historico guarda TODO dia do arquivo, mesmo os que --dia deixa de fora:
    # ela mandou aquele dia, entao ele nao precisa ser pedido de novo
    dias_do_arquivo = OrderedDict(dias)

    if args.dia:
        if args.dia not in dias:
            raise SystemExit(f'ERRO: {args.dia} nao esta no PDF. '
                             f'Dias disponiveis: {", ".join(dias)}')
        dias = OrderedDict([(args.dia, dias[args.dia])])

    agrupado, composicao = agrupar(dias)
    total = sum(agrupado.values())
    linhas = sorted(agrupado.items(), key=lambda item: -item[1])  # maior -> menor
    dias_usados = list(dias)

    periodo = (f'{dias_usados[0]}' if len(dias_usados) == 1
               else f'{dias_usados[0][:5]} a {dias_usados[-1]}')
    subtitulo = f'Vendas de {periodo} &middot; Todas as filiais'

    os.makedirs(args.saida, exist_ok=True)
    png = os.path.join(args.saida, 'vendas_card.png')
    html = montar_html(linhas, total, subtitulo)
    if not renderizar_png(html, png):
        with open(os.path.join(args.saida, 'vendas_card.html'), 'w') as arquivo:
            arquivo.write(html)

    # O caderno dos dias: ela ja mandou cada um deles uma vez, e isso basta --
    # o voucher D+30 deixa de depender de reenviar o relatorio de um mes atras.
    if not args.sem_historico_vendas:
        filiais = contar_filiais(args.pdf)
        novos = gravar_historico_vendas(args.historico_vendas, dias_do_arquivo,
                                        filiais, args.filiais_minimas)
        if novos:
            print(f'historico_vendas.csv: gravado(s) {", ".join(novos)}')

    if args.dia_previsto:
        dia_previsto = args.dia_previsto
    else:  # dia seguinte ao ultimo do relatorio, respeitando virada de mes
        ultimo = datetime.datetime.strptime(dias_usados[-1], '%d/%m/%Y').date()
        dia_previsto = (ultimo + datetime.timedelta(days=1)).strftime('%d/%m/%Y')

    # O VOUCHER sai do caderno pela DATA DE LIQUIDACAO, nao pelo espelho do
    # periodo: com o prazo encurtando de 30 para 15 dias, o espelho deixou de
    # apontar para os dias certos. `--voucher-espelho` volta ao modelo antigo.
    corte_voucher = (datetime.datetime.strptime(args.voucher_corte, '%d/%m/%Y').date()
                     if args.voucher_corte else VOUCHER_CORTE)
    antecipa_voucher = (VOUCHER_ANTECIPA if args.voucher_antecipa is None
                        else args.voucher_antecipa)
    calibra_voucher = (VOUCHER_CALIBRA if args.voucher_calibra is None
                       else args.voucher_calibra)
    if args.voucher_espelho:
        antecipa_voucher, calibra_voucher = 0.0, 1.0
    agrupado_anterior = None
    dias_ant_usados = []
    rotulo_voucher = 'D+30' if args.voucher_espelho else 'D+30/D+15'
    if args.mes_anterior:
        # o mes anterior pode vir como PDF ou como o xlsx de cupons -- os dois
        # trazem a mesma coisa, e dela so sai o voucher
        dias_ant, _cnpj_ant, _mad_ant, _mads, _pt = ler_fonte(args.mes_anterior)
        if not dias_ant:
            raise SystemExit(f'ERRO: nenhum dia em {args.mes_anterior}.')
        # o arquivo do mes anterior tambem ja passou por mim: gravar, senao o
        # caderno perde justamente os dias que ela manda como par do voucher
        if not args.sem_historico_vendas:
            novos_ant = gravar_historico_vendas(
                args.historico_vendas, dias_ant, contar_filiais(args.mes_anterior),
                args.filiais_minimas)
            if novos_ant:
                print(f'historico_vendas.csv: gravado(s) {", ".join(novos_ant)} '
                      f'(do --mes-anterior)')
        if args.voucher_espelho:
            agrupado_anterior, _ = agrupar(dias_ant, 'fonte do mes anterior')
            dias_ant_usados = list(dias_ant)
        else:
            print('--mes-anterior nao e mais a fonte do voucher (o caderno resolve '
                  'pela data de liquidacao); o arquivo entrou no caderno.')
    if agrupado_anterior is None and not args.sem_historico_vendas:
        historico = ler_historico_vendas(args.historico_vendas)
        if args.voucher_espelho:
            pesos_voucher = OrderedDict(
                (d, 1.0) for d in alvos_do_voucher(dias_usados))
        else:
            pesos_voucher = pesos_do_voucher(dia_previsto, corte_voucher,
                                             antecipa_voucher)
        alvos = list(pesos_voucher)
        achados = [d for d in alvos if d in historico]
        if achados:
            agrupado_anterior = OrderedDict()
            for data in achados:
                peso = pesos_voucher[data]
                for forma, valor in historico[data].items():
                    agrupado_anterior[forma] = (agrupado_anterior.get(forma, 0.0)
                                                + valor * peso)
            dias_ant_usados = achados
            print('voucher {} do historico: {}'.format(
                rotulo_voucher,
                ', '.join(d if pesos_voucher[d] == 1.0
                          else f'{d} ({pesos_voucher[d]:.0%})'
                          for d in achados)))
            faltam = [d for d in alvos if d not in historico]
            if faltam:
                print(f'AVISO: nao tenho no historico {", ".join(faltam)} -- o voucher '
                      f'saiu so com os dias que tenho.', file=sys.stderr)
        else:
            print(f'AVISO: nenhum de {", ".join(alvos)} esta no '
                  f'{args.historico_vendas}: o voucher fica de fora.',
                  file=sys.stderr)

    # a perna do vale gasto dentro do iFood: mesmos dias de venda, mesmo prazo e
    # mesma taxa da maquininha. Fica fora da venda bruta -- la ela ja esta
    # dentro do PAGAMENTO ONLINE.
    voucher_ifood = 0.0
    dias_voucher_ifood = []
    if not args.sem_voucher_ifood and not args.voucher_espelho:
        caderno_ifood = ler_voucher_ifood(args.voucher_ifood)
        if caderno_ifood:
            pesos_ifood = pesos_do_voucher(dia_previsto, corte_voucher,
                                           antecipa_voucher)
            alvos_ifood = list(pesos_ifood)
            dias_voucher_ifood = [d for d in alvos_ifood if d in caderno_ifood]
            voucher_ifood = sum(caderno_ifood[d] * pesos_ifood[d]
                                for d in dias_voucher_ifood)
            faltam_ifood = [d for d in alvos_ifood if d not in caderno_ifood]
            if faltam_ifood:
                print(f'AVISO: o vale do iFood nao tem {", ".join(faltam_ifood)} '
                      f'em {args.voucher_ifood} -- essa perna saiu curta. Rodar '
                      'o ler_pedidos_ifood.py com o relatorio de pedidos.',
                      file=sys.stderr)
        elif os.path.exists(args.voucher_ifood):
            print(f'AVISO: {args.voucher_ifood} esta vazio.', file=sys.stderr)
        else:
            print(f'AVISO: nao achei {args.voucher_ifood} -- o voucher saiu so '
                  'com a maquininha, sem o vale gasto dentro do iFood.',
                  file=sys.stderr)

    # so o modelo do espelho tem periodo para ficar torto -- no modelo pela data
    # de liquidacao o numero de dias muda de proposito (feriado acumula)
    if (args.voucher_espelho and dias_ant_usados
            and len(dias_ant_usados) != len(dias_usados)):
        if len(alvos_do_voucher(dias_usados)) == len(dias_ant_usados):
            print(f'AVISO: o periodo atual tem {len(dias_usados)} dia(s) e o espelho do '
                  f'mes anterior {len(dias_ant_usados)} -- e a virada de mes curto '
                  f'(nao existe 31/09). O voucher D+30 sai com um dia a menos.',
                  file=sys.stderr)
        else:
            print(f'AVISO: o periodo atual tem {len(dias_usados)} dia(s) e o do mes '
                  f'anterior {len(dias_ant_usados)}. O voucher D+30 fica desproporcional.',
                  file=sys.stderr)


    janela = janela_ifood(dia_previsto)
    ifood_manual = ler_ifood_manual(args.ifood_valores)
    # o relatorio de pedidos nao traz a antecipacao: aplicar SEMPRE, aqui, para
    # nao depender de ninguem lembrar na hora do envio
    antecipado = []
    for rotulo, valor in ler_ifood_manual(args.ifood_liquido):
        final = valor * (1 - IFOOD_ANTECIPACAO)
        antecipado.append((rotulo, valor, final))
        ifood_manual.append((f'{rotulo} (-1,59% antecip.)', final))
    ifood, ifood_faltando = None, []
    if args.ifood_valores and not args.ifood_liquido:
        print('AVISO: --ifood-valor entra como valor FINAL. Se esse numero saiu do '
              'relatorio de pedidos, ele ainda nao tem a antecipacao de 1,59% -- '
              'use --ifood-liquido para o script aplicar.', file=sys.stderr)

    if ifood_manual and args.ifood:
        print('AVISO: --ifood-valor tem precedencia; os PDFs de --ifood foram ignorados.',
              file=sys.stderr)
    elif ifood_manual:
        pass
    elif args.ifood and janela is None:
        print(f'AVISO: {dia_previsto} nao e segunda nem quarta, entao nao ha semana '
              f'de iFood fechada. Os PDFs de --ifood foram ignorados.', file=sys.stderr)
    elif args.ifood:
        ifood, ifood_faltando = somar_ifood(args.ifood, janela)
        if ifood_faltando:
            print(f'AVISO: faltam dias na janela do iFood '
                  f'({janela[0]:%d/%m} a {janela[1]:%d/%m}): '
                  f'{", ".join(f"{d:%d/%m}" for d in ifood_faltando)}. '
                  f'O repasse esta SUBESTIMADO.', file=sys.stderr)
    elif janela is not None:
        if eh_previa_ifood(datetime.datetime.strptime(dia_previsto, '%d/%m/%Y').date()):
            print(f'AVISO: {dia_previsto} abre a previa: a semana do iFood '
                  f'({janela[0]:%d/%m} a {janela[1]:%d/%m}) ja fechou. Passe os PDFs '
                  f'em --ifood para estimar o faturado com taxa.', file=sys.stderr)
        else:
            print(f'AVISO: {dia_previsto} e quarta: o repasse do iFood '
                  f'({janela[0]:%d/%m} a {janela[1]:%d/%m}) cai hoje. Informe o valor '
                  f'real em --ifood-valor.', file=sys.stderr)

    titulos = ler_a_prazo(args.a_prazo)
    override = json.load(open(args.entrada)) if args.entrada else None
    data_prevista = datetime.datetime.strptime(dia_previsto, '%d/%m/%Y').date()

    # --- corte da meia-noite -------------------------------------------------
    # o que passou depois do corte sai da previsao de amanha e fica gravado
    # para entrar na de depois de amanha
    agrupado_previsao = dict(agrupado)
    registros = ler_arrasto(args.arrasto)
    gravados = []
    if args.cupons:
        (_dias_c, madrugada_fonte, geral, madrugadas_fonte,
         ptef) = ler_cupons(args.cupons)
        avisar_pix_tef(args.lojas_pix_tef, ptef)
        if abs(geral - total) > 0.01:
            print(f'AVISO: o relatorio de cupons soma R$ {brl(geral)} e o PDF '
                  f'R$ {brl(total)} (diferenca de R$ {brl(geral - total)}). '
                  f'Sao do mesmo periodo?', file=sys.stderr)
        else:
            print(f'Cupons conferem com o PDF: R$ {brl(geral)}')

    # a madrugada sai do xlsx, seja ele a fonte principal ou o --cupons
    if madrugada_fonte and not args.pos_meia_noite:
        for forma in CARTAO_E_PIX:
            valor = madrugada_fonte.get(forma, 0.0)
            if valor:
                args.pos_meia_noite.append(f'{forma}={valor:.2f}')

    if args.pos_meia_noite:
        porforma = ler_pos_meia_noite_args(args.pos_meia_noite, agrupado)
        for forma, valor in porforma.items():
            agrupado_previsao[forma] = agrupado_previsao.get(forma, 0.0) - valor
        # so o cartao usa o arrasto (D+1). O Pix e D+0 e vem do historico,
        # que ja guarda a madrugada de cada dia
        entra_em = proximo_util(data_prevista
                                + datetime.timedelta(days=1)).strftime('%d/%m/%Y')
        arrastaveis = ({f: v for f, v in porforma.items() if f != FORMA_PIX}
                       if args.pix_d0 else dict(porforma))
        datas = {forma: entra_em for forma in arrastaveis}
        gravados = gravar_arrasto(args.arrasto, registros, dias_usados[-1],
                                  arrastaveis, datas, args.corte)
        registros = ler_arrasto(args.arrasto)
    else:
        print('AVISO: nada em --pos-meia-noite. A previsao esta com TUDO o que o '
              'relatorio traz, inclusive a venda feita depois da meia-noite, e nada '
              'foi guardado para a previsao do dia seguinte.', file=sys.stderr)

    arrasto, origem_arrasto = [], ''
    if not args.sem_arrasto:
        dearrastar = [r for r in registros if r['entrada'] == dia_previsto
                      and (r['forma'] != FORMA_PIX or not args.pix_d0)]
        porforma_hoje = OrderedDict()
        for r in dearrastar:
            porforma_hoje[r['forma']] = porforma_hoje.get(r['forma'], 0.0) + r['valor']
            origem_arrasto = r['origem']
        arrasto = [(forma, valor) for forma, valor in porforma_hoje.items()]

    # --- historico do Pix ----------------------------------------------------
    # o Pix cai no mesmo dia, entao a previsao de hoje precisa do Pix de hoje:
    # a madrugada ja esta vendida e o resto sai da mediana do historico
    novos_hist = OrderedDict()
    for dia, formas_cruas in dias.items():
        # agrupado, igual a madrugada: sem isso o PIX - TEF ficava fora do
        # total do dia e o DIURNO saia menor que o proprio total
        formas = aplicar_grupos(formas_cruas)
        total_pix = formas.get(FORMA_PIX, 0.0)
        madrugada_dia = (madrugadas_fonte or {}).get(dia, {})
        mad_pix = madrugada_dia.get(FORMA_PIX, 0.0) if madrugada_dia else 0.0
        if total_pix:
            novos_hist[dia] = (total_pix - mad_pix, mad_pix, sum(formas.values()))
    historico = ler_historico(args.historico)
    if novos_hist:
        historico = gravar_historico(args.historico, historico, novos_hist)

    pix = None
    if args.pix_d0 and not args.sem_pix:
        calendarios = dias_do_pix(data_prevista)
        if not calendarios:
            segunda = proximo_util(data_prevista)
            print(f'AVISO: Pix nao cai em fim de semana. O que for vendido em '
                  f'{dia_previsto} entra na previsao de {segunda:%d/%m/%Y}.',
                  file=sys.stderr)
        else:
            if args.pix_hoje:
                estimativa = (to_float(args.pix_hoje) if ',' in args.pix_hoje
                              else float(args.pix_hoje))
                criterio = 'informado em --pix-hoje'
            else:
                estimativa, _amostras, criterio = estimar_pix(historico, data_prevista)
            if estimativa is None:
                print('AVISO: sem historico de Pix para estimar o dia previsto. A '
                      'previsao saiu SEM a parcela de Pix -- use --pix-hoje.',
                      file=sys.stderr)
            else:
                parcelas = []
                for dia in calendarios:
                    # so o proprio dia previsto e estimado: sabado e domingo ja
                    # foram vendidos e estao no historico
                    palpite = estimativa if dia == data_prevista else None
                    if palpite is None:
                        chave = dia.strftime('%d/%m/%Y')
                        if chave not in historico:
                            palpite, _n, _c = estimar_pix(historico, dia)
                            print(f'AVISO: o Pix de {chave} nao esta no historico '
                                  f'(faltou rodar o relatorio daquele dia?) -- essa '
                                  f'parte da previsao saiu estimada.', file=sys.stderr)
                    valor, estimado = pix_do_calendario(historico, dia, palpite)
                    parcelas.append((dia, valor, estimado))
                pix = {'parcelas': parcelas, 'criterio': criterio}

                # O Pix e uma fatia estavel da venda. Se ontem fugiu da faixa,
                # foi problema de operacao -- e se nao resolveram, hoje repete
                # e a estimativa de hoje esta errada pelo mesmo tanto.
                ontem = dias_usados[-1]
                faixa = fatia_do_pix(historico, fora=(ontem,))
                atual = historico.get(ontem)
                if faixa and atual and len(atual) > 2 and atual[2]:
                    fatia_ontem = (atual[0] + atual[1]) / atual[2]
                    if abs(fatia_ontem / faixa - 1) > PIX_DESVIO_ALERTA:
                        alternativa = estimativa * (fatia_ontem / faixa)
                        print(f'\nALERTA: o Pix de {ontem} foi '
                              f'{brl(fatia_ontem * 100)}% da venda do dia, contra '
                              f'{brl(faixa * 100)}% de mediana no historico.',
                              file=sys.stderr)
                        print(f'  Isso costuma ser operacao (maquininha sem Pix), '
                              f'nao mudanca de cliente. A estimativa de hoje supoe '
                              f'que foi pontual.', file=sys.stderr)
                        print(f'  Se o problema CONTINUAR hoje, a parte estimada '
                              f'cai de R$ {brl(estimativa)} para cerca de '
                              f'R$ {brl(alternativa)}'
                              f' -- nesse caso rodar com --pix-hoje {alternativa:.2f}',
                              file=sys.stderr)
                        pix['alerta'] = (ontem, fatia_ontem, faixa, alternativa)
    eh_previa = eh_previa_ifood(data_prevista)
    entrada = calcular_entrada(agrupado_previsao, agrupado_anterior, titulos,
                               dia_previsto, ifood, override,
                               liquido=not args.bruto, ifood_manual=ifood_manual,
                               ifood_entra=not eh_previa, arrasto=arrasto,
                               pix=pix,
                               ifood_descontos=ler_ifood_descontos(args.ifood_descontos),
                               ifood_retidos=ler_ifood_descontos(args.ifood_retidos),
                               voucher_ifood=voucher_ifood,
                               calibra_voucher=calibra_voucher)
    entrada['origem_arrasto'] = origem_arrasto
    entrada['janela_ifood'] = janela
    entrada['antecipacao_aplicada'] = bool(antecipado)
    # na segunda o repasse cai na quarta seguinte; na quarta ele cai no
    # proprio dia previsto, e o bloco do iFood so abre a conta da linha
    entrada['data_repasse'] = (proxima_quarta(data_prevista) if eh_previa else
                               (data_prevista if janela is not None else None))
    entrada['ifood_faturado'] = args.ifood_faturado

    if not args.sem_historico_previsao:
        quantas, _ = gravar_previsao(args.historico_previsao, dia_previsto, entrada)
        print(f'historico_previsao.csv: {quantas} parcela(s) de {dia_previsto}')

    txt = os.path.join(args.saida, 'texto_whatsapp.txt')
    with open(txt, 'w') as arquivo:
        arquivo.write(montar_texto(dias_usados, total, entrada, dia_previsto,
                                   args.notas))

    csv = os.path.join(args.saida, 'formas_agrupadas.csv')
    with open(csv, 'w') as arquivo:
        arquivo.write('FORMA DE PAGAMENTO;TOTAL;% DO TOTAL;COMPOSICAO\n')
        for forma, valor in sorted(agrupado.items(), key=lambda item: -item[1]):
            partes = composicao[forma]
            comp = (' + '.join(f'{s} R$ {brl(v)}'
                               for s, v in sorted(partes.items(), key=lambda i: -i[1]))
                    if len(partes) > 1 else '')
            arquivo.write(f'{forma};{brl(valor)};{brl(valor / total * 100)};{comp}\n')
        arquivo.write(f'TOTAL GERAL;{brl(total)};100,00;\n')

    print(f'Dias no arquivo: {", ".join(dias_usados)}')
    for dia, formas in dias.items():
        print(f'  {dia}: R$ {brl(sum(formas.values()))}')
    print(f'\n{len(linhas)} linhas apos o agrupamento | VENDA BRUTA R$ {brl(total)}')

    rotulo = 'BRUTA' if args.bruto else 'LIQUIDA (estimativa)'
    print(f'\nENTRADA PREVISTA PARA {dia_previsto} -- {rotulo}')
    print(f'  {"":28} {"bruto":>14} {"taxa":>7} {"liquido":>14}')
    for forma, bruto, taxa, liq in entrada['detalhe_vendas']:
        print(f'  {forma:<28} {brl(bruto):>14} {brl(taxa * 100)+"%":>7} {brl(liq):>14}')
    rot_vendas = '= cartao (D+1)' if entrada.get('pix') is not None else '= cartao + pix'
    print(f'  {rot_vendas:<28} {"":>14} {"":>7} {brl(entrada["vendas"]):>14}')

    if gravados:
        total_corte = sum(r['valor'] for r in gravados)
        print(f'    (-) depois das {args.corte} de {dias_usados[-1][:5]}: '
              f'R$ {brl(total_corte)} -- guardado para {gravados[0]["entrada"]}')

    if entrada.get('pos_meia_noite') is not None:
        print(f'  depois da meia-noite de {origem_arrasto} (liquida hoje)')
        for forma, bruto, taxa, liq in entrada['detalhe_arrasto']:
            print(f'    {forma:<26} {brl(bruto):>14} {brl(taxa * 100)+"%":>7} {brl(liq):>14}')
        print(f'  {"= depois da meia-noite":<28} {"":>14} {"":>7} '
              f'{brl(entrada["pos_meia_noite"]):>14}')
    elif not args.sem_arrasto:
        proximas = sorted({r['entrada'] for r in registros})
        if proximas:
            print(f'  depois da meia-noite         nada guardado para {dia_previsto}')
            print(f'    datas guardadas: {", ".join(proximas)}')

    if entrada.get('pix') is None:
        if args.pix_d0:
            print(f'  pix                          '
                  + ('nao cai em fim de semana' if not dias_do_pix(data_prevista)
                     else 'SEM ESTIMATIVA'))
    else:
        parcelas = entrada['pix_parcelas']
        cabe = ('D+0, cai no proprio dia' if len(parcelas) == 1
                else 'D+0; o fim de semana cai junto na segunda')
        print(f'  pix de {dia_previsto} ({cabe})')
        for dia, valor, estimado in parcelas:
            marca = f'estimado ({entrada["pix_criterio"]})' if estimado else 'real'
            print(f'    {DIA_SEMANA[dia.weekday()] + " " + dia.strftime("%d/%m"):<26} '
                  f'{brl(valor):>14}   {marca}')
        print(f'  {"= pix do dia":<28} {"":>14} '
              f'{brl(entrada["taxa_pix"] * 100)+"%":>7} {brl(entrada["pix"]):>14}')

    if agrupado_anterior is None:
        print('  voucher                      SEM DIA NO CADERNO')
    else:
        print(f'  voucher {rotulo_voucher} ({dias_ant_usados[0]} a {dias_ant_usados[-1]})')
        bruto_voucher = sum(agrupado_anterior.get(f, 0.0) for f in FORMAS_VOUCHER)
        for forma in FORMAS_VOUCHER:
            if forma in agrupado_anterior:
                print(f'    {forma:<26} {brl(agrupado_anterior[forma]):>14}')
        if voucher_ifood:
            print(f'    {"VALE DENTRO DO IFOOD":<26} {brl(voucher_ifood):>14}   '
                  f'({", ".join(dias_voucher_ifood)})')
            bruto_voucher += voucher_ifood
        calibra = entrada.get('calibra_voucher', 1.0)
        if calibra != 1.0:
            sem = bruto_voucher * (1 - entrada['taxa_voucher'])
            print(f'    {"calibracao de nivel":<26} {"x " + brl(calibra):>14}   '
                  f'(de {brl(sem)} para {brl(entrada["voucher"])})')
        print(f'  {"= voucher " + rotulo_voucher:<28} {brl(bruto_voucher):>14} '
              f'{brl(entrada["taxa_voucher"] * 100)+"%":>7} {brl(entrada["voucher"]):>14}')

    def _det(rotulo, valor):
        # negativo e credito: aparece com (+) e valor positivo
        marca = '(-)' if valor >= 0 else '(+)'
        return f'    {marca} {rotulo:<22} {"":>14} {"":>7} {brl(abs(valor)):>14}'

    if entrada['ifood_previa'] is not None:
        print(f'  PREVIA iFood (NAO entra hoje)    {brl(entrada["ifood_bruto"] or 0):>10} '
              f'{brl(entrada["taxa_ifood"] * 100)+"%":>7} {brl(entrada["ifood_previa"]):>14}')
        for linha in (list(entrada.get('ifood_retidos') or [])
                      + list(entrada.get('ifood_descontos') or [])):
            print(_det(linha[0], linha[1]))
        print(f'    semana {janela[0]:%d/%m} a {janela[1]:%d/%m}, '
              f'cai na quarta {entrada["data_repasse"]:%d/%m}')
    elif entrada['ifood'] is None:
        print('  repasse iFood                '
              + ('fora de segunda/quarta' if janela is None else 'FALTA --ifood'))
    elif entrada['ifood_manual']:
        print(f'  repasse iFood (na mao, ja liquido)')
        for rotulo, bruto, final in antecipado:
            print(f'    {rotulo:<26} {brl(bruto):>14} '
                  f'{brl(IFOOD_ANTECIPACAO * 100)+"%":>7} {brl(final):>14}')
        # os que vieram por --ifood-liquido ja apareceram com a memoria de calculo
        for rotulo, valor in entrada['ifood_manual']:
            if rotulo.endswith('(-1,59% antecip.)'):
                continue
            print(f'    {rotulo:<26} {"":>14} {"":>7} {brl(valor):>14}')
        retidos = entrada.get('ifood_retidos') or []
        descontos = entrada.get('ifood_descontos') or []
        if retidos or descontos:
            print(f'  {"= repasse iFood":<28} {"":>14} {"":>7} '
                  f'{brl(entrada["ifood_repasse_bruto"]):>14}')
        for linha in retidos:
            print(_det(linha[0], linha[1]))
        if retidos and descontos:
            print(f'  {"= entra na conta":<28} {"":>14} {"":>7} '
                  f'{brl(entrada["ifood_na_conta"]):>14}')
        for desconto in descontos:
            print(_det(desconto[0], desconto[1]))
        rotulo_total = ('= liquido do iFood (vai no total)' if retidos or descontos
                        else '= repasse iFood (vai no total)')
        print(f'  {rotulo_total:<28} {"":>14} {"":>7} {brl(entrada["ifood"]):>14}')
        if janela is not None:
            print(f'    referente a {janela[0]:%d/%m} a {janela[1]:%d/%m}')
    else:
        print(f'  {"repasse iFood":<28} {brl(entrada["ifood_bruto"]):>14} '
              f'{brl(entrada["taxa_ifood"] * 100)+"%":>7} {brl(entrada["ifood"]):>14}')
        print(f'    {janela[0]:%d/%m} a {janela[1]:%d/%m}'
              + (f', faltam {len(ifood_faltando)} dia(s)' if ifood_faltando else ''))

    venc_alvo = entrada.get('vencimento_a_prazo', '')
    if entrada['a_prazo'] is None:
        print(f'  vendas a prazo               nada compensa em {dia_previsto}')
        proximos = sorted({(t['vencimento'], (t.get('forma') or 'BOLETO').upper())
                           for t in titulos},
                          key=lambda dv: datetime.datetime.strptime(dv[0], '%d/%m/%Y'))
        if proximos:
            entradas = ', '.join(
                f'{d} {fo.lower()} (entra {entrada_do_titulo(d, fo):%d/%m})'
                for d, fo in proximos)
            print(f'    vencimentos na tabela: {entradas}')
    else:
        print(f'  {"vendas a prazo":<28} R$ {brl(entrada["a_prazo"]):>13} '
              f'({len(entrada["titulos_a_prazo"])} titulos, venc. {venc_alvo})')

    print(f'  {"TOTAL PREVISTO":<28} {"":>14} {"":>7} {brl(entrada["total"]):>14}')

    print(f'\nGerado:\n  {png}\n  {txt}\n  {csv}')


if __name__ == '__main__':
    main()
