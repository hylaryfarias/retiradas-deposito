#!/usr/bin/env python3
"""Tira do relatorio de pedidos do iFood o VALE gasto DENTRO do app.

    python3 ler_pedidos_ifood.py relatorio-pedidos_*.xlsx

Esse dinheiro e o buraco que a Hylary diagnosticou em 07/12: *"o iFood ele nao
repassa esse valor. Vem pela propria adquirente mesmo. La no iFood ele desconta
isso como pago na entrega"*.

Ou seja, o pedido pago com vale dentro do iFood:

  * entra na venda como PAGAMENTO ONLINE no Cloudfy, sem rotulo de voucher;
  * NAO entra no repasse do iFood -- medido no proprio relatorio, onde essas
    linhas saem com VALOR LIQUIDO **negativo** (o iFood cobra a comissao e nao
    repassa a comida);
  * CAI NA CONTA pela operadora, no mesmo prazo e com a mesma taxa do vale da
    maquininha -- 84% do valor em D+15 util (medido no extrato da Alelo, que
    reproduz liquida_voucher_em() em 1.522 de 1.522 transacoes).

Entao ele e uma PERNA A MAIS do voucher na entrada prevista, e **nunca** entra
na venda bruta: ali ele ja esta dentro do PAGAMENTO ONLINE, e somar de novo
contaria a mesma venda duas vezes.

So contam as operadoras de vale-refeicao do PAT, que sao as que pagam direto ao
estabelecimento. O `Outros vales`, o `VOUCHER` e o `IFOOD MEAL VOUCHER` saem com
liquido POSITIVO no relatorio -- o iFood repassa esses --, e por isso ficam de
fora. `Dinheiro` e `Pgto na Entrega` tambem saem positivos: nao precisam de
ajuste nenhum.

O carimbo e o DIA DE CALENDARIO do pedido, que e a convencao da operadora: foi
assim que a fatia Alelo deste relatorio bateu 96,7% com o extrato da Alelo em
14 dias.
"""
import argparse
import collections
import csv
import datetime
import os
import sys

# as operadoras do PAT que pagam direto ao estabelecimento. Alelo e VR estao
# medidas (3,60% e D+15 util nas duas); Ticket e Sodexo/Pluxee entram pela
# mesma familia, como o mapa de formas ja faz desde 26/11.
OPERADORAS_PAT = ('VR', 'SODEXO', 'ALELO', 'TICKET')
SAIDA_PADRAO = 'voucher_ifood.csv'


def eh_vale_pat(forma):
    """O campo pode trazer VARIAS formas separadas por virgula (venda dividida).
    Basta uma ser vale do PAT para a linha contar."""
    for parte in str(forma or '').upper().split(','):
        parte = parte.strip()
        if 'VALE REFEI' in parte and any(o in parte for o in OPERADORAS_PAT):
            return True
    return False


def ler_pedidos(caminho):
    """-> {date: valor}, pelo dia de calendario do pedido."""
    import openpyxl
    wb = openpyxl.load_workbook(caminho, read_only=True)
    ws = wb.worksheets[0]
    ws.reset_dimensions()
    linhas = ws.iter_rows(values_only=True)
    cab = [str(c).strip() if c is not None else '' for c in next(linhas)]
    try:
        i_forma = cab.index('FORMA DE PAGAMENTO')
    except ValueError:
        raise SystemExit(
            f'{caminho}: nao tem a coluna FORMA DE PAGAMENTO -- esse export e '
            'antigo. Puxar o relatorio de pedidos de novo.')
    i_status = cab.index('STATUS FINAL DO PEDIDO')
    i_itens = cab.index('VALOR DOS ITENS (R$)')
    i_incentivo = cab.index('INCENTIVO PROMOCIONAL DA LOJA (R$)')
    i_data = cab.index('DATA E HORA DO PEDIDO')

    por_dia = collections.defaultdict(float)
    dias_vistos = set()
    for linha in linhas:
        if not linha or linha[i_status] is None:
            continue
        # a regra de limpeza de sempre: descartar so os CANCELADO
        if str(linha[i_status]).strip().upper() == 'CANCELADO':
            continue
        bruto = linha[i_data]
        if not isinstance(bruto, datetime.datetime):
            bruto = datetime.datetime.strptime(str(bruto)[:16], '%d/%m/%Y %H:%M')
        dias_vistos.add(bruto.date())
        if not eh_vale_pat(linha[i_forma]):
            continue
        # itens - incentivo da loja: o mesmo espelho do PAGAMENTO ONLINE do
        # Cloudfy, e a base que bateu com o extrato da Alelo
        por_dia[bruto.date()] += (float(linha[i_itens] or 0)
                                  - float(linha[i_incentivo] or 0))
    # dia sem vale nenhum e zero medido, nao dia faltando -- tem de ser gravado,
    # senao o script do relatorio avisa que nao tem o dia e ninguem entende
    for dia in dias_vistos:
        por_dia.setdefault(dia, 0.0)
    return dict(por_dia)


def ler_csv(caminho):
    if not os.path.exists(caminho):
        return {}
    guardado = {}
    with open(caminho, newline='', encoding='utf-8') as fh:
        for linha in csv.DictReader(fh, delimiter=';'):
            dia = datetime.datetime.strptime(linha['DATA'], '%d/%m/%Y').date()
            guardado[dia] = float(linha['VALOR'].replace('.', '').replace(',', '.'))
    return guardado


def gravar_csv(caminho, dados):
    with open(caminho, 'w', newline='', encoding='utf-8') as fh:
        escritor = csv.writer(fh, delimiter=';')
        escritor.writerow(['DATA', 'VALOR'])
        for dia in sorted(dados):
            escritor.writerow([dia.strftime('%d/%m/%Y'),
                               f'{dados[dia]:.2f}'.replace('.', ',')])


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('arquivos', nargs='+', help='relatorio-pedidos_*.xlsx')
    p.add_argument('--saida', default=SAIDA_PADRAO,
                   help=f'caderno do vale no iFood (padrao: {SAIDA_PADRAO})')
    args = p.parse_args()

    guardado = ler_csv(args.saida)
    antes = dict(guardado)
    for caminho in args.arquivos:
        novos = ler_pedidos(caminho)
        if not novos:
            print(f'AVISO: {caminho} nao trouxe nenhum pedido.', file=sys.stderr)
            continue
        dias = sorted(novos)
        print(f'{os.path.basename(caminho)[:60]}: {dias[0]:%d/%m} a {dias[-1]:%d/%m}, '
              f'{len(dias)} dia(s), R$ {sum(novos.values()):,.2f} de vale')
        # rodar o mesmo dia duas vezes REGRAVA, nao duplica -- igual ao caderno
        guardado.update(novos)

    gravar_csv(args.saida, guardado)
    mexidos = [d for d in guardado if antes.get(d) != guardado[d]]
    print(f'{args.saida}: {len(guardado)} dia(s), {len(mexidos)} gravado(s) agora.')

    # buraco no meio do caderno estraga a perna sem avisar: o dia que falta sai
    # como zero na previsao, nao como erro
    if guardado:
        dias = sorted(guardado)
        falta = [dias[0] + datetime.timedelta(days=n)
                 for n in range((dias[-1] - dias[0]).days + 1)
                 if dias[0] + datetime.timedelta(days=n) not in guardado]
        if falta:
            print('AVISO: faltam no meio do caderno: '
                  + ', '.join(f'{d:%d/%m}' for d in falta), file=sys.stderr)


if __name__ == '__main__':
    main()
