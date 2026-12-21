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
| `outro_2026-12-21_madrugada.xlsx` | 00h-04h de 21/12, R$ 25.336,09, do export de 17 a 21/12 | **21/12**, SE o export daquele dia nao cobrir |

> **O de 18/12 (R$ 16.424,01) NAO foi usado e foi apagado -- QUINTO export
> sobreposto seguido.** O de 21/12 veio de **17/12 10h a 21/12 04h** (cinco
> dias), entao 18, 19 e 20/12 sairam todos com `horas 00h-23h`.
>
> **Cinco vezes seguidas, e continua sem virar regra.** A tentacao de parar de
> guardar cresce a cada dia -- e e justamente ai que o dia que vier cortado as
> 05h sai ~R$ 16 mil curto, calado. **Guardar sempre, conferir a faixa de horas
> sempre, apagar quando nao entrar.** Custa dez segundos.
>
> **E o rabicho de 21/12 vai ate as 04h, nao as 02h** como os anteriores. A
> faixa de horas do export varia; e mais uma razao para ler o que o parser
> imprime em vez de supor.

> **O de 16/12 (R$ 15.927,26) NAO foi usado e foi apagado:** o export de 17/12
> veio de **15/12 10h a 17/12 01h**, entao o 16/12 saiu com `horas 00h-23h`.

> **O de 15/12 (R$ 9.917,59) NAO foi usado e foi apagado, pelo mesmo motivo do
> de 14/12:** o export de 16/12 veio de **14/12 10h a 16/12 02h**, entao o
> 15/12 saiu com `horas 00h-23h` -- completo, com a madrugada dentro. Somar o
> rabicho teria contado aquelas horas duas vezes.

> **ATENCAO -- O EXPORT PODE VIR SOBREPOSTO, E AI O RABICHO NAO ENTRA (15/12).**
> O export de 15/12 veio de **13/12 14h a 15/12 02h**, ou seja ele ja trazia o
> dia 14/12 INTEIRO (00h as 23h58). O rabicho de 14/12 que estava guardado aqui
> (R$ 23.711,64) teria sido contado **duas vezes**: o proprio export ja tinha
> R$ 23.880,87 nas mesmas horas -- e com R$ 169,23 a mais, porque o export
> velho parava as 02h e este vai ate 05h.
>
> **ENTAO A PRIMEIRA CONFERENCIA DE TODA RODADA E A HORA.** O `ler_por_caixa.py`
> imprime a faixa de horas de cada dia que escreve. Se o dia que vai para o
> `--outro-sistema` sair com `horas 00h-23h`, ele esta completo e o rabicho
> **nao entra** -- e para ser apagado. So quando sair `horas 05h-23h` (export
> comecando no corte) e que o rabicho do dia anterior tem de ser somado.

> O de 14/12 nao foi usado, pelo motivo acima, e foi apagado. O de 11/12
> (R$ 23.504,80) foi consumido na rodada de 14/12.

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
