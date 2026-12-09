"""Le o `Manutencao dos Lancamentos de Caixa` do Teknisa.

Um arquivo por CAIXA e TURNO, aba `Sheet1`, cabecalho na linha 1:
`Tipo de Movimento · Nr. Movto. · Nr. Venda · Horario de inclusao ·
Tipo Recebimento · Valor · Nr. Envelope · Codigo NSU · Observacao ·
Nr. da Movimentacao CNC · Nota Fiscal`

A identidade que fecha, venda a venda:

    valor da venda = Entrada + Conta Cliente - Saida

`Conta Cliente` e o A PRAZO (conta assinada) e `Saida` e o troco, que so
aparece em DINHEIRO. `Abertura` (fundo de caixa) e `Sangria` nao entram.

**`Cancelado` tambem nao** -- e a venda cancelada NAO existe no relatorio
geral. Ela nao soma nada, mas se o numero dela entrar no conjunto usado para
descobrir de que caixa o arquivo e, o teste de continencia falha e o arquivo
INTEIRO cai como orfao. Em 07/12 uma venda de R$ 38,20 cancelada derrubou
R$ 7.115,41 da BIGG'S 07 caixa 002 assim.
"""
import openpyxl

# os unicos tipos que entram na identidade da venda
MOV_CONTA = ('Entrada', 'Conta Cliente', 'Saída')


def sinal(mov):
    """Quanto o lancamento soma na venda: +1, -1 ou 0."""
    if mov in ('Entrada', 'Conta Cliente'):
        return 1
    if mov == 'Saída':
        return -1
    return 0


def ler_caixa(caminho):
    """-> [{mov, movto, venda, hora, forma, valor}], uma linha por lancamento."""
    livro = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    aba = livro[livro.sheetnames[0]]
    try:
        aba.reset_dimensions()
    except AttributeError:
        pass
    it = aba.iter_rows(values_only=True)
    cab = [str(c or '').strip() for c in next(it)]
    I = {c: i for i, c in enumerate(cab)}
    linhas = []
    for r in it:
        if r is None or not r[I['Tipo de Movimento']]:
            continue
        try:
            valor = float(r[I['Valor']] or 0)
        except (TypeError, ValueError):
            valor = 0.0
        linhas.append({
            'mov': str(r[I['Tipo de Movimento']]).strip(),
            'movto': str(r[I['Nr. Movto.']] or '').strip(),
            'venda': str(r[I['Nr. Venda']] or '').strip().lstrip('0'),
            'hora': str(r[I['Horário de inclusão']] or '').strip(),
            'forma': str(r[I['Tipo Recebimento']] or '').strip(),
            'valor': valor,
        })
    livro.close()
    return linhas
