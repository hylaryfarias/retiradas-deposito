"""Le o Vendas-Realizadas-no-Periodo do Teknisa (por ITEM) e devolve
   os PAGAMENTOS, deduplicados por venda."""
import re, sys, collections, openpyxl

RE_PG = re.compile(r'^(.+?):\s*R\$\s*([\d.]+,\d{2})$')

# Consumo de funcionario e lancado a UM CENTAVO por item -- os produtos sao
# cadastrados como FUNC HOT DOG FRANGO DUPLO, FUNC PF TOSCANA etc., todos a
# R$ 0,01. O valor em reais nao mede nada; o que conta e a quantidade.
#
# PEDIDO DELA, 30/11: *"guarda na memoria que se tiver prato de funcionario
# com valor maior de 0,01 me avisar"*. Veio depois de aparecer um
# CBO CHEDDAR BURGUER de R$ 39,90 pago como FUNCIONARIO NOTURNO na BIGGS 06,
# as 19h10 de 28/11 -- produto de venda normal, a preco cheio, numa forma que
# deveria ter so item de um centavo. Tem cara de erro de caixa, e sem este
# aviso ele passa calado: R$ 39,90 somem no meio de um card de R$ 857 mil.
FORMAS_FUNCIONARIO = ('FUNCIONARIO DIURNO', 'FUNCIONARIO NOTURNO')
VALOR_FUNCIONARIO = 0.01

def brl(t):
    return float(t.replace('.', '').replace(',', '.'))

def ler(caminho):
    livro = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    aba = livro[livro.sheetnames[0]]
    try: aba.reset_dimensions()
    except AttributeError: pass
    it = aba.iter_rows(values_only=True)
    cab = [str(c or '').strip() for c in next(it)]
    I = {c: i for i, c in enumerate(cab)}
    vendas = {}          # chave -> dict
    itens = collections.defaultdict(float)
    sem_pagamento = {}
    funcionario_caro = []
    for r in it:
        if r is None or not r[I['Venda']]:
            continue
        campos = [c.strip() for c in str(r[I['Venda']]).split('|')]
        if len(campos) < 8:
            continue
        caixa = campos[0].split(':', 1)[1].strip()
        nrven = campos[1].split(':', 1)[1].strip()
        dtven = campos[2].split(':', 1)[1].strip()
        modal = campos[7].split(':', 1)[1].strip()
        unid  = str(r[I['Unidade']]).strip()
        chave = (unid, caixa, nrven, dtven)
        try: valor_item = float(r[I['Vr. Total']] or 0)
        except (TypeError, ValueError): valor_item = 0.0
        itens[chave] += valor_item
        # prato de funcionario fora do centavo: guarda para gritar no fim.
        # Olha o PRECO UNITARIO, nao o total da linha -- duas unidades do
        # mesmo item de um centavo somam R$ 0,02 e nao sao anomalia nenhuma.
        bruto = str(r[I['Venda']]).upper()
        if any(f in bruto for f in FORMAS_FUNCIONARIO):
            try: qtde = float(r[I['Qtde.']] or 0)
            except (TypeError, ValueError): qtde = 0.0
            unitario = valor_item / qtde if qtde else valor_item
            if unitario > VALOR_FUNCIONARIO + 1e-9:
                funcionario_caro.append((unid, dtven,
                                         str(r[I['Produto']] or '').strip(),
                                         valor_item, qtde, unitario))
        if chave in vendas or chave in sem_pagamento:
            continue
        pagos = []
        for c in campos[8:]:
            m = RE_PG.match(c)
            if m:
                pagos.append((m.group(1).strip().upper(), brl(m.group(2))))
        reg = {'unidade': unid, 'data': dtven[:10], 'hora': dtven[11:],
               'modalidade': modal, 'pagamentos': pagos}
        (vendas if pagos else sem_pagamento)[chave] = reg
    livro.close()
    avisar_funcionario(funcionario_caro)
    return vendas, sem_pagamento, itens


def avisar_funcionario(caros):
    """Grita quando um prato de funcionario sai acima de R$ 0,01.

    Pedido dela em 30/11. O lancamento normal e de um centavo por item; valor
    cheio nessa forma e produto de venda lancado como consumo de funcionario,
    que e erro de caixa ate prova em contrario. NAO muda numero nenhum --
    so avisa, porque quem decide o que fazer com o lancamento e ela.
    """
    if not caros:
        return
    total = sum(c[3] for c in caros)
    print('', file=sys.stderr)
    print(f'ATENCAO: {len(caros)} PRATO(S) DE FUNCIONARIO ACIMA DE '
          f'R$ {VALOR_FUNCIONARIO:.2f} -- somam R$ {total:,.2f}'
          .replace(',', 'X').replace('.', ',').replace('X', '.'),
          file=sys.stderr)
    for unid, quando, produto, valor, qtde, unitario in sorted(caros,
                                                               key=lambda x: -x[3]):
        reais = f'{valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
        un = f'{unitario:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
        quanto = f'{qtde:g}x R$ {un}' if qtde and qtde != 1 else ''
        print(f'   {unid[:28]:28s} {quando}  {produto[:34]:34s} '
              f'R$ {reais} {quanto}', file=sys.stderr)
    print('   O normal e UM CENTAVO por item. Valor cheio nessa forma tem cara '
          'de erro de caixa -- LEVAR PARA ELA.', file=sys.stderr)
    print('', file=sys.stderr)
