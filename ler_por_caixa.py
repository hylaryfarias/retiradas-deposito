"""Le o `Vendas-Realizadas-Por-Caixa.xlsx` do Teknisa e devolve os PAGAMENTOS,
   deduplicados por venda.

ESTE ARQUIVO SUBSTITUI O CAIXA A CAIXA. Ela mandou em 11/12 perguntando
*"veja se esse aqui fecha por forma de pagamento, sem ter que olhar caixa por
caixa"* -- e fecha. Ele e o `Vendas-Realizadas-no-Perodo` com os campos
abertos em COLUNAS e, o que importa, com a forma de pagamento em coluna
propria, preenchida em 100% das vendas, justamente onde o outro perdeu 82%.

| | |
|---|---|
| Aba | `sheet1` |
| Cabecalho | linha 1: `Unidade · (caixa) · (venda) · (cliente) · (vendedor) · (recebimento) · Codigo · Produto · Qtde. · Un. · Pr. Unit. · Desc. · Acres. · Vr. Total · Comanda Agrup. · Consum. Comanda Agrup.` |
| Granularidade | **uma linha por ITEM**, igual ao geral |

As colunas 2 a 6 vem com o rotulo dentro do texto e sem titulo no cabecalho:

    Unidade       0003 BIGGS 02 - SANTOS DUMONT      <- sem hifen depois do codigo
    Caixa         001 CAIXA 01
    Venda         Nr: 0000000003 -  Data Venda: 10/12/2026 18:21:56 - Cupom:
    Cliente       Cliente/Consumidor: CLIENTE PADRAO /
    Vendedor      Vendedor: 3003  /
    Recebimento   Recebimento: PLUXEE (POS) - R$: 145.24

ARMADILHAS, as tres medidas em 09 a 11/12:

1. **E por ITEM, e a forma se REPETE em cada item** -- igual ao geral.
   Deduplicar por `(Unidade, Caixa, Nr, Data)`; somar as linhas conta o
   pagamento tantas vezes quantos forem os itens.
2. **Venda dividida vem CONCATENADA na mesma celula, sem separador**:
   `Recebimento: MASTER CREDITO (POS) - R$: 7.7Recebimento: PIX (POS) - R$: 20`.
   Nao da para ler a celula inteira como uma forma so -- tem de ser `findall`.
   79 vendas em 3 dias.
3. **O valor vem com PONTO decimal** (`R$: 145.24`), ao contrario do geral,
   que vem em padrao BR (`R$ 145,24`). Usar `float()` direto, nunca o `brl()`.

O DINHEIRO NAO TRAZ TROCO: nas 382 vendas em dinheiro de 09 a 11/12 a soma dos
pagamentos fecha com a soma dos itens em ZERO. Nao e o caso do caixa a caixa,
onde o troco e uma `Saida` que precisa ser subtraida.
"""
import re, sys, collections, openpyxl
from ler_vrp import (FORMAS_FUNCIONARIO, VALOR_FUNCIONARIO,
                     MARCA_BRINDE, VALOR_BRINDE, avisar_funcionario)
from gerar_relatorio import FORMAS_IGNORADAS, CANAL_OUTRO_SISTEMA

# O consumo de funcionario tem produto proprio, lancado a R$ 0,01 o item
# (`FUNC HOT DOG FRANGO DUPLO`, `FUNC PF TOSCANA`...). Ele sai da venda
# bruta pelo PRODUTO, nao pela forma -- a forma `FUNCIONARIO DIURNO/NOTURNO`
# so aparece quando o caixa usa aquele botao, e na maioria das vezes o item
# de funcionario e pago numa forma normal. E assim que o painel de
# faturamento dela conta, conferido ao centavo em 11, 12 e 13/12.
MARCA_PRODUTO_FUNCIONARIO = 'FUNC '

def _ignorada(forma):
    return CANAL_OUTRO_SISTEMA.sub('', (forma or '').upper()) in FORMAS_IGNORADAS

RE_VENDA = re.compile(r'Nr:\s*(\d+)\s*-\s*Data Venda:\s*'
                      r'(\d{2}/\d{2}/\d{4})\s+(\d{2}:\d{2}:\d{2})')
RE_PAG   = re.compile(r'Recebimento:\s*(.+?)\s*-\s*R\$:\s*(-?\d+(?:\.\d+)?)')

COL_UNIDADE, COL_CAIXA, COL_VENDA, COL_CLIENTE = 0, 1, 2, 3
COL_RECEBIMENTO, COL_PRODUTO, COL_QTDE, COL_TOTAL = 5, 7, 8, 13


