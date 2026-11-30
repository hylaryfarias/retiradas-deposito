"""Le o Vendas-Realizadas-no-Periodo do Teknisa (por ITEM) e devolve
   os PAGAMENTOS, deduplicados por venda."""
import re, collections, openpyxl

RE_PG = re.compile(r'^(.+?):\s*R\$\s*([\d.]+,\d{2})$')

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
        try: itens[chave] += float(r[I['Vr. Total']] or 0)
        except (TypeError, ValueError): pass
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
    return vendas, sem_pagamento, itens
