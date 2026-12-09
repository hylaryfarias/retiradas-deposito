# O rabicho do Teknisa

Desde 08/12/2026 o Teknisa e carimbado pela **data de relogio** (decisao dela
em 08/12), mas o export `Vendas-Realizadas-no-Perodo` continua vindo na janela
do **dia de operacao**: 05h de um dia ate 05h do seguinte.

As duas coisas deixaram de casar, entao **todo export deixa um rabicho**: a
madrugada do dia SEGUINTE, que pelo calendario e daquele dia e nao vai aparecer
no export de amanha (ele comeca as 05h).

**Entao o rabicho tem de ser guardado e somado na rodada do dia seguinte.** E o
que mora aqui.

| Arquivo | O que e | Vai na rodada de |
|---|---|---|
| `outro_2026-12-09_madrugada.xlsx` | 00h-05h de 09/12, R$ 12.419,43, do export de 08/12 | **09/12** |

O jeito certo de usar: rodar o `monta_outro.py` passando **os dois** conjuntos
de arquivos de caixa (o de ontem e o de hoje) de uma vez -- ele separa por dia
sozinho e devolve o 09/12 inteiro. Se os arquivos de ontem ja nao existirem,
somar este xlsx com o do dia, forma a forma.

> **A ponta que ficou para tras, de proposito:** a madrugada de 08/12 ja tinha
> entrado em 07/12 pela regra velha, entao o `SEM_MADRUGADA_EM` a descarta e o
> 08/12 sai curto dela, uma vez so. Isso evita contar duas vezes e e o custo
> conhecido da virada.