def ler(caminho):
    """-> (vendas, itens, brinde, func). `vendas` e {chave: dict}, `itens` e
    {chave: valor somado dos itens}, `brinde` e {chave: valor dos itens de
    aniversariante} e `func` e {chave: valor dos itens de consumo de
    funcionario, achados pelo PRODUTO}. A chave e (unidade, caixa, nr, data)."""
    livro = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    aba = livro[livro.sheetnames[0]]
    try: aba.reset_dimensions()
    except AttributeError: pass
    it = aba.iter_rows(values_only=True)
    next(it)                                   # cabecalho

    vendas = {}
    itens = collections.defaultdict(float)
    brinde = collections.defaultdict(float)
    func = collections.defaultdict(float)
    caros = []
    for r in it:
        if r is None or r[COL_UNIDADE] in (None, ''):
            continue
        m = RE_VENDA.search(str(r[COL_VENDA] or ''))
        if not m:
            continue
        unid = str(r[COL_UNIDADE]).strip()
        # o codigo da unidade vem SEM hifen aqui (`0003 BIGGS 02`) e COM hifen
        # no geral (`0003 - BIGGS 02`). Casar pelo codigo, nunca pelo nome.
        chave = (unid[:4], str(r[COL_CAIXA] or '').strip()[:3],
                 m.group(1), m.group(2))
        try: valor_item = float(r[COL_TOTAL] or 0)
        except (TypeError, ValueError): valor_item = 0.0
        itens[chave] += valor_item

        produto = str(r[COL_PRODUTO] or '').upper()
        if produto.startswith(MARCA_PRODUTO_FUNCIONARIO):
            func[chave] += valor_item

        cliente = str(r[COL_CLIENTE] or '').upper()
        recebim = str(r[COL_RECEBIMENTO] or '').upper()
        qual = ('funcionario' if any(f in recebim for f in FORMAS_FUNCIONARIO)
                else 'brinde' if MARCA_BRINDE in cliente else None)
        if qual == 'brinde':
            brinde[chave] += valor_item
        if qual:
            try: qtde = float(r[COL_QTDE] or 0)
            except (TypeError, ValueError): qtde = 0.0
            unitario = valor_item / qtde if qtde else valor_item
            teto = VALOR_FUNCIONARIO if qual == 'funcionario' else VALOR_BRINDE
            if unitario > teto + 1e-9:
                caros.append((unid, m.group(2), str(r[COL_PRODUTO] or '').strip(),
                              valor_item, qtde, unitario, qual))

        if chave in vendas:
            continue
        pagos = [(f.strip().upper(), float(v))
                 for f, v in RE_PAG.findall(str(r[COL_RECEBIMENTO] or ''))]
        vendas[chave] = {'unidade': unid, 'data': m.group(2),
                         'hora': m.group(3), 'pagamentos': pagos}
    livro.close()
    avisar_funcionario(caros)
    return vendas, dict(itens), dict(brinde), dict(func)


def por_dia(vendas, itens, brinde, func=None):
    """Agrega por DIA DE CALENDARIO e forma, no criterio da VENDA.

    Calendario, nao dia de operacao -- decisao dela de 08/12 para o Teknisa.
    Com o carimbo de relogio a madrugada cai no dia em que a adquirente a
    carimba, entao nao ha madrugada para separar.

    A REGRA E "QUANTO FOI VENDIDO", NAO "QUANTO FOI PAGO" -- igualada ao
    painel de faturamento dela em 14/12, a pedido dela (*"precisam ser
    exatamente iguais"*), e conferida ao centavo em 11, 12 e 13/12. Por venda:

        base = itens - brinde de aniversariante - itens de funcionario

    e a base e distribuida nas formas assim:

    1. **Venda interna** (todo o pagamento em `FORMAS_IGNORADAS`): fica como
       esta. O gerar_relatorio a exclui depois e ainda a mostra no console,
       que e o que da visibilidade ao TAXA EXTRA.
    2. **Venda normal**: as formas entram com o proprio valor e a sobra ou a
       falta em relacao a `base` e acertada no MAIOR lancamento. E assim que
       o brinde ja era abatido, e e o que absorve o arredondamento de centavo
       do iFood (pagamento R$ 71,50 para itens de R$ 65,00).
    3. **Venda MISTA** (parte em forma ignorada, parte em forma de verdade):
       a parte ignorada fica com o PROPRIO NOME (`TAXA EXTRA`) e sai da
       venda bruta como qualquer outra forma ignorada -- decisao dela de
       14/12: *"taxa extra vc nao considera como faturamento"* e *"a
       'forma' pra registrar e 'taxa extra' mesmo"*. Ou seja: so a parte
       paga em forma de verdade conta, e o alvo do acerto do item 2 passa
       a ser `base - ignoradas`.

       A venda mista e sempre erro de caixa (o operador fechou comida no
       botao de TAXA EXTRA), entao ela GRITA no console -- quem decide o
       que fazer com o lancamento e ela.
    """
    func = func or {}
    itens = itens or {}
    dias = collections.defaultdict(lambda: collections.defaultdict(float))
    mistas = []
    for chave, v in vendas.items():
        pagos = list(v['pagamentos'])
        if not pagos:
            continue
        reais = [i for i, (f, _) in enumerate(pagos) if not _ignorada(f)]
        if not reais:                                   # consumo interno
            for forma, valor in pagos:
                dias[v['data']][forma] += valor
            continue

        ignoradas = [p for i, p in enumerate(pagos) if i not in reais]
        base = round(itens.get(chave, sum(val for _, val in pagos))
                     - brinde.get(chave, 0.0) - func.get(chave, 0.0)
                     - sum(val for _, val in ignoradas), 2)
        soma = sum(pagos[i][1] for i in reais)
        resto = round(base - soma, 2)
        if resto < 0:                                   # brinde, funcionario,
            i = max(reais, key=lambda j: pagos[j][1])   # arredondamento
            pagos[i] = (pagos[i][0], round(pagos[i][1] + resto, 2))
            resto = 0.0
        for i in reais:
            dias[v['data']][pagos[i][0]] += pagos[i][1]
        for forma, valor in ignoradas:                  # venda mista: o que
            dias[v['data']][forma] += valor             # foi fechado na forma
        if ignoradas:                                   # ignorada fica nela
            mistas.append((v['unidade'], v['data'], v['hora'],
                           sum(val for _, val in ignoradas), ignoradas, resto))
    _avisar_mistas(mistas)
    return {d: dict(f) for d, f in dias.items()}


