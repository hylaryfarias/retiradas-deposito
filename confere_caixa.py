"""Confere o caixa a caixa do Teknisa contra o `Vendas-Realizadas-no-Perodo`.

    python3 confere_caixa.py Vendas-Realizadas-no-Perodo.xlsx 'pasta/*.xlsx'

Sai com uma linha por (loja, caixa, dia): quanto o caixa a caixa soma, quanto
o relatorio geral diz, a diferenca e quantas vendas divergem. **A coluna
`falta` e a que salva o dia** -- foi ela que mostrou a BIGG'S 07 cx 002 com
`FALTA` em 07/12, quando um arquivo inteiro estava caindo como orfao.

CONVENCAO DE DIA -- decisao dela em 08/12: *"no cloudfy vc vai continuar
fazendo isso, mas pro teknisa vamos considerar a data de relogio ok"*. As 4
(hoje 5) lojas do Teknisa passam a ser carimbadas pelo CALENDARIO.

Isso FECHA o furo da madrugada dessas lojas em vez de abrir: a adquirente
carimba o cartao pela data de calendario, entao a venda da 01h de um dia
liquida com aquele dia e entra em D+1 dali. O balde de calendario ja poe ela
no lugar certo, sem precisar do arrasto que o --cupons faz para o Cloudfy.
"""
import collections
import datetime
import glob
import sys

import ler_vrp
from caixa import ler_caixa, MOV_CONTA, sinal

CALENDARIO_TEKNISA = True

# A madrugada do PRIMEIRO dia sob a regra nova ja entrou no dia anterior pelo
# dia de operacao -- e ja foi para a previsao que saiu. Conta-la de novo DOBRA
# aquele pedaco. So no dia da virada os lancamentos antes das 05h sao
# descartados; de 09/12 em diante e calendario puro.
SEM_MADRUGADA_EM = datetime.date(2026, 12, 8)
HORA_ABERTURA = 5

DIA_SEMANA = ['seg', 'ter', 'qua', 'qui', 'sex', 'SAB', 'DOM']
brl = lambda x: f'{x:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def balde(texto):
    """'dd/mm/aaaa HH:MM:SS' -> o dia a que o lancamento pertence, ou None.

    None = descartar (so acontece na madrugada do dia da virada)."""
    dt = datetime.datetime.strptime(texto, '%d/%m/%Y %H:%M:%S')
    if CALENDARIO_TEKNISA:
        if dt.hour < HORA_ABERTURA and dt.date() == SEM_MADRUGADA_EM:
            return None
        return dt.date()
    return (dt.date() - datetime.timedelta(days=1)
            if dt.hour < HORA_ABERTURA else dt.date())


def ler_geral(caminho):
    """-> (por dia, bloco de identificacao, valor de cada venda).

    `bloco` e `valores` dizem de que loja e caixa um arquivo e; `g` soma o dia.
    """
    vendas, sem, itens, brinde_item = ler_vrp.ler(caminho)
    g = {}
    bloco = collections.defaultdict(set)
    valores = {}
    brinde = {}
    for ch, v in list(vendas.items()) + list(sem.items()):
        loja = v['unidade'].split(' - ', 1)[1].split(' / ')[0]
        valor = (sum(p for _, p in v['pagamentos']) if v['pagamentos']
                 else itens[ch])
        dia = balde(v['data'] + ' ' + v['hora'])
        # TODA venda entra na identificacao, inclusive a que o balde descarta:
        # tirar daqui faz o arquivo inteiro virar ORFAO.
        bloco[(loja, ch[1])].add(int(ch[2]))
        # `valores` fica com o valor CHEIO, porque ele serve ao desempate de
        # arquivo ambiguo contra a soma crua do caixa, que tambem e cheia.
        valores[(loja, ch[1], int(ch[2]))] = valor
        # O BRINDE DE ANIVERSARIANTE sai da venda -- decisao dela em 09/12,
        # para o card bater com o painel de faturamento. Sai so o ITEM do
        # brinde, nunca a venda inteira: uma comanda de aniversario pode ter
        # refeicao paga junto, e ali o que e brinde e so o presente.
        b = brinde_item.get(ch, 0.0)
        if b:
            brinde[(loja, ch[1], int(ch[2]))] = b
            valor -= b
        if dia is None:
            continue
        g.setdefault((loja, ch[1], dia), {})[int(ch[2])] = valor
    return g, bloco, valores, brinde


