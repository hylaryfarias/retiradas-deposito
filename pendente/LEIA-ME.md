# O rabicho do Teknisa

Desde 08/12/2026 o Teknisa e carimbado pela **data de relogio** (decisao dela
em 08/12), mas o export continua vindo na janela do **dia de operacao**: 05h de
um dia ate 05h do seguinte.

As duas coisas nao casam, entao **todo export deixa um rabicho**: a madrugada
do dia SEGUINTE, que pelo calendario e daquele dia e nao vai aparecer no export
de amanha (ele comeca as 05h).

**Entao o rabicho tem de ser guardado e somado na rodada do dia seguinte.** E o
que mora aqui.

| Arquivo | O que e | Vai na rodada de |
|---|---|---|
| `outro_2026-12-14_madrugada.xlsx` | 00h-02h de 14/12, R$ 23.711,64, do export de 30/11 a 14/12 | **14/12** |

> O de 11/12 (R$ 23.504,80) ja foi consumido na rodada de 14/12 e apagado.

## Como usar

Desde 11/12 a fonte e o **`Vendas-Realizadas-Por-Caixa.xlsx`**, que ja separa
por dia de calendario sozinho:

```bash
python3 ler_por_caixa.py <Vendas-Realizadas-Por-Caixa.xlsx> /tmp/outro
```

Ele escreve um xlsx por dia. O dia da frente sai **sem a madrugada** (o export
comeca as 05h), entao e somar este arquivo nele, forma a forma, antes de passar
no `--outro-sistema`. O ultimo dia que sair e o rabicho novo: guardar aqui e
apagar o antigo.

> **A ponta que ficou para tras, de proposito:** a madrugada de 08/12 ja tinha
> entrado em 07/12 pela regra velha, entao o `SEM_MADRUGADA_EM` a descartou e o
> 08/12 saiu curto dela, uma vez so. Foi o custo conhecido da virada e nao se
> repete.

> **O JEITO DE ACABAR COM ISSO e o export vir por dia de calendario** (00h as
> 23h59). Pedido a ela, ainda sem resposta. Enquanto nao vier, o rabicho e
> obrigatorio: sem ele o dia sai ~R$ 23 mil curto.