def _avisar_mistas(mistas):
    if not mistas:
        return
    total = sum(m[3] for m in mistas)
    print(f'\nATENCAO: {len(mistas)} VENDA(S) MISTA(S) -- comida fechada em '
          f'forma que nao e recebimento, R$ {total:,.2f}')
    for unid, data, hora, valor, ign, resto in sorted(mistas, key=lambda m: -m[3]):
        nomes = ' + '.join(f'{f} R$ {v:,.2f}' for f, v in ign)
        print(f'   {unid[:26]:<26} {data} {hora}  {nomes}')
    print('   FICA FORA da venda bruta, como toda forma ignorada (regra dela '
          'de 14/12).\n   Tem cara de erro de caixa -- LEVAR PARA ELA.')


def gravar(formas, caminho, unidade='TEKNISA'):
    """Grava no layout do `Vendas-por-Tipo-de-Recebimento`, com os nomes de
    forma do PROPRIO PDV -- quem traduz e o `FORMAS_OUTRO_SISTEMA` do
    gerar_relatorio, na hora do `--outro-sistema`."""
    livro = openpyxl.Workbook()
    aba = livro.active
    aba.title = 'sheet1'
    aba.append(['Unidade', 'Tipo de Recebimento', 'Entrada',
                'Saída', 'Valor Total', 'Perc.(%)'])
    total = sum(formas.values()) or 1.0
    for forma, valor in sorted(formas.items(), key=lambda x: -x[1]):
        valor = round(valor, 2)
        aba.append([unidade, forma, valor, 0, valor,
                    round(valor / total * 100, 2)])
    livro.save(caminho)
    return caminho


def _data_br(d):
    return (d[6:], d[3:5], d[:2])


def main(argv):
    if len(argv) < 2:
        raise SystemExit('uso: python3 ler_por_caixa.py <arquivo.xlsx> '
                         '[prefixo-de-saida]')
    caminho, prefixo = argv[1], (argv[2] if len(argv) > 2 else None)
    vendas, itens, brinde, func = ler(caminho)

    soma_pag = sum(v for ven in vendas.values()
                   for _, v in ven['pagamentos'])
    soma_itens = sum(itens.values())
    print(f'{len(vendas)} vendas  '
          f'itens R$ {soma_itens:,.2f}  pagamentos R$ {soma_pag:,.2f}  '
          f'dif R$ {soma_pag - soma_itens:,.2f}')
    sem = [k for k, v in vendas.items() if not v['pagamentos']]
    if sem:
        print(f'ATENCAO: {len(sem)} vendas SEM forma de pagamento '
              f'(R$ {sum(itens.get(k, 0) for k in sem):,.2f})')
    else:
        print('forma de pagamento em 100% das vendas')
    if brinde:
        print(f'brinde de aniversariante: {len(brinde)} vendas, '
              f'R$ {sum(brinde.values()):,.2f} -- abatido da venda bruta')

    if func:
        print(f'consumo de funcionario: {len(func)} vendas, '
              f'R$ {sum(func.values()):,.2f} -- fora da venda bruta')

    dias = por_dia(vendas, itens, brinde, func)
    for d in sorted(dias, key=_data_br):
        total = sum(dias[d].values())
        horas = sorted({int(v['hora'][:2]) for v in vendas.values()
                        if v['data'] == d})
        print(f'\n{d}  R$ {total:,.2f}  '
              f'({len(dias[d])} formas, horas {horas[0]:02d}h-{horas[-1]:02d}h)')
        if prefixo:
            saida = f'{prefixo}_{d[6:]}-{d[3:5]}-{d[:2]}.xlsx'
            gravar(dias[d], saida)
            print(f'  -> {saida}')


if __name__ == '__main__':
    main(sys.argv)