def ler_todos(padroes, bloco, valores, brinde=None):
    """Junta os arquivos de caixa, cada um na sua (loja, caixa, dia)."""
    cx = collections.defaultdict(dict)
    formas = collections.defaultdict(lambda: collections.defaultdict(float))
    orfaos, repetidos, ambiguos = [], [], []
    vistos = set()
    brinde = brinde or {}
    for p in sorted(sum([glob.glob(x) for x in padroes], [])):
        linhas = ler_caixa(p)
        # so as vendas que tem movimento que conta -- ver caixa.py
        vs = {int(r['venda']) for r in linhas
              if r['venda'] and r['mov'] in MOV_CONTA}
        dono = [k for k in bloco if vs and vs <= bloco[k]]
        if not dono:
            orfaos.append((p.rsplit('/', 1)[-1], len(vs),
                           min(vs) if vs else 0, max(vs) if vs else 0))
            continue
        if len(dono) > 1:
            # ARMADILHA: o Nr. Venda COLIDE entre lojas (a BIGG'S 05 cx 001 vai
            # de 249 a 312 e a BIGG'S 08 cx 002 de 280 a 347). Conter o conjunto
            # nao basta -- desempatar pelo VALOR de cada venda.
            soma = collections.defaultdict(float)
            for r in linhas:
                if r['venda']:
                    soma[int(r['venda'])] += sinal(r['mov']) * r['valor']
            acertos = lambda k: sum(
                1 for n, v in soma.items()
                if abs(valores.get((k[0], k[1], n), -1) - v) <= 0.005)
            dono.sort(key=acertos, reverse=True)
            ambiguos.append((p.rsplit('/', 1)[-1], dono[0],
                             acertos(dono[0]), len(soma), dono[1]))
        loja, caixa = dono[0]
        # ARMADILHA: o MESMO arquivo pode vir duas vezes no zip. A chave
        # (loja, caixa, Nr. Movto., hora) mata a repeticao -- Nr. Movto.
        # reinicia a cada abertura, entao sozinho nao serve.
        novas = sum(1 for r in linhas
                    if (loja, caixa, r['movto'], r['hora']) not in vistos)
        if linhas and not novas:
            repetidos.append((p.rsplit('/', 1)[-1], loja, caixa, len(vs)))
            continue
        uteis = []
        for r in linhas:
            if not r['venda']:
                continue
            marca = (loja, caixa, r['movto'], r['hora'])
            if marca in vistos:
                continue
            vistos.add(marca)
            s = sinal(r['mov']) * r['valor']
            if not s:
                continue
            d = balde(r['hora'])
            if d is None:
                continue
            uteis.append((int(r['venda']), r['forma'].strip().upper(), d, s))
        # abate o brinde de aniversariante no MAIOR lancamento positivo da
        # venda. Com uma forma so -- que e o caso de todas as vendas de brinde
        # vistas ate agora -- isso e exato; numa venda dividida em varias
        # formas o total da venda cai certo e so a atribuicao por forma pode
        # ficar um centavo deslocada.
        maior = {}
        for i, (n, _f, _d, s) in enumerate(uteis):
            ch = (loja, caixa, n)
            if ch in brinde and s > 0 and (
                    ch not in maior or s > uteis[maior[ch]][3]):
                maior[ch] = i
        for ch, i in maior.items():
            n, f, d, s = uteis[i]
            uteis[i] = (n, f, d, s - min(brinde[ch], s))
        for n, f, d, s in uteis:
            if not s:
                continue
            cx[(loja, caixa, d)][n] = cx[(loja, caixa, d)].get(n, 0) + s
            formas[d][f] += s
    return cx, formas, orfaos, repetidos, ambiguos


def main():
    geral, bloco, valores, brinde = ler_geral(sys.argv[1])
    cx, formas, orfaos, repetidos, ambiguos = ler_todos(sys.argv[2:], bloco, valores, brinde)
    print(f"{'loja / caixa':<32}{'dia':<8}{'caixa a caixa':>16}"
          f"{'geral':>14}{'dif':>9}{'vd dif':>8}")
    por_dia = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for k in sorted(set(geral) | set(cx)):
        loja, caixa, dia = k
        g, c = geral.get(k, {}), cx.get(k, {})
        sg, sc = sum(g.values()), sum(c.values())
        divergentes = sum(1 for n in set(g) | set(c)
                          if abs(g.get(n, 0) - c.get(n, 0)) > 0.005)
        a = por_dia[dia]
        a[1] += sg
        a[0] += sc if c else 0.0
        a[2] += sg if not c else 0.0
        valor_cx = brl(sc) if c else 'FALTA'
        print(f'{loja + " cx " + caixa:<32}{dia:%d/%m}   {valor_cx:>16}'
              f'{brl(sg):>14}{brl(sc - sg) if c else "":>9}'
              f'{divergentes if c else "":>8}')
    print()
    tc = tf = tg = 0.0
    for dia in sorted(por_dia):
        c, g, f = por_dia[dia]
        tc, tg, tf = tc + c, tg + g, tf + f
        print(f'  {dia:%d/%m} ({DIA_SEMANA[dia.weekday()]}): conferido '
              f'R$ {brl(c):>12}   falta R$ {brl(f):>10}   geral R$ {brl(g):>12}')
    print(f'  TOTAL   : conferido R$ {brl(tc)}   falta R$ {brl(tf)}   '
          f'geral R$ {brl(tg)}')
    for nome, n, a, b in orfaos:
        print(f'  ORFAO {nome}: {n} vendas, nr {a}-{b}')
    for nome, loja, caixa, n in repetidos:
        print(f'  REPETIDO {nome}: ja contado em {loja} cx {caixa} ({n} vendas)')
    for nome, esc, bate, total, outro in ambiguos:
        print(f'  AMBIGUO {nome}: cabia em {esc} e em {outro}; fiquei com o '
              f'primeiro ({bate} de {total} vendas batendo no valor)')
    return formas


if __name__ == '__main__':
    main()
