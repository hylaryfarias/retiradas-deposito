"""Do caixa a caixa, monta UM xlsx POR DIA no layout do
`Vendas-por-Tipo-de-Recebimento`, para o `--outro-sistema`.

    python3 monta_outro.py Vendas-Realizadas-no-Perodo.xlsx outro_ 'pasta/*.xlsx'

Sai `outro_2026-12-08.xlsx` etc., com o cabecalho que o `ler_outro_sistema()`
espera: `Unidade · Tipo de Recebimento · Entrada · Saida · Valor Total ·
Perc.(%)`. Depois e so:

    python3 gerar_relatorio.py cupons.xlsx \\
        --outro-sistema "08/12/2026=outro_2026-12-08.xlsx" --saida saida

A conferencia roda junto e imprime a tabela de sempre -- **ler a coluna
`falta`** antes de usar o arquivo.
"""
import sys

import openpyxl

import gerar_relatorio as G
from confere_caixa import ler_geral, ler_todos, brl

CABECALHO = ['Unidade', 'Tipo de Recebimento', 'Entrada', 'Saída',
             'Valor Total', 'Perc.(%)']


def main():
    geral_xlsx, prefixo, padroes = sys.argv[1], sys.argv[2], sys.argv[3:]
    geral, bloco, valores, brinde = ler_geral(geral_xlsx)
    cx, formas, orfaos, repetidos, ambiguos = ler_todos(padroes, bloco, valores, brinde)

    # a mesma conferencia do confere_caixa.py, para nao montar o arquivo as
    # cegas: se a coluna `falta` tiver valor, o dia esta incompleto.
    import collections
    por_dia = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for k in sorted(set(geral) | set(cx)):
        g, c = geral.get(k, {}), cx.get(k, {})
        a = por_dia[k[2]]
        a[1] += sum(g.values())
        if c:
            a[0] += sum(c.values())
        else:
            a[2] += sum(g.values())
            print(f'  ATENCAO: {k[0]} cx {k[1]} de {k[2]:%d/%m} nao veio no '
                  f'caixa a caixa -- faltam R$ {brl(sum(g.values()))}',
                  file=sys.stderr)
    for dia in sorted(por_dia):
        c, g, f = por_dia[dia]
        print(f'  {dia:%d/%m}: conferido R$ {brl(c)}   falta R$ {brl(f)}   '
              f'geral R$ {brl(g)}')
    for nome, n, a, b in orfaos:
        print(f'  ORFAO {nome}: {n} vendas, nr {a}-{b}')
    for nome, loja, caixa, n in repetidos:
        print(f'  REPETIDO {nome}: ja contado em {loja} cx {caixa}')
    for nome, esc, bate, total, outro in ambiguos:
        print(f'  AMBIGUO {nome}: fiquei com {esc} ({bate}/{total} no valor)')

    desconhecidas = set()
    for dia in sorted(formas):
        linhas = {f: v for f, v in formas[dia].items() if abs(v) > 0.005}
        total = sum(linhas.values())
        livro = openpyxl.Workbook()
        aba = livro.active
        aba.title = 'sheet1'
        aba.append(CABECALHO)
        for forma, valor in sorted(linhas.items(), key=lambda x: -x[1]):
            base = G.CANAL_OUTRO_SISTEMA.sub('', forma).strip()
            if (base not in G.FORMAS_OUTRO_SISTEMA
                    and base not in {x.upper() for x in G.FORMAS_IGNORADAS}):
                desconhecidas.add(forma)
            # a Saida (troco) ja esta liquida dentro do valor
            aba.append(['TEKNISA', forma, round(valor, 2), 0,
                        round(valor, 2),
                        round(valor / total * 100, 2) if total else 0])
        nome = f'{prefixo}{dia:%Y-%m-%d}.xlsx'
        livro.save(nome)
        print(f'{dia:%d/%m/%Y}  {len(linhas)} formas  R$ {brl(total):>12}  -> {nome}')

    print('\nformas DESCONHECIDAS (fora do mapa e fora das ignoradas): '
          + (', '.join(sorted(desconhecidas)) if desconhecidas else 'nenhuma'))


if __name__ == '__main__':
    main()
