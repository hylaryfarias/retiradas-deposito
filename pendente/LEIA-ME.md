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
| `outro_2026-12-30_madrugada.xlsx` | 00h-01h de 30/12, R$ 16.778,90, do export de 28 a 29/12 | **30/12**, SE o export daquele dia nao cobrir |

> **O de 29/12 (R$ 9.176,84) NAO foi usado e foi apagado -- DECIMO export
> sobreposto seguido.** O export de 30/12 traz o 29/12 inteiro, madrugada
> inclusa (00h R$ 6.174,94 + 01h R$ 3.741,35), ate as 23h.

> **E AQUI O TESTE DE `horas 00h-23h` FALHOU PELA PRIMEIRA VEZ -- NAO CONFIAR
> SO NELE (30/12).** O export de 30/12 trouxe o **28/12 tambem marcado
> `horas 00h-23h`**, e mesmo assim ele esta **R$ 22.058,01 CURTO**: a janela
> comecou as 05h e a madrugada inteira (00h R$ 17.921,09 + 01h R$ 3.275,04 +
> 02h R$ 908,86) ficou de fora. O que fez a faixa dizer `00h` foi **uma venda
> solta de R$ 46,84**.
>
> As 414 vendas que faltam estao espalhadas em 6 das 7 lojas (BIGGS 02
> −5.490,47 · BIGGS 07 −4.275,55 · BIGGS 13 −4.475,08 · BIGGS 05 −4.221,82 ·
> BIGGS 04 −3.469,63 · BIGGS 06 −125,60), ou seja **nao e loja faltando, e
> hora**. Nao teve efeito nenhum: o 28/12 ja tinha sido processado na vespera
> com o numero cheio, e a rodada de hoje usa o 29/12.
>
> **O TESTE QUE PRESTA, e ele e de um segundo: comparar o RABICHO GUARDADO com
> a madrugada do mesmo dia no export novo.**
>
> | | |
> |---|---|
> | madrugada do export novo **>=** o rabicho guardado | o dia esta completo -- **apagar** o rabicho |
> | madrugada do export novo **muito menor** | o dia veio cortado -- **somar** o rabicho |
>
> Aqui: 29/12 guardado R$ 9.176,84 contra R$ 9.916,29 no export novo (ele vai
> ate as 05h, o velho parava as 01h) -> dentro, apagar. E o 28/12 guardado
> R$ 21.953,04 contra R$ 46,84 -> cortado, entraria.
>
> **A faixa de horas continua valendo como primeira olhada**, mas ela so pega
> o corte quando NENHUMA venda cai na primeira hora. Uma venda de R$ 46,84
> basta para ela mentir.

> **O de 28/12 (R$ 21.953,04) NAO foi usado e foi apagado -- NONO export
> sobreposto seguido.** O export de 29/12 veio de **26/12 10h a 29/12 01h**, e
> o 28/12 saiu com `horas 00h-23h`.
>
> **E o 27/12 saiu em R$ 114.561,01 nos DOIS exports, ao centavo** -- conferencia
> de graca, dia completo em dois exports diferentes da o mesmo numero.

> **O de 23/12 (R$ 20.304,70) NAO foi usado e foi apagado -- OITAVO export
> sobreposto seguido.** O export de 28/12 veio de **22/12 10h a 28/12 02h**, e
> o 23/12 saiu com `horas 00h-23h`.
>
> **E ele trouxe um dia que o Cloudfy nao tem: 24/12, so 00h-03h
> (R$ 34.479,76).** Nenhuma loja abriu no dia 24 -- o que existe e a madrugada
> da noite de operacao de 23/12, que pelo calendario e 24/12. Esse dia entra
> no `--outro-sistema` como os outros; o script agora cria o dia quando o
> Cloudfy nao o tem.

> **O de 22/12 (R$ 20.732,47) NAO foi usado e foi apagado -- SETIMO export
> sobreposto seguido.** O de 23/12 veio de **20/12 14h a 23/12 02h**, entao 21 e
> 22/12 sairam com `horas 00h-23h`. O 22/12 que foi para o `--outro-sistema`
> estava completo, com a madrugada dentro -- somar o rabicho teria contado
> R$ 20 mil duas vezes.
>
> **E o 21/12 saiu em R$ 132.411,48 nos DOIS exports, ao centavo** -- o de
> ontem e o de hoje. Vale como conferencia de graca: dia completo em dois
> exports diferentes tem de dar o mesmo numero.
>
> **Sete vezes seguidas, e continua sem virar regra.** A tentacao de parar de
> guardar cresce a cada dia -- e e justamente ai que o dia que vier cortado as
> 05h sai ~R$ 20 mil curto, calado. **Guardar sempre, conferir a faixa de horas
> sempre, apagar quando nao entrar.** Custa dez segundos.
>
> **E a faixa de horas do rabicho VARIA:** 02h, 04h, 01h, agora 02h. E mais
> uma razao para ler o que o parser imprime em vez de supor.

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
