# Relatório diário de vendas — Grupo Ragga

São **dois envios** por dia, e cada um tem seu script:

| Envio | Quando | Script | Saída |
|---|---|---|---|
| **1. Venda bruta + entrada prevista** | de manhã, quando ela manda os PDFs | `gerar_relatorio.py` | quadrinho PNG + `texto_whatsapp.txt` |
| **2. Entradas do dia (recebimento real)** | depois, quando ela passa o que entrou | `gerar_entradas.py` | `texto_entradas.txt` |

O envio 2 é o **complemento** do 1: ele confronta o que entrou de verdade
contra a previsão que foi mandada no envio 1.

# Envio 1 — venda bruta e entrada prevista

## O que fazer quando o PDF chegar

```bash
python3 gerar_relatorio.py <pdf-do-periodo> --mes-anterior <pdf-de-um-mes-atras> --saida saida
```

Ela manda **dois** PDFs: o do período atual e o do **mesmo intervalo do mês
anterior** (ex.: 04-07/09 + 04-07/08). O segundo serve só para o voucher D+30.

> **O SEGUNDO ARQUIVO JÁ NÃO É OBRIGATÓRIO — tem o `historico_vendas.csv`.**
> Bronca dela em 28/10: *"eu já mando esses relatórios faz mais de um mês, vc
> precisa ir gravando isso"*. Estava certa: eu pedia de volta um dia que já
> tinha passado por mim, porque não guardava nada.
>
> Agora **toda rodada grava no `historico_vendas.csv`** cada dia do arquivo, já
> agrupado por `GRUPOS` (`DATA;FORMA;VALOR;FILIAIS`) — inclusive os dias que
> `--dia` deixa de fora e **os do `--mes-anterior`**, porque ela mandou aquele
> dia e ele não precisa ser pedido outra vez. Rodar o mesmo dia duas vezes
> **regrava**, não duplica.
>
> O `--mes-anterior` ficou de fora na primeira versão: em 29/10 o 28/09 passou
> pelo script e **não entrou no caderno**, que é justamente o dia que ela
> manda como par do voucher. Corrigido no mesmo dia.
>
> Quando falta `--mes-anterior`, o script calcula a data de um mês atrás de
> cada dia do período (`um_mes_antes()`, que trata mês curto: 31/03 → 28/02) e
> monta o voucher D+30 com o que achar no caderno, dizendo no console quais
> dias usou e quais faltam. Flags: `--historico-vendas outro.csv` e
> `--sem-historico-vendas`.
>
> Semeado em 28/10 com 39 dias e já em **42** (08–29/09 e 08–28/10).
> Falta **30/09 e 01–07/10** — esses dias nunca vieram como cupons.

> **ARMADILHA: relatório filtrado por loja.** O 27/09 chegou em 28/10 com
> **uma filial só** (ROBS, 132 cupons, R$ 6.658,66 contra os ~R$ 215 mil de um
> domingo) — o filtro de filial tinha ficado marcado no Cloudfy. Gravar aquilo
> envenenaria o voucher D+30 de um mês inteiro depois, sem ninguém perceber.
> Por isso o script conta as filiais do xlsx e, abaixo de `FILIAIS_MINIMAS`
> (10), **avisa e não grava**. O dia normal tem 16 ou 17.

> **A BIGG'S 07 SAIU DO CLOUDFY — migração de sistema, 19 ou 20/11/2026.** Ela
> avisou em 23/11: *"nós mudamos de sistema no biggs 07, dai tenho que exportar
> outro relatorio a parte"*. O relatório de cupons simplesmente **não traz mais
> essa loja**, e foi assim que apareceu: o bloco de 20 a 22/11 veio com **15
> filiais** nos três dias, contra 17 em todos os dias úteis anteriores, e o
> sábado 21/11 (R$ 276.178,65) ficou **abaixo do menor dos 10 sábados do
> caderno** (R$ 294.620,74 a R$ 346.093,34).
>
> **O caderno está limpo até 18/11** — 18/11 tem 17 filiais e 20/11 tem 15, então
> o corte caiu entre os dois. Nada retroativo para consertar.
>
> **O `FILIAIS_MINIMAS` de 10 não pega mais nada.** Ele foi feito para o caso
> extremo (o 27/09 com uma filial só); uma queda de 17 para 15 passa tranquila
> por ele. Quem pegou foi o olho na contagem e a comparação do sábado contra o
> caderno — **conferir as duas coisas em toda rodada**, porque a próxima loja a
> migrar vai aparecer exatamente assim.
>
> **RESOLVIDO: a loja que faltava era a MAPOLI, e ela só não vendeu.** O
> relatório de 24/11 veio com **16 filiais**, que é exatamente 17 − BIGG'S 07, e
> a MAPOLI está nele. Ou seja, os três dias em 15 (20 a 22/11) foram feriado +
> fim de semana sem venda nessa loja, não uma segunda migração. **Não perguntar
> de novo.**
>
> **CONFIRMADO POR ELA EM 30/11, e vira regra de calendário: *"mapoli nao abre
> fim de semana e feriado"*.** Não é loja sem venda por acaso — ela **não
> abre**.
>
> **A REDE TEM 17 LOJAS, e é com as 17 que o dia fecha** — correção dela no
> mesmo dia, *"nao sao 13 filiais, sao 17 no total"*, depois de eu escrever
> "13 filiais" sem dizer de qual arquivo. **13 e 12 são quantas aparecem no
> CLOUDFY**, não quantas existem:
>
> | | Lojas |
> |---|---:|
> | Rede | **17** |
> | − em migração (BIGG'S 05, 06, 07, 08), que vão no export do PDV novo | 4 |
> | = no Cloudfy em dia útil | **13** |
> | − MAPOLI, que não abre fim de semana nem feriado | 1 |
> | = no Cloudfy em sábado, domingo e feriado | **12** |
>
> Foi exatamente o que apareceu no bloco 27 a 29/11: sexta 13, sábado e
> domingo 12, mais as 4 do PDV novo nos três dias. **Ao falar de contagem no
> chat, dizer sempre "no Cloudfy"** — sem isso o número lê como tamanho da
> rede, que é o que aconteceu aqui.
>
> **E isso muda a leitura do `conferir_lojas.py` no fim de semana:** a MAPOLI
> vai sair como `FALTA` todo sábado e domingo, com um valor estimado pela
> mediana de dias em que ela **abriu**. É ruído esperado — **ignorar a MAPOLI
> em dia não útil**, e não somar o valor dela no "quanto o dia está perdendo".
>
> A conferência que vale daqui para a frente: **o dia normal tem 16 filiais no
> Cloudfy enquanto só a BIGG'S 07 estiver no export à parte** — e **13** desde
> que 05, 06 e 08 migraram junto —, e a venda bruta só fecha depois de somar o
> PDV novo. O total da rede não mudou: são **17 lojas**.

> **A BIGGS 13 MIGROU EM 08/12, e agora são CINCO no Teknisa.** O Cloudfy de
> 08/12 veio com **12 filiais** e o `Vendas-Realizadas-no-Perodo` com **5**,
> incluindo `0013 - BIGGS 13 - ARTHUR THOMAS`. 12 + 5 = 17, então **nada
> falta** — mas a conta de referência mudou de novo:
>
> | | Lojas |
> |---|---:|
> | Rede | **17** |
> | − no Teknisa (BIGG'S 05, 06, 07, 08 e **13**) | 5 |
> | = no Cloudfy em dia útil | **12** |
> | − MAPOLI, que não abre fim de semana nem feriado | 1 |
> | = no Cloudfy em sábado, domingo e feriado | **11** |

> **E A BIGGS 13 SÓ ABRE ATÉ AS 15h NA TERÇA — regra de calendário dela, 09/12.**
> No primeiro dia dela no Teknisa (terça 08/12) a loja fez R$ 2.923,36 com os
> três caixas abrindo entre 09h30 e 10h50 e fechando com sangria até as 15h03,
> enquanto todas as outras lojas iam até a madrugada. Eu levantei como possível
> export curto e perguntei; a resposta foi ***"biggs 13 so abre ate as 15h nas
> terças"***. **O dia estava completo. Não perguntar de novo.**
>
> É a segunda loja com horário próprio, depois da MAPOLI — e as duas se
> parecem no sintoma: a loja aparece pequena ou ausente e isso **não** é
> problema de arquivo. Antes de acusar o export, **conferir se aquele dia da
> semana é dia de funcionamento daquela loja**.
>
> O que sustentou a pergunta, e vale manter como teste: **export truncado não
> inventa movimento de fechamento**. Os três caixas tinham `Abertura` e
> `Sangria` — ou seja, fecharam de verdade. Era o sinal certo, só que eu li
> como "estranho" em vez de "a loja fechou".

> **A ISAIAS 02 - ALPHAVILLE SÓ ABRE NO ALMOÇO NA SEGUNDA — terceira loja com
> calendário próprio, e eu levantei falso alarme em 15/12.** O Cloudfy de
> segunda 14/12 trouxe a loja com **R$ 2.071,42 e venda só às 13h e 14h**,
> contra R$ 8,6 a 17,6 mil nos três dias anteriores. Eu comparei com sexta,
> sábado e domingo, estimei ~R$ 7,9 mil de venda faltando e levei a ela como
> loja que parou de registrar.
>
> Ela respondeu com a pergunta certa — ***"mas o alphaville abre na segunda?
> confere"*** — e puxou a loja sozinha de 14/11 a 14/12. **As cinco segundas
> têm a mesma cara:**
>
> | Segunda | Cupons | Horas | Total |
> |---|---:|---|---:|
> | 16/11 | 59 | 15h | 2.522,66 |
> | 23/11 | 74 | 12h–15h | 2.966,15 |
> | 30/11 | 81 | 11h–14h | 2.947,02 |
> | 07/12 | 59 | 12h–14h | 2.671,62 |
> | **14/12** | **50** | **13h–14h** | **2.071,42** |
> | *terça 08/12, para comparar* | *167* | *12h–23h* | *12.303,61* |
> | *sexta 11/12, para comparar* | *188* | *00h · 12h–23h* | *13.847,92* |
>
> **O 14/12 é uma segunda normal** — a mais fraca das cinco (−25% da média das
> outras quatro), mas o mesmo formato. **Nada falta. Não perguntar de novo.**
>
> **A LIÇÃO, que já estava escrita aqui desde 09/12 e eu não apliquei:** antes
> de acusar o export, **conferir se aquele dia da semana é dia de funcionamento
> daquela loja**. Eu não tinha nenhuma segunda daquela loja no disco e comparei
> contra sexta/sábado/domingo assim mesmo — ou seja, **usei a régua errada em
> vez de dizer que não tinha régua**. Quando faltar o mesmo dia da semana da
> loja, o certo é **pedir a loja isolada**, que é o que ela fez e custa dois
> cliques, e não derivar o buraco de um dia de semana diferente.
>
> São três lojas com horário próprio, e todas aparecem do mesmo jeito (loja
> pequena ou ausente, sem ser problema de arquivo):
>
> | Loja | Regra | Desde |
> |---|---|---|
> | MAPOLI | não abre fim de semana nem feriado | 30/11 |
> | BIGGS 13 | só até as 15h na terça | 09/12 |
> | **ISAIAS 02 - ALPHAVILLE** | **na segunda só o almoço** | **15/12** |

> **MAIS DUAS MIGRARAM: BIGGS 04 em 09/12 e BIGGS 02 em 10/12 — são SETE no
> Teknisa.** O `Vendas-Realizadas-no-Perodo` de 09 a 11/12 traz as duas, e o
> Cloudfy as perde exatamente nos mesmos dias:
>
> | Loja | Cloudfy 08/12 | Cloudfy 09/12 | Cloudfy 10/12 | Teknisa |
> |---|---:|---:|---:|---|
> | BIGGS 04 - WINSTON | 21.354,59 | **—** | — | desde **09/12** |
> | BIGGS 02 - SANTOS DUMONT | 19.696,15 | 16.085,66 | **—** | desde **10/12** |
>
> **As duas viradas foram limpas, no corte das 05h** — nada de loja meia-vazia
> como o 18/11 da BIGG'S 07. A prova está na primeira hora de venda no
> Teknisa: a BIGGS 04 estreia às **10h51 de 09/12** e a BIGGS 02 às **11h42 de
> 10/12**, enquanto as lojas antigas abrem o dia às 00h00. Ou seja, a madrugada
> do primeiro dia de cada uma ficou no **Cloudfy do dia anterior**, que é onde
> ela sempre esteve — nada se perde e nada conta duas vezes.
>
> A conta de referência, de 10/12 em diante:
>
> | | Lojas |
> |---|---:|
> | Rede | **17** |
> | − no Teknisa (BIGG'S 02, 04, 05, 06, 07, 08 e 13) | 7 |
> | = no Cloudfy em dia útil | **10** |
> | − MAPOLI, que não abre fim de semana nem feriado | 1 |
> | = no Cloudfy em sábado, domingo e feriado | **9** |

> **A MAPOLI NÃO APARECEU NA QUINTA 10/12 — RESPONDIDO: 10/12 É FERIADO
> MUNICIPAL.** O Cloudfy de 10/12 veio com **9 filiais** quando a conta pede
> 10, e a que falta é a MAPOLI. Eu levantei três causas possíveis (feriado
> municipal, loja fechada, export) e perguntei; ela respondeu em 11/12:
> ***"Dia 10 é feriado municipal"***.
>
> **Então é a regra dela de 30/11 funcionando** — *"mapoli nao abre fim de
> semana e feriado"* —, só que num feriado que o `FERIADOS` não tinha, porque
> até aqui a lista só trazia os nacionais. **Nada falta no dia: 9 filiais é o
> número certo de um feriado**, igual a sábado e domingo. **Não perguntar de
> novo.**
>
> **A LIÇÃO: feriado municipal aparece primeiro como loja sumida.** A MAPOLI é
> o detector — ela é a única que fecha —, e a contagem de filiais cai de 10
> para 9 exatamente como num fim de semana. Quando a contagem vier em 9 num
> dia útil, **a primeira hipótese passa a ser feriado municipal**, não export.

> **E O FERIADO MUNICIPAL ENTROU NO `FERIADOS`, o primeiro da lista.** No mesmo
> recado ela mandou somar os dois dias num bloco só — *"o quadro é somado os,
> igual do fim de semana"* —, que é o comportamento de um dia que **não
> liquida**. Era a confirmação que faltava: estava escrito aqui que municipal
> entraria *"quando ela confirmar quais param a liquidação"*.
>
> `datetime.date(2026, 12, 10)` — aniversário de Londrina, onde está a maior
> parte da rede.
>
> **O que isso mudou na previsão de 11/12**, e é o motivo de o bloco importar:
>
> | | Dois dias separados | **Bloco único** |
> |---|---|---|
> | Cartão + Pix | 09/12 → 10/12 e 10/12 → 11/12 | **os dois → 11/12** |
> | Voucher | 25/11 em 10/12, 26/11 em 11/12 | **25/11 + 26/11 → 11/12** |
> | Previsto de 11/12 | R$ 160.471,39 | **R$ 288.929,59** |
>
> **Faltam os outros feriados municipais.** Londrina e Maringá têm mais de um
> no ano, e a lista só tem este. **Pedir o calendário municipal dela** em vez
> de descobrir um por um quando a MAPOLI sumir.

> **A MADRUGADA DO ÚLTIMO DIA SAI DO BLOCO; A DOS DIAS DE DENTRO FICA — e foi
> aqui que eu errei em 11/12.** O `ler_cupons()` devolve
> `madrugada_fonte = madrugadas.get(ultimo)` — só a do **último dia** —, e o
> arrasto é gravado com `origem = dias_usados[-1]`. Então no bloco de 09 a
> 10/12 só a madrugada de **10/12** é descontada e adiada (R$ 3.926,34 para
> 14/12), enquanto a de 09/12 **continua dentro** do cartão + Pix do bloco — que
> é onde ela tem de estar: pelo calendário ela é dia 10/12, a adquirente carimba
> por calendário, e 10/12 + D+1 = 11/12, que é o dia previsto do bloco.
>
> **O FURO: eu tinha rodado o 09/12 SOLTO antes**, e aquela rodada gravou
> `11/12/2026;…;09/12/2026` no `pos_meia_noite.csv`. O bloco leu essas linhas
> como arrasto e **somou a madrugada de 09/12 por cima dela mesma** —
> R$ 3.929,98 líquidos contados duas vezes, e a previsão saiu R$ 288.929,59 em
> vez de **R$ 284.999,61**. O quadrinho e o texto já tinham ido para ela; tive
> de corrigir e remandar.
>
> **A REGRA, que desfaz o que estava escrito aqui: rodar o dia solto e depois o
> bloco NÃO é seguro.** O bloco grava o arrasto dele com origem no **último**
> dia, então as linhas de origem de um dia **de dentro** não são regravadas —
> ficam lá e são consumidas como se fossem de outro dinheiro. **Antes de rodar
> um bloco, apagar do `pos_meia_noite.csv` as linhas cuja `ORIGEM` seja um dia
> de dentro do bloco**: elas foram escritas sob um modelo que o bloco
> substitui. Depois conferir que a saída diz `depois da meia-noite  nada
> guardado`.
>
> **A CONFERÊNCIA DE 30 SEGUNDOS, que é o que pegou:** somar o caderno à mão
> contra o bruto que o bloco imprimiu. Aqui foi CRED 48.407,35 + 58.303,45 =
> 106.710,80 contra os 105.266,38 do console — diferença de 1.444,42, que é
> **só** a madrugada de 10/12. Se, além disso, o console mostrar uma linha de
> `depois da meia-noite`, ela é duplicata. **Fazer essa conta em todo bloco.**

> **O DEFEITO DAS VENDAS SEM FORMA PIOROU DE NOVO: 82,4% em 09 a 11/12.** A
> série que começou com *"só a BIGG'S 07"* em 25/11 e estava em 80,3% em 03/12
> agora pega as sete lojas, e duas delas quase inteiras:
>
> | Loja | Com forma | Sem forma | % sem |
> |---|---:|---:|---:|
> | BIGGS 08 - PARA | 82,71 | 10.959,47 | **99,3%** |
> | BIGGS 07 - JAMIL | 2.725,44 | 51.977,49 | **95,0%** |
> | BIGGS 13 - ARTHUR THOMAS | 3.095,34 | 29.627,00 | 90,5% |
> | BIGGS 02 - SANTOS DUMONT | 3.668,20 | 15.686,62 | 81,0% |
> | BIGGS 05 - PORTUGAL | 11.761,17 | 37.559,05 | 76,2% |
> | BIGGS 04 - WINSTON | 11.955,68 | 31.324,69 | 72,4% |
> | BIGGS 06 - HIGIENOPOLIS | 6.312,27 | 8.115,62 | 56,2% |
> | **Total** | **39.600,81** | **185.249,94** | **82,4%** |
>
> **Consequência prática: sem o caixa a caixa não sai card nenhum.** O
> relatório geral dá o total do dia (a soma dos itens fecha a venda sem forma),
> mas não dá a forma de 82% dele — e a entrada prevista inteira depende da
> forma. **O caixa a caixa deixou de ser conferência e virou a fonte.**

> **O RABICHO AGORA É DE SETE LOJAS, e cresceu junto.** A madrugada de 11/12
> que veio dentro do export de 09 a 10/12 vale **R$ 23.504,80** — contra
> R$ 12.419,18 do rabicho anterior, porque são duas lojas a mais e um sábado
> chegando. Ele continua tendo de ser guardado e somado na rodada do dia
> seguinte, como está no `pendente/LEIA-ME.md`.

### O `Vendas-Realizadas-Por-Caixa.xlsx` — A FONTE, desde 11/12

Ela mandou em 11/12 com a pergunta certa: *"veja se esse aqui fecha por forma
de pagamento, sem ter que olhar caixa por caixa"*. **Fecha — e ele aposenta o
caixa a caixa.** Num arquivo só vem tudo o que a rotina precisava de três:

| | `Vendas-Realizadas-no-Perodo` | caixa a caixa | **Por Caixa** |
|---|---|---|---|
| Forma de pagamento | **82,4% sem** | 100% | **100%** |
| Loja | sim | **não tem** | sim |
| Item a item (funcionário, brinde) | sim | **não** | sim |
| Hora | sim | sim | sim |
| Arquivos por dia | 1 | **83** | **1** |

| | |
|---|---|
| Aba | `sheet1` |
| Cabeçalho | linha 1: `Unidade · · · · · · Código · Produto · Qtde. · Un. · Pr. Unit. · Desc. · Acrés. · Vr. Total · Comanda Agrup. · Consum. Comanda Agrup.` |
| Granularidade | **uma linha por ITEM** |

As colunas 2 a 6 **não têm título no cabeçalho** e trazem o rótulo dentro do
texto — por isso o parser vai por posição, não por nome:

```
Unidade       0003 BIGGS 02 - SANTOS DUMONT     <- SEM hífen depois do código
Caixa         001 CAIXA 01
Venda         Nr: 0000000003 -  Data Venda: 10/12/2026 18:21:56 - Cupom:
Cliente       Cliente/Consumidor: CLIENTE PADRAO /
Vendedor      Vendedor: 3003  /
Recebimento   Recebimento: PLUXEE (POS) - R$: 145.24
```

**TRÊS ARMADILHAS, todas medidas em 09 a 11/12:**

1. **É por ITEM, e a forma se REPETE em cada item** — igual ao geral.
   Deduplicar por `(Unidade, Caixa, Nr, Data)`; somar as linhas conta o
   pagamento tantas vezes quantos forem os itens.
2. **Venda dividida vem CONCATENADA na mesma célula, sem separador:**
   `Recebimento: MASTER CREDITO (POS) - R$: 7.7Recebimento: PIX (POS) - R$: 20`.
   Ler a célula como uma forma só perde a segunda. Tem de ser `findall`. São
   79 vendas em três dias.
3. **O valor vem com PONTO decimal** (`R$: 145.24`), ao contrário do geral, que
   vem em padrão BR (`R$ 145,24`). Usar `float()` direto, nunca o `brl()`.

> **E o DINHEIRO não traz troco.** Nas 382 vendas em dinheiro de 09 a 11/12 a
> soma dos pagamentos fecha com a soma dos itens em **zero**. É diferente do
> caixa a caixa, onde o troco é uma `Saída` que precisa ser subtraída — aqui
> não existe `Entrada − Saída`, o número já é o que ficou.

**A VALIDAÇÃO, contra o relatório geral dos mesmos três dias:**

| | |
|---|---:|
| Vendas no Por Caixa | 4.411 |
| Vendas no geral | 4.411 |
| Casadas pela chave | **4.411** — zero só de um lado |
| Dessas, em que o geral tem a forma | 953 |
| **Formas idênticas nessas 953** | **953, zero divergências**, 15 formas |
| Pagamentos × itens, no arquivo todo | 224.850,75 × 224.850,70 — **5 centavos** |

Os 5 centavos são cinco arredondamentos de R$ 0,01 do iFood, todos no caixa 005
da BIGG'S 05. E o total por dia reproduz o geral exatamente, menos o
`TAXA EXTRA` (regra dela de 01/12) e o brinde (regra dela de 09/12).

> **O QUE ISSO PROVA SOBRE O CHAMADO DO TEKNISA: o dado EXISTE, quem perde é o
> export.** Nos mesmos três dias o `Vendas-Realizadas-no-Perodo` vem com
> **82,4% das vendas sem forma de pagamento** e este vem com **zero**. Não é
> venda lançada sem forma no PDV — é o relatório geral que não traz o campo.
> **Reabrir o chamado dizendo isso**, que é muito mais específico do que
> *"sumiu a forma"*: o pedido é o geral voltar a trazer o que o Por Caixa já
> traz.

> **ELE NÃO RESOLVE O RABICHO.** A janela do export continua sendo o **dia de
> operação** (05h às 05h), enquanto o carimbo é de **calendário** — então o
> primeiro dia sai sem a madrugada e o último dia é só madrugada. Em 09 a
> 11/12: o 09/12 começou às 10h51 e o 11/12 terminou às 02h. **O rabicho
> continua obrigatório** (`pendente/`), e o que acaba com ele é o export vir
> por dia de calendário — pedido a ela, ainda sem resposta.

**O parser é o `ler_por_caixa.py`, na raiz:**

```bash
python3 ler_por_caixa.py <Vendas-Realizadas-Por-Caixa.xlsx> /tmp/outro
```

Ele deduplica, abate o brinde no maior lançamento da venda, grita prato de
funcionário e brinde acima de R$ 0,01 (reusa o aviso do `ler_vrp.py`) e escreve
**um xlsx por dia de calendário** no layout do tipo de recebimento, com os nomes
de forma do próprio PDV — quem traduz é o `FORMAS_OUTRO_SISTEMA`, na hora do
`--outro-sistema`. Somar o rabicho do dia anterior no primeiro dia antes de usar.

> **O caixa a caixa não precisa mais ser pedido.** Ele continua valendo como
> conferência independente se algum dia o Por Caixa ficar sob suspeita, mas
> pedir 83 exports por dia para obter o que um arquivo dá é custo dela, não meu.
> O `confere_caixa.py` e o `monta_outro.py` ficam no repositório.

### A VENDA BRUTA DO TEKNISA É "QUANTO FOI VENDIDO", NÃO "QUANTO FOI PAGO" (14/12)

**Pedido dela, depois de três rodadas de diferença contra o painel de
faturamento:** *"vcs precisam chegar no mesmo numero. Eu uso as duas conversas
pra fazer coisas diferentes, mas que os dois falam de vendas. Precisam ser
exatamente iguais"*. O painel é tocado em **outra conversa**, e os dois números
vão para o mesmo lugar.

**A regra do painel foi reconstruída e reproduzida AO CENTAVO em 11, 12 e
13/12.** Por venda do Teknisa:

```
base = Vr. Total dos itens - itens de aniversariante - itens de funcionario
```

e a `base` é distribuída nas formas assim:

| Caso | O que se faz |
|---|---|
| **Venda interna** (todo o pagamento em `FORMAS_IGNORADAS`) | fica como está; o `gerar_relatorio` exclui depois **e mostra no console** |
| **Venda normal** | as formas entram com o próprio valor; sobra ou falta contra a `base` é acertada no **maior** lançamento |
| **Venda MISTA** (parte em forma ignorada, parte em forma de verdade) | a parte ignorada vai para **`SEM FORMA DEFINIDA`** — entra na venda, fica **fora** da previsão |

**O que mudou de verdade, e são três coisas pequenas que somavam R$ 77,88 no
bloco:**

1. **O consumo de funcionário sai pelo PRODUTO, não pela forma.** Os itens
   `FUNC *` são lançados a R$ 0,01 e quase sempre pagos numa forma **normal** —
   a forma `FUNCIONARIO DIURNO/NOTURNO` só aparece quando o caixa usa aquele
   botão. Vale R$ 1,44 a R$ 2,25 por dia (144 a 225 itens).
   `MARCA_PRODUTO_FUNCIONARIO` no topo do `ler_por_caixa.py`.
2. **A base da venda é o ITEM, não o pagamento.** Isso absorve o
   arredondamento de centavo do iFood — a venda de 12/12 02h09 na BIGG'S 07
   tem pagamento R$ 71,50 para itens de R$ 65,00. Era o R$ 6,51 que aparecia
   todo sábado.
3. **A venda MISTA deixou de inflar a forma de verdade.** O alvo do acerto
   do item 2 passou a ser `base − ignoradas`, então a parte fechada no botão
   de taxa extra não é mais empurrada para dentro do Pix da mesma venda.

> **A VENDA MISTA É SEMPRE ERRO DE CAIXA, e agora ela GRITA.** O caso que
> apareceu: **BIGGS 04, 11/12 23h48, caixa 003, venda 550** — R$ 98,40 de
> itens pagos como `PIX (POS) R$ 8,50` + **`TAXA EXTRA` R$ 89,90**. O operador
> fechou comida no botão de taxa extra. O aviso sai com loja, data, hora e a
> forma, e **não muda número nenhum** — quem decide o que fazer com o
> lançamento é ela.
>
> No arquivo de 30/11 a 14/12 são **15 vendas, R$ 595,38**, a maior de
> R$ 140,00 (BIGG'S 07, 01/12 23h00).

> **A PARTE IGNORADA DA VENDA MISTA FICA COM O PRÓPRIO NOME E SAI DA VENDA —
> correção dela no mesmo 14/12.** Eu tinha mandado a parte em `TAXA EXTRA`
> para `SEM FORMA DEFINIDA`, pela regra de 03/12 (*"a venda bruta é o
> relatório inteiro"*), e foi assim que o 11/12 bateu com o painel dela.
> Ela cortou: ***"taxa extra vc nao considera como faturamento"*** e, em
> seguida, ***"a 'forma' pra registrar é 'taxa extra' mesmo"***.
>
> Ou seja: **taxa extra é taxa extra em qualquer venda**, pura ou mista, e
> `FORMAS_IGNORADAS` vale para as duas. Não é exceção à regra de 03/12 — essa
> continua valendo para forma que eu **não sei** classificar; aqui a forma é
> conhecida e ela decidiu em 01/12 que não é recebimento.
>
> **Isso tirou R$ 89,90 do 11/12** (R$ 274.170,05 → **R$ 274.080,15**), e é o
> único dia do bloco com venda mista. **O painel de faturamento precisa da
> mesma regra**, senão os dois voltam a divergir nesse valor — avisado a ela.
>
> `SEM FORMA DEFINIDA` saiu de `FORMAS_CONHECIDAS` e do
> `FORMAS_OUTRO_SISTEMA`: nada mais emite esse nome.

**A entrada prevista NÃO muda** — a previsão de 14/12 saiu R$ 516.313,64
contra R$ 516.313,65 da regra antiga, **um centavo**, e não mexeu nem com a
correção da venda mista. Tudo o que mexeu vive
fora de `CARTAO_E_PIX`.

> **O QUE NÃO SE FAZ: regravar o caderno de 01 a 10/12.** A regra vale de
> 11/12 em diante. Mexer para trás moveria o voucher D+15 de dias cuja
> previsão já foi enviada e invalidaria as 16 medições de previsto ×
> realizado. Ela confirmou em 14/12 (*"nao"*) quando eu perguntei.

> **A LIÇÃO: quando dois painéis discordam, reconstruir a REGRA do outro, não
> caçar o valor.** Eu passei três rodadas explicando diferenças uma a uma
> (madrugada, taxa extra, arredondamento) e sobrava sempre um resíduo. O que
> resolveu foi montar quatro modelos candidatos e testar cada um contra os
> três dias: o certo bate em **zero nos três**, os errados erram em todos.
> Resíduo que sobra depois de explicar é sinal de que a regra ainda não foi
> entendida — não de que o valor é pequeno.

### O `FILIAIS_MINIMAS` VIROU FALSO POSITIVO, e isso CALA o caderno (11/12)

O 10/12 veio com **9 filiais no Cloudfy** — que é o número certo (10 em dia útil
menos a MAPOLI, que faltou) — e o script **não gravou o dia no caderno**,
porque `FILIAIS_MINIMAS` era **10**.

O número foi escolhido em 28/10, quando o Cloudfy tinha 16 ou 17 filiais. Com
sete lojas no Teknisa ele tem 10 em dia útil e 9 em fim de semana e feriado:
**a migração passou por baixo da trava.**

> **E essa falha é pior que a que ela evita, porque é silenciosa.** A trava não
> avisa e segue: ela **cala o caderno**, e o dia some do voucher D+15 de quinze
> dias depois sem ninguém ver. Pegou porque eu li o console inteiro — é
> literalmente a lição do `GOOD CARD` de 03/12.

**Baixado para 3.** Preserva o caso que criou a trava (o 27/09 com uma filial
só) e não encosta em nenhum dia legítimo, mesmo que mais lojas migrem.

> **Em troca, ele já não serve de conferência.** A conferência que vale é
> **contar as filiais contra a tabela acima e rodar o `conferir_lojas.py`
> quando o número vier diferente** — foi assim que a saída da BIGG'S 07
> apareceu, não pela trava.

### O OUTRO relatório do Teknisa (`Vendas-Realizadas-no-Perodo.xlsx`)

Ela mandou em 30/11 para validar: *"vou ter que mandar outro tipo de relatório
do teknisa entao, valida por favor se funciona. É o mais proximo que eu achei
do cloudfy"*. **Funciona, e é muito melhor que o de tipo de recebimento** —
tem tudo o que falta nele: **data, hora, loja, modalidade e cupom fiscal**.

| | |
|---|---|
| Aba | `sheet1` |
| Cabeçalho | linha 1: `Unidade · Venda · Código · Produto · Qtde. · Un. · Pr. Unit. · Desc. · Acrés. · Vr. Bruto · Vr. Total · Ab. Comanda` |
| Granularidade | **uma linha por ITEM**, não por venda |

A coluna `Venda` é uma string com tudo dentro, separada por `|`: **8 campos
fixos** e depois **uma entrada por forma de pagamento**:

```
Caixa : 001 | Nr. Ven.: 0000000057 | Dt. Ven.: 27/11/2026 19:26:23 |
Cup./N. Fiscal: 000000044 | Cli./Cons.:  | Vend.: ... | Valor Repique: 0 |
Modalidade: Balcao | PIX (POS): R$81,15
```

> **ARMADILHA PRINCIPAL: ele é por ITEM, e a forma se REPETE em cada item.**
> Uma venda de 3 itens traz as mesmas `PIX (POS): R$81,15` três vezes. Somar
> as linhas conta o pagamento 3 vezes. **Deduplicar por venda**, com a chave
> `(Unidade, Caixa, Nr. Ven., Dt. Ven.)`.
>
> Venda dividida em várias formas aparece com vários campos no fim (já vistos
> até 5: `DINHEIRO | VISA DEBITO | MASTER CREDITO | ELO DEBITO | PLUXEE`). Não
> dá para ler só o último campo — é do 9º em diante, cada um casando
> `^(.+?):\s*R\$\s*([\d.]+,\d{2})$`.

**A validação, contra o `Vendas-por-Tipo-de-Recebimento` do mesmo período:**

| Loja | Relatório novo | Tipo de recebimento | |
|---|---:|---:|---|
| BIGG'S 05 | 89.824,69 | 89.824,69 | **exato** |
| BIGG'S 06 | 28.496,18 | 28.496,18 | **exato** |
| BIGG'S 08 | 23.737,63 | 23.737,63 | **exato** |
| **BIGG'S 07** | **26.011,38** | **104.772,58** | **falta R$ 78.761,20** |

> **O FURO É SÓ DA BIGG'S 07: 1.501 vendas vêm SEM A FORMA DE PAGAMENTO.** A
> string acaba no `Modalidade:` e não traz forma nenhuma. **O valor não se
> perde** — os itens dessas vendas somam exatamente os R$ 78.761,20 que
> faltam, e nas vendas que têm forma `soma dos itens == soma dos pagamentos`
> ao centavo. É só o rótulo da forma que falta, em **75% da loja**.
>
> Nas outras três lojas **não falta nenhuma**. **Ela abriu chamado no sistema
> em 30/11** (*"ja solicitei a correção pro sistema"*) — então isso é
> pendência do Teknisa, não pergunta para repetir a ela. Enquanto não voltar
> corrigido, a BIGG'S 07 vai no export de tipo de recebimento **por dia**, e a
> rotina está completa assim. **Quando o relatório geral passar a trazer a
> forma dessa loja, o export por dia deixa de ser necessário** — conferir
> forma a forma antes de parar de pedir.
>
> **A modalidade salva uma parte:** `Delivery IFood` → `IFOOD` em **99,9%**
> (R$ 68.953,48 de R$ 69.009,29). As outras modalidades não preveem forma
> nenhuma — `Comanda`, `Mesa`, `Balcao` e `Delivery Call Center` espalham por
> 8 a 21 formas. Então dá para recuperar o iFood da BIGG'S 07 com segurança e
> **mais nada**.

> **ELE CARIMBA POR CALENDÁRIO (`Dt. Ven.`), e o de tipo de recebimento por
> DIA DE OPERAÇÃO.** A venda das 00h17 de 30/11 vem como `Dt. Ven.:
> 30/11/2026`, com a `Ab. Comanda` em 29/11 23:14. Os dois relatórios do
> Teknisa **não contam o dia do mesmo jeito**, e é preciso converter antes de
> comparar.

> **CORREÇÃO (30/11, mesmo dia): eu disse que o export de tipo de recebimento
> "leva a madrugada do dia seguinte junto, e ninguém vê". ESTÁ ERRADO.** Ele
> usa **dia de operação com corte às 05h — exatamente a convenção do
> Cloudfy**, e isso está provado: ela puxou a BIGG'S 07 em três arquivos, um
> por dia, e eles batem **ao centavo** com o relatório novo depois de mover a
> madrugada para a véspera:
>
> | Export | Calendário (`Dt. Ven.`) | **Operação (madrugada < 05h na véspera)** | O export diz |
> |---|---:|---:|---:|
> | 27/11 | 21.234,91 | **34.555,44** | **34.555,44** |
> | 28/11 | 40.421,99 | **41.661,88** | **41.661,88** |
> | 29/11 | 37.046,82 | **28.555,26** | **28.555,26** |
>
> Nenhum dos três bate pelo calendário e **os três batem pela operação**. Ou
> seja, o export "27 a 29" trazendo venda carimbada 30/11 **não é anomalia** —
> é o dia de operação 29/11 indo até as 05h de 30/11, igual ao Cloudfy sempre
> fez. O bloco de 27 a 29/11 estava certo, e o período do export também.
>
> **A lição:** antes de acusar um export de trazer período errado, **testar a
> outra convenção de dia**. Eu tinha as duas leituras na mão e só rodei uma.
> É o mesmo erro do 19/11, quando acusei o export da BIGG'S 07 e era eu.
>
> **O que sobra é o furo já conhecido, não um novo:** sem hora no export de
> tipo de recebimento, a madrugada dessas lojas **não se separa** para o dia
> seguinte como o `--cupons` faz com o Cloudfy. Na previsão de 30/11 isso vale
> **R$ 3.373,02 líquidos** medidos nas três lojas boas (R$ 9.853,99 brutos
> entre 00h e 02h), mais o pedaço da BIGG'S 07. É 0,7% do dia, e **agora dá
> para separar**, porque o relatório novo tem a hora.

### A DIVERGÊNCIA ENTRE OS DOIS RELATÓRIOS NÃO É DE VIRADA DE DIA (03/12)

Pergunta dela: *"o relatorio de vendas e o por tipo de recebimento está dando
divergencia da virada de dia. precisamos ajustar isso pra saber qual relatorio
vamos usar pra fazer a previsao"*.

**Medido nos dois dias que têm os dois arquivos (01 e 02/12). A convenção de
dia é a MESMA nos dois relatórios — o que muda é só o carimbo:**

| Dia | Tipo de recebimento | Geral por **calendário** | Geral por **operação** |
|---|---:|---:|---:|
| 01/12 | 71.205,49 | 60.720,51 (−10.484,98) | **71.205,49 (0,00)** |
| 02/12 | 61.970,28 | 67.078,96 (+5.108,68) | 62.953,86 (+983,58) |

**Sem converter, a diferença é de dez mil para um lado e cinco mil para o
outro — é isso que parece "virada de dia", e some com a conversão.**

**Loja a loja, com o corte de operação, três das quatro fecham em ZERO nos dois
dias:**

| Loja | 01/12 | 02/12 |
|---|---:|---:|
| BIGG'S 05 | 0,00 | 0,00 |
| BIGG'S 06 | 0,00 | 0,00 |
| BIGG'S 08 | 0,00 | 0,00 |
| **BIGG'S 07** | **0,00** | **+983,58** |

> **E a diferença da BIGG'S 07 NÃO É DE DATA — varrendo a hora de corte de 0h a
> 8h, ela é exatamente R$ 983,58 de 03h em diante**, sem mexer. Data mudaria o
> número; isso é valor.
>
> **A causa é o chamado que já está aberto.** Na BIGG'S 07 de 02/12:
>
> | | |
> |---|---:|
> | 194 vendas **com** forma | pagamentos R$ 13.033,32 = itens R$ 13.033,32, **ao centavo** |
> | 383 vendas **sem** forma | só itens: R$ 15.517,01 |
> | total do geral | R$ 28.550,33 |
> | o export de tipo de recebimento | R$ 27.566,75 |
>
> Ou seja: onde o relatório geral tem a forma, os dois números são **idênticos**.
> O buraco está inteiro nas vendas sem forma, onde o valor é inferido pelos
> itens — e aí ele erra 6,3%.

**A RESPOSTA À PERGUNTA DELA: para a previsão, o `Vendas-por-Tipo-de-Recebimento`
por dia.** Três razões, nesta ordem:

1. **Ele já vem no dia de operação**, igual ao Cloudfy — nenhuma conversão, nenhum
   lugar para errar.
2. **Ele tem a forma de pagamento das quatro lojas.** O geral não tem, na
   BIGG'S 07, em 66% das vendas (383 de 577 em 02/12).
3. **Nas três lojas boas ele bate ao centavo com o geral**, então não se perde
   nada ao usá-lo.

E **um arquivo só cobre as quatro lojas** — foi assim que o export chegou em
01 e 02/12, com a coluna `Unidade` separando todas.

> **O QUE SE PERDE, e vale dizer:** o de tipo de recebimento **não tem hora**,
> então a madrugada dessas lojas não se separa para o dia seguinte. Medido em
> 02/12, nas vendas que têm forma: **R$ 1.191,16 brutos de cartão + Pix até as
> 05h, R$ 1.182,52 líquidos** — cerca de 1% da previsão do dia. E isso é
> **piso**, porque as 383 vendas sem forma da BIGG'S 07 não entram nessa conta.
>
> O relatório geral é o único que separa isso, mas **só para as três lojas
> boas** — na BIGG'S 07 a madrugada sem forma não tem como ser rateada. Então
> hoje ele não resolve o problema inteiro, e trocar de fonte por causa de 1%
> abrindo mão da forma de 66% de uma loja é mau negócio.

> **O relatório geral continua sendo pedido, por duas coisas que só ele faz:**
> o **aviso de prato de funcionário** (precisa do item a item) e a **conferência
> contra o export**, que foi o que respondeu esta pergunta. **Quando o chamado
> do Teknisa voltar e a BIGG'S 07 passar a trazer a forma, ele vira o caminho
> principal** — aí ele ganha em tudo, porque traz a hora junto.

### PRATO DE FUNCIONÁRIO ACIMA DE R$ 0,01 TEM DE SER AVISADO

**Pedido dela em 30/11:** *"guarda na memoria que se tiver prato de
funcionario com valor maior de 0,01 me avisar"*.

**O consumo de funcionário é lançado a UM CENTAVO por item.** Os produtos têm
cadastro próprio — `FUNC HOT DOG FRANGO DUPLO`, `FUNC PF GRELHADO DE FRANGO`,
`FUNC PF TOSCANA`, `FUNC HOT DOG DUPLO BG` —, todos a R$ 0,01. Então **o valor
em reais não mede nada**: o que conta é a quantidade de itens. Em 27 a 29/11
foram 355 refeições nas quatro lojas, 87% delas no noturno, e isso vale
R$ 43,44 no card.

| Loja | Diurno | Noturno | Itens |
|---|---:|---:|---:|
| BIGG'S 05 | R$ 0,21 | R$ 0,86 | 107 |
| BIGG'S 06 | R$ 0,15 | R$ 40,16 | 42 |
| BIGG'S 07 | R$ 0,39 | R$ 1,47 | 186 |
| BIGG'S 08 | — | R$ 0,20 | 20 |

**O que motivou a regra:** a BIGG'S 06 tinha um `CBO CHEDDAR BURGUER` de
**R$ 39,90** às 19h10 de 28/11, pago como `FUNCIONARIO NOTURNO`. Produto de
venda normal, a preço cheio, numa forma que só deveria ter item de um centavo
— os outros 26 da loja naquele dia estavam todos a R$ 0,01. Tem cara de erro
de caixa.

**O `ler_vrp.py` agora grita sozinho** (`avisar_funcionario()`), listando loja,
data, hora, produto e valor de cada lançamento acima de R$ 0,01, com a soma.
**Ele não muda número nenhum** — quem decide o que fazer com o lançamento é
ela. `FORMAS_FUNCIONARIO` e `VALOR_FUNCIONARIO` ficam no topo do arquivo.

> **E ele olha o PREÇO UNITÁRIO, não o total da linha** — correção feita no
> dia seguinte, quando o arquivo grande acusou um `FUNC HOT DOG FRANGO DUPLO`
> de R$ 0,02 que era só **duas unidades** do item de um centavo. Falso
> positivo num aviso que existe para pegar anomalia estraga o aviso.

**O que a primeira varredura grande achou (18/11 a 01/12): 8 lançamentos,
R$ 222,35.** E eles vêm em **venda inteira**, não item solto:
`BIGG'S 07, 22/11 23:44` tem quatro itens somando R$ 114,00 (cheddar, pastel,
coca, maionese) e `BIGG'S 06, 26/11 21:53` tem dois somando R$ 49,89. Ou seja,
alguém fechou a comanda inteira na forma de funcionário.

> **Só funciona com o `Vendas-Realizadas-no-Perodo`**, que é item a item. O
> `Vendas-por-Tipo-de-Recebimento` só traz o total da forma, e ali R$ 40,16
> passa como se fosse normal. Mais uma razão para o relatório geral ser o
> caminho principal.
>
> **E na BIGG'S 07 o aviso é cego** enquanto o chamado não voltar: 75% das
> vendas dela vêm sem a forma de pagamento, então um prato caro lançado como
> funcionário ali não aparece. Dos R$ 1,86 dela, só R$ 0,63 passam pelo
> relatório geral.

### O BRINDE DE ANIVERSARIANTE — e por que ele acha o que o aviso de funcionário já não acha (09/12)

**Os 9 centavos que separavam o meu 08/12 do painel de faturamento dela têm
nome.** Ela perguntou a diferença, o painel dela achou a decomposição
(`DINHEIRO −R$ 0,06` e `A PRAZO −R$ 0,03`, todas as outras formas idênticas ao
centavo) e ela disse onde mora: ***"existe dentro do relatorio de vendas, como
cliente aniversariante"***.

**Ele não é forma de pagamento nem produto próprio — é o campo `Cli./Cons.` da
string `Venda`**, que vem com `ANIVERSARIANTE`. O produto é de venda normal
(`CBO 5 CHEESE BURGUER SALADA`, `BIGGS BROWNIE SORVETE INDIVIDUAL`).

Em 08/12 foram **15 vendas, R$ 0,34** nas 4 lojas do Teknisa — das quais
**R$ 0,09 no dia 08/12** (as outras caem em 09/12 pelo calendário), que é
exatamente a diferença entre os dois painéis. **Zero no Cloudfy**, e ali eu não
teria como ver de todo jeito: o cupom não traz produto nem cliente.

> **O TESTE É O QUE FOI COBRADO, NUNCA A COLUNA `Pr. Unit.`** — e isto é o
> contrário do que a leitura rápida sugere, porque **as lojas lançam de dois
> jeitos**:
>
> | Loja | `Pr. Unit.` | `Desc.` | `Vr. Total` |
> |---|---:|---:|---:|
> | BIGGS 05 | 0,01 | 0,00 | **0,01** |
> | BIGGS 06 | 39,90 | 39,89 | **0,01** |
>
> As duas deram o mesmo brinde. Olhar `Pr. Unit.` acusaria a BIGGS 06 de um
> hambúrguer de R$ 39,90 de graça, que é falso positivo — e falso positivo
> estraga o aviso, como já aconteceu com o funcionário em 01/12.

**O aviso entrou no `ler_vrp.py`**, no mesmo lugar do funcionário
(`MARCA_BRINDE`, `VALOR_BRINDE`), e dispara quando o valor cobrado por unidade
passa de R$ 0,01. Em 08/12 ele achou **um**: `BIGGS 08, 09/12 00h23,
BIGGS BROWNIE SORVETE INDIVIDUAL, R$ 0,20` — desconto de R$ 19,70 num item de
R$ 19,90, quando o certo seria R$ 19,89.

> **E ELE ENXERGA ONDE O AVISO DE FUNCIONÁRIO FICOU CEGO.** Em 08/12 o arquivo
> tem **zero** linhas com `FUNCIONARIO` na string `Venda` e **15** com
> `ANIVERSARIANTE` — porque a forma de pagamento sumiu em 80% das vendas
> (o chamado do Teknisa) e o `Cli./Cons.` não. Ou seja: **o brinde se
> identifica por um campo que o defeito não atingiu**, e por isso esse aviso
> funciona hoje enquanto o do funcionário depende do caixa a caixa.

**E O BRINDE SAIU DA VENDA BRUTA — decisão dela, 09/12: *"tira o brinde da
venda bruta tambem"***. Com isso o card de 08/12 passou de R$ 207.255,75 para
**R$ 207.255,66**, que é o painel de faturamento dela **ao centavo**.

> **Sai o ITEM do brinde, nunca a venda inteira.** Hoje toda venda de
> aniversariante tem um item só, mas uma comanda de aniversário pode ter
> refeição paga junto — e ali o brinde é só o presente. `ler_vrp.ler()`
> devolve o valor dos itens de brinde por venda e o `confere_caixa.py` abate
> isso no **maior lançamento positivo** daquela venda. Com uma forma só é
> exato; numa venda dividida em várias formas o total da venda cai certo e só
> a atribuição por forma pode ficar um centavo deslocada.
>
> **O `valores` do desempate fica com o valor CHEIO**, porque ele é comparado
> com a soma crua do caixa, que também é cheia. Abater nos dois lugares
> quebraria a identificação de arquivo ambíguo.
>
> **A entrada prevista NÃO muda** — o brinde vive em `DINHEIRO` e
> `VENDA A PRAZO`, e nenhuma das duas está em `CARTAO_E_PIX`. Conferido: o
> total previsto de 09/12 ficou idêntico, R$ 473.562,69.
>
> **E isso só alcança as 5 lojas do Teknisa.** O cupom do Cloudfy não traz
> produto nem cliente, então se houver brinde nas outras 12 ele continua
> dentro — em 08/12 não houve nenhum, e foi por isso que a diferença fechou
> exatamente.

### A ROTINA QUE FICOU (30/11): o geral para três lojas, o por dia só para a 7

Decisão dela depois da validação: *"eu vou tirar por dia aquele outro geral
entao, veja se funciona, so no 7"*. Ou seja:

| Arquivo | Para quem | Como vem |
|---|---|---|
| `Vendas-Realizadas-no-Perodo` | **BIGG'S 05, 06 e 08** | um só, cobrindo o período |
| `Vendas-por-Tipo-de-Recebimento` | **só a BIGG'S 07** | **um por dia** |

**Funciona, e foi conferido FORMA A FORMA** (não só no total, que era a
conferência fraca que eu tinha feito antes): nas três lojas boas o relatório
novo bate com o de tipo de recebimento em **59 formas, zero divergências** —
23 na BIGG'S 05, 19 na BIGG'S 06, 17 na BIGG'S 08, do `IFOOD` de R$ 33.482,67
ao `FUNCIONARIO DIURNO` de R$ 0,21.

**Como montar o dia a dia das quatro lojas:**

1. do relatório novo, agregar as três lojas boas por **dia de operação**
   (`Dt. Ven.` com hora < 05h indo para a véspera) e por forma;
2. da BIGG'S 07, pegar cada export de tipo de recebimento, que **já vem no dia
   de operação**;
3. juntar num xlsx por dia no layout do tipo de recebimento e passar
   `--outro-sistema "dd/mm/aaaa=arquivo"`.

Feito em 27 a 29/11, fecha exatamente: R$ 84.821,89 + R$ 93.801,02 +
R$ 68.208,17 = **R$ 246.831,08**, o mesmo total do arquivo único.

**E o caderno daqueles três dias foi reprocessado**, então o voucher D+15 de
12, 13 e 14/12 está limpo:

| Dia | Antes (tudo em 29/11) | Depois |
|---|---:|---:|
| 27/11 | 229.779,77 | **314.184,30** |
| 28/11 | 228.262,68 | **321.756,19** |
| 29/11 | 399.921,80 | **222.023,76** |

A previsão de 30/11 **não mudou** (R$ 470.129,43), porque o bloco inteiro
liquida no mesmo dia — repartir por dia só conserta o caderno.

O parser está em `ler_vrp.py`, na raiz. Quando a rotina estabilizar, ele entra
no `gerar_relatorio.py` como alternativa ao `ler_outro_sistema()`, junto com a
separação da madrugada dessas lojas, que agora é possível.

### O CAIXA A CAIXA RESOLVEU O FURO DAS VENDAS SEM FORMA (04/12)

**O defeito do Teknisa se espalhou para as quatro lojas.** Em 30/11 eu registrei
que era *"só da BIGG'S 07"*; varrendo todos os arquivos que ela já mandou, a
fatia da venda **sem forma de pagamento** no `Vendas-Realizadas-no-Perodo` é:

| Dia | BIGG'S 05 | BIGG'S 06 | BIGG'S 07 | BIGG'S 08 | Total |
|---|---:|---:|---:|---:|---:|
| 18 a 24/11 | 0% | 0% | **0%** | 0% | 0% |
| 25/11 | 0% | 0% | **32,5%** | 0% | 14,8% |
| 29/11 | 0% | 0% | 92,4% | 0% | 41,6% |
| **01/12** | **44,2%** | 0% | 82,9% | **98,5%** | 61,8% |
| 02/12 | 67,2% | **13,9%** | 55,3% | 99,5% | 59,9% |
| **03/12** | **74,4%** | **77,1%** | 84,6% | 91,2% | **80,3%** |

Começou **só na 07 em 25/11**, pegou a **05 e a 08 em 01/12** e a **06 em
03/12**. O chamado que ela abriu em 30/11 era de uma loja; hoje é do export
inteiro. **Reabrir dizendo isso**, com a tabela acima.

> **A LIÇÃO DA TABELA: medir a série antes de chamar de "problema de uma
> loja".** Eu tinha a informação para montar isso desde 01/12 — os arquivos
> estavam todos no disco — e só olhei o dia da frente. Um defeito que anda
> parece um defeito parado se você só mede uma vez.

#### O `Manutenção dos Lançamentos de Caixa` — um arquivo por caixa e turno

Ela mandou em 04/12, depois de eu pedir o caixa a caixa. **Ele tem a forma de
100% das vendas** e fecha com o relatório geral ao centavo.

| | |
|---|---|
| Aba | `Sheet1` |
| Cabeçalho | linha 1: `Tipo de Movimento · Nr. Movto. · Nr. Venda · Horário de inclusão · Tipo Recebimento · Valor · Nr. Envelope · Código NSU · Observação · Nr. da Movimentação CNC · Nota Fiscal` |
| Granularidade | **uma linha por lançamento de caixa** |

**A identidade que fecha, venda a venda:**

```
valor da venda = Entrada + Conta Cliente − Saída
```

| Tipo de Movimento | O que é | Entra? |
|---|---|---|
| `Entrada` | o recebimento | **soma** |
| `Conta Cliente` | é o **A PRAZO** (conta assinada) | **soma** |
| `Saída` | é o **troco**, só aparece em DINHEIRO | **subtrai** |
| `Abertura` | fundo de caixa | não |
| `Sangria` | dinheiro saindo do caixa | não |

> **O ARQUIVO NÃO DIZ DE QUE LOJA É, NEM DE QUE CAIXA.** Não tem coluna de
> unidade. **Quem identifica é o `Nr. Venda`**: o relatório geral traz a chave
> `(Unidade, Caixa, Nr. Ven., Dt. Ven.)`, então basta ver em qual bloco
> `(loja, caixa)` o conjunto de vendas do arquivo cabe inteiro.
>
> **NÃO identificar por número de venda solto** — eles colidem entre lojas e
> caixas (a BIGG'S 05 caixa 003 vai de 53 a 61 e a BIGG'S 08 caixa 002 de 255
> a 279). Tem de ser **o conjunto contido no bloco**, que é o que o
> `confere_caixa.py` faz.

> **UM CAIXA PODE VIR EM VÁRIOS ARQUIVOS — é a troca de turno.** O caixa 002
> da BIGG'S 07 veio em dois (205 + 6 = 211 vendas) e o 002 da BIGG'S 05 também
> (196 + 150 = 346). Só os dois juntos fecham. Como a junção é pelo número da
> venda, **a ordem e a quantidade de arquivos não importam** — é só jogar
> todos na pasta.

**A VALIDAÇÃO DE 03/12, que é o que autoriza usar isso:**

| Loja | Caixas | Caixa a caixa | Geral | Vendas divergentes |
|---|---:|---:|---:|---:|
| BIGG'S 05 | 4 | 29.022,32 | 29.022,32 | **0** |
| BIGG'S 06 | 1 | 8.765,30 | 8.765,30 | **0** |
| BIGG'S 07 | 4 | 29.048,31 | 29.048,31 | **0** |
| BIGG'S 08 | 2 | 5.071,88 | 5.071,88 | **0** |
| **Total** | **11** | **71.907,81** | **71.907,81** | **0 de 2.052** |

E não é só o valor: nas **46 vendas da BIGG'S 07 em que o geral também traz a
forma**, as formas do caixa são **idênticas às 46**. Ou seja, o caixa não está
só fechando o total — está confirmando a classificação onde dá para comparar.

**As 20 formas do dia caíram todas no `FORMAS_OUTRO_SISTEMA`, zero
desconhecidas**, e as três de `FORMAS_IGNORADAS` (TAXA EXTRA, FUNCIONARIO
DIURNO e NOTURNO, R$ 279,31) saíram da conta pela regra dela de 01/12.

> **ELE É MELHOR QUE O `Vendas-por-Tipo-de-Recebimento`, nas três pontas:**
>
> 1. **tem a forma de 100% das vendas**, inclusive as que o geral perdeu;
> 2. **tem a hora** (`Horário de inclusão`), então a madrugada dessas lojas
>    separa — coisa que o export de tipo de recebimento nunca permitiu;
> 3. **fecha contra uma fonte independente**, o relatório geral, venda a venda.
>    Não é confiar no arquivo: é o mesmo número por dois caminhos.
>
> O preço é o número de arquivos: **11 exports num dia**, um por caixa e turno.

> **E ELE DEVOLVE O AVISO DE PRATO DE FUNCIONÁRIO.** Em 03/12 o relatório geral
> acusou **um** lançamento a preço cheio (BIGG'S 06, 13h54, R$ 57,80) e o caixa
> acusou **dois** — o segundo é `BIGG'S 05, 17h47, venda 2683, R$ 57,50`, que
> o geral não via porque aquela venda estava sem forma. Com 80% das vendas sem
> forma, **o aviso do `ler_vrp.py` virou quase cego**; o caixa a caixa o
> recupera.
>
> O que o caixa **não** dá é o item: ele traz o total da venda, não
> `CBO CHEDDAR BURGUER R$ 49,90`. Então os dois se complementam — o geral diz
> *o que* foi lançado, o caixa diz *quantos* foram.

**Como montar o dia:** agregar os lançamentos de todos os caixas por forma
(`Entrada + Conta Cliente − Saída`), gravar num xlsx no layout do tipo de
recebimento (`Unidade · Tipo de Recebimento · Entrada · Saída · Valor Total ·
Perc.(%)`) e passar `--outro-sistema "dd/mm/aaaa=arquivo"`. Os scripts de
apoio ficaram no scratchpad da sessão (`caixa.py`, `confere_caixa.py`,
`monta_outro.py`) — **quando a rotina estabilizar, eles entram no repositório**.

> **TRÊS ARMADILHAS DO CAIXA A CAIXA, todas aprendidas em 07/12 e todas já
> tratadas no script.** As três estavam invisíveis no total do dia e só
> apareceram na conferência **venda a venda** contra o relatório geral.
>
> 1. **O MESMO ARQUIVO PODE VIR DUAS VEZES.** O ZIP de 07/12 trouxe dois
>    exports idênticos do caixa 002 da BIGG'S 07 de 04/12 (vendas 37141 a
>    37172). Somar os dois **dobrava** aquelas 27 vendas — R$ 11.353,72 no
>    lugar de R$ 9.734,81, **R$ 1.618,91 a mais**. Dá para ver a olho: cada
>    venda sai com exatamente o dobro, até o lançamento de R$ 0,02 contra
>    R$ 0,01. **A chave `(loja, caixa, Nr. Movto., hora)` mata a repetição** —
>    `Nr. Movto.` reinicia a cada abertura, então sozinho não serve.
> 2. **O `Nr. Venda` COLIDE ENTRE LOJAS, e conter o conjunto não basta.** Um
>    arquivo com as vendas 293 a 312 cabia **inteiro** tanto na BIGG'S 05
>    caixa 001 (249–312) quanto na BIGG'S 08 caixa 002 (280–347). Eu peguei o
>    primeiro candidato e pus na loja errada, o que fez a BIGG'S 08 aparecer
>    com R$ 1.539,68 em vez de R$ 581,85. **O desempate é pelo VALOR de cada
>    venda**: as 20 batiam com a BIGG'S 05 e nenhuma com a 08. Quando houver
>    mais de um candidato, o script diz no console qual escolheu e com quantas
>    vendas batendo.
> 3. **Arquivo vazio é normal.** Vários exports vêm com um lançamento só (a
>    abertura) e nenhuma venda — caixa que abriu e não vendeu. Sai como
>    `ORFAO` e é para ignorar.

> **QUARTA ARMADILHA, de 08/12: O TIPO DE MOVIMENTO `Cancelado`.** Ele não
> estava na tabela de tipos e **a venda cancelada não existe no relatório
> geral**. Ela não soma nada — só `Entrada`, `Conta Cliente` e `Saída` entram
> na identidade —, mas o número dela entrava no conjunto usado para descobrir
> de que caixa o arquivo é, e aí o teste de continência falhava.
>
> **Resultado: o arquivo INTEIRO caía como `ORFAO` e o dia perdia a loja toda.**
> Na BIGG'S 07 caixa 002 de 07/12, **uma venda de R$ 38,20 cancelada** derrubou
> **R$ 7.115,41** — 182 vendas, das quais 181 batiam no valor ao centavo.
>
> **A correção é montar o conjunto só com as vendas que têm movimento que
> conta.** Com ela os 9 caixas de 07/12 fecham em R$ 60.514,25, igual ao geral,
> com zero vendas divergentes.
>
> **O que salvou foi a linha `falta` do console**, que mostrava a BIGG'S 07
> cx 002 com `FALTA` ao lado do valor que o geral tem. **Conferir essa coluna em
> toda rodada** — sem ela o dia sairia R$ 7 mil curto e fechando "certo".

> **`REFEICAO TEF` → `TEF - VOUCHER`, mapeado em 07/12** (R$ 41,90 em 04/12).
> É vale-refeição no TEF **sem a operadora informada**, exatamente o caso do
> `DEBITO TEF` e do `CREDITO TEF` de 30/11 — mesma família da `ALELO REFEICAO`
> e da `VR REFEICAO` que já caem nessa linha. Entrou pela regra de 26/11, sem
> perguntar. **Avisei a ela no chat e pedi correção se liquidar diferente.**

> **SOBRAM 2 CENTAVOS POR DIA, e eles têm nome.** No caixa 005 da BIGG'S 05 de
> 06/12 duas vendas de iFood (2563 e 2660) vêm com a entrada do iFood **mais
> uma `Saída` de R$ 0,01 em dinheiro** — troco de um centavo num pedido de
> aplicativo. O relatório geral não registra essa saída, então o caixa fica
> R$ 0,01 abaixo em cada uma. **É arredondamento do PDV, não erro**: a
> identidade `Entrada + Conta Cliente − Saída` continua certa, porque aquele
> centavo saiu da gaveta de verdade. Não caçar.

> **O CUPOM SOLTO DO DIA SEGUINTE: TIRAR DO ARQUIVO, NÃO DEIXAR PASSAR.** O
> export de 04 a 06/12 veio com **uma linha de 07/12** (BIGG'S 12, 01h57,
> R$ 9,90, dinheiro) — a madrugada que o Cloudfy, fora do padrão, carimbou no
> dia seguinte. Deixá-la dentro custa duas coisas: o script passa a ler 07/12
> como o último dia do período e joga a **entrada prevista para 08/12** (um dia
> à frente do certo), e o quadrinho sai com o período `04/12 a 07/12`.
>
> O caderno se protege sozinho — `FILIAIS_MINIMAS` é avaliado **por dia**, e um
> dia com 1 filial não é gravado —, mas a previsão não. **A correção é copiar o
> xlsx sem aquela linha**, e não forçar `--dia-previsto`: o valor volta sozinho
> no arquivo do dia seguinte, que cobre 07/12, então nada se perde e nada conta
> duas vezes.

> **A MADRUGADA AINDA NÃO ESTÁ SENDO SEPARADA, de propósito.** O caixa tem a
> hora, então dá para fazer — mas ligar isso num dia só abre um buraco de uma
> ponta: sairia a madrugada de hoje sem **entrar** a de ontem, que nunca foi
> guardada (02/12 não tem caixa a caixa, e 68% daquele dia estava sem forma no
> geral). Em 03/12 isso vale **R$ 4.628,87 brutos de cartão + Pix** das quatro
> lojas.
>
> Como as duas pontas são de tamanho parecido, **deixar tudo dentro é mais
> perto do certo hoje do que separar pela metade**. Ligar a separação quando
> houver **dois dias seguidos** de caixa a caixa, e dizer no chat no dia da
> virada. É a mesma lógica da transição do Marmitas no iFood.

### O export do PDV novo (`Vendas-por-Tipo-de-Recebimento_*.xlsx`)

A venda da BIGG'S 07 chega num arquivo à parte, com layout próprio:

| | |
|---|---|
| Aba | `sheet1` |
| Cabeçalho | linha 1: `Unidade · Tipo de Recebimento · Entrada · Saída · Valor Total · Perc.(%)` |
| Linhas | uma por forma (17 no primeiro arquivo), `Perc.(%)` fechando 100% |
| Identidade | `Valor Total = Entrada − Saída`; a `Saída` só aparece no `DINHEIRO` (é o troco) |

**O que ele nomeia POR BANDEIRA, o Cloudfy agrupa.** Por isso existe o
`FORMAS_OUTRO_SISTEMA`, que traduz um no outro antes de qualquer conta — assim
a BIGG'S 07 passa pelo mesmo `GRUPOS`, pelas mesmas taxas e pela mesma entrada
prevista do resto da rede:

| No PDV novo | Vira |
|---|---|
| `VISA/MASTER/ELO DEBITO (POS)` | `TEF - DEBITO` |
| `VISA/MASTER/ELO CREDITO (POS)`, `HIPERCARD (POS)` | `TEF - CREDITO` |
| `PIX (POS)` | `PIX MAQUININHA` |
| `ALELO REFEICAO (POS)`, `VR REFEICAO (POS)`, `PLUXEE (POS)` | `TEF - VOUCHER` |
| `TICKET REFEICAO (POS)` | `TEF - TICKET` |
| `IFOOD` | `PAGAMENTO ONLINE` |
| `A PRAZO` | `VENDA A PRAZO` |
| `DINHEIRO` | `DINHEIRO` |

Forma fora do mapa **grita no console** e fica de fora da venda e da previsão,
igual ao aviso de forma nova do Cloudfy.

> **QUATRO FORMAS NÃO SÃO RECEBIMENTO, e ficam CALADAS** — decisão dela em
> 01/12: *"funcionario diurno e noturno a gente nao recebe, entao salva pra
> nao considerar"* e, em seguida, *"taxa extra tambem nao nem cortesia"*.
>
> `FUNCIONARIO DIURNO` · `FUNCIONARIO NOTURNO` · `TAXA EXTRA` · `CORTESIA`
>
> Elas vivem em **`FORMAS_IGNORADAS`**, no topo do script, e isso **não é o
> mesmo que forma desconhecida**. A desconhecida grita porque pode ser dinheiro
> de verdade caindo fora da conta — foi assim que o `PIX - TEF` passou batido
> em 07/10. Estas quatro são consumo interno e ajuste de caixa: o funcionário
> vai a R$ 0,01 por item, a cortesia é brinde, a taxa extra não vira recebível.
> Ficam fora da venda bruta **e** da entrada prevista, e o console só imprime
> uma linha discreta dizendo quanto foi.
>
> Em 30/11 isso valeu **R$ 42,97** nas quatro lojas (TAXA EXTRA R$ 42,00 +
> FUNCIONARIO NOTURNO R$ 0,56 + FUNCIONARIO DIURNO R$ 0,41): o export soma
> R$ 62.356,65 e o que conta é **R$ 62.313,68**.
>
> **O `DELIVERY DIRETO` ficou DE FORA desta lista, de propósito** — ele **é**
> recebimento, só não se sabe de que forma. Desde 03/12 ele tem destino
> próprio, `SEM FORMA DEFINIDA` (ver abaixo), e não grita mais.
>
> **O aviso de prato de funcionário acima de R$ 0,01 continua valendo**, e não
> conflita com isso: o valor não entra na previsão, mas um prato a preço cheio
> nessa forma é erro de caixa e ela quer saber.

As que já apareceram e seguem fora **gritando**:

| Forma | Primeiro visto | Último valor |
|---|---|---:|
| `FUNCIONARIO NOTURNO` | 1º arquivo | R$ 19,05 (25/11, 4 lojas) |
| `TAXA EXTRA` | 24/11 | R$ 32,40 (25/11, 4 lojas) |
| `FUNCIONARIO DIURNO` | 24/11 | R$ 0,67 (25/11, 4 lojas) |
| `CORTESIA` | 25/11 | R$ 0,08 |

Somadas valem **R$ 86,12 em 24/11** e **R$ 52,60 em 25/11** — e essa é
exatamente a diferença entre somar o arquivo cru e a venda bruta do dia, então
dá para conferir que nada mais ficou de fora. **Perguntar como cada uma
liquida** antes de mapear.

> **MAPEADAS EM 26/11, sem perguntar: `AMEX` → `TEF - CREDITO` e
> `ALELO ALIMENTACAO` → `TEF - VOUCHER`.** A regra de perguntar vale para forma
> cuja liquidação eu **não sei** — foi escrita para o `DELIVERY DIRETO` e o
> `FUNCIONARIO NOTURNO`. Estas duas são da **mesma família do que o mapa já
> traduz**: AMEX é cartão de crédito no POS, igual ao `HIPERCARD` que já estava,
> e a ALELO ALIMENTACAO é a mesma operadora da `ALELO REFEICAO`. Deixá-las de
> fora tiraria um cartão de crédito da linha de crédito, que é erro certo
> contra um risco nenhum. **Avisei a ela no chat e pedi correção se liquidarem
> diferente.**

> **MAIS TRÊS EM 30/11, pela mesma regra: `VR ALIMENTACAO` → `TEF - VOUCHER`,
> `DEBITO TEF` → `TEF - DEBITO` e `CREDITO TEF` → `TEF - CREDITO`.** A VR
> ALIMENTACAO é a mesma operadora da `VR REFEICAO` que já estava, igual ao par
> ALELO. As outras duas são o caso novo descrito abaixo.

> **O FURO QUE ELA PEGOU EM 03/12: FORMA DESCONHECIDA SUMIA DA VENDA BRUTA.**
> Pergunta dela depois de eu mandar o texto de 02/12: *"vc considerou o good
> card como voucher?"* — e, quando eu disse que não, a regra:
> ***"mas vc tem que considerar tudo do relatorio!"***
>
> **Ela está certa, e o problema era maior que o GOOD CARD.** No
> `ler_outro_sistema()` a forma fora do mapa entrava no `total` e **não** nas
> `formas`, então o valor sumia do quadrinho sem aparecer em lugar nenhum.
> O aviso gritava, mas dizia *"ela some da venda e da previsao"* — ou seja, o
> comportamento estava documentado como se fosse de propósito.
>
> **No caminho do Cloudfy isso nunca aconteceu**: lá a forma nova sempre
> entrou no card e só ficou fora da previsão, que é o certo. Era só o lado do
> PDV novo.
>
> **A correção:** a forma desconhecida **entra na venda bruta com o próprio
> nome**, continua gritando, e segue fora da entrada prevista — não se sabe
> como liquida, mas o que foi vendido tem de aparecer. Testado com uma forma
> inventada: ela sai como linha própria no card e o total fecha.
>
> **A LIÇÃO, que vale além deste caso: a venda bruta é o relatório inteiro.**
> O que pode ficar de fora da venda é só o que ela mandou tirar
> (`FORMAS_IGNORADAS`, decisão de 01/12). O que eu não sei classificar fica de
> fora da **previsão**, nunca da **venda**. Essas duas coisas eu tinha
> misturado.
>
> **E ler o console inteiro, não o fim.** O `GOOD CARD` gritou na primeira
> linha da saída e eu rodei com `tail`, então não vi. O aviso só serve se for
> lido.

> **`VISA VOUCHER` e `ELO VOUCHER` → `TEF - VOUCHER`, mapeados em 14/12.**
> Apareceram pela primeira vez no bloco de 11 a 13/12 — R$ 275,80 e R$ 349,24
> em quatro dias — e **não existem em nenhum arquivo anterior**, então não há
> nada retroativo para consertar.
>
> É vale na **bandeira**, sem a operadora no rótulo: o mesmo caso do
> `DEBITO TEF` e do `REFEICAO TEF`, só que do lado do vale. O próprio nome já
> diz `VOUCHER`, e a linha de destino é a dos vales, então entraram pela regra
> de 26/11, sem perguntar. **Avisei a ela no chat e pedi correção se
> liquidarem diferente.**

> **E `VOUCHER MASTER` → `TEF - VOUCHER`, mapeado em 17/12 — com a ordem das
> palavras INVERTIDA.** R$ 192,97 em três vendas da **BIGGS 04 - WINSTON**,
> caixa 001, entre 21h35 e 21h58 de 17/12 — tem cara de um operador estreando
> um botão novo. Mesma família e mesma regra de 26/11, então entrou sem
> perguntar. **Avisei a ela no chat.**
>
> **O que isso ensina sobre o rótulo: o PDV não é consistente na ordem.** São
> `VISA VOUCHER` e `ELO VOUCHER` de um lado e `VOUCHER MASTER` do outro, a
> mesma coisa escrita de dois jeitos. Ou seja, **não dá para derivar a chave
> da bandeira** com uma regra do tipo "`<bandeira> VOUCHER`" — cada grafia
> nova tem de entrar na mão, e o aviso de forma nova é o que as pega. Foi ele
> que pegou esta.

> **`ALIMENTACAO TEF` → `TEF - VOUCHER`, mapeado em 23/12.** R$ 14,66 em
> 22/12, e **não existe em nenhum arquivo anterior** — nada retroativo.
>
> É o **par exato do `REFEICAO TEF`** (04/12), do lado da alimentação: vale no
> TEF sem a operadora no rótulo, mesma família da `ALELO ALIMENTACAO` e da
> `VR ALIMENTACAO`, que já estavam no mapa. Entrou pela regra de 26/11, sem
> perguntar. **Avisei a ela no chat.**
>
> A venda bruta de 22/12 **não mudou** (R$ 257.184,34): a forma já entrava no
> card com o próprio nome pela regra de 03/12, e só saiu de linha solta para
> dentro do `TEF - VOUCHER`. O que muda é que agora ela entra na **entrada
> prevista**, no voucher D+15 de 06/01.

> **`GOOD CARD` → `TEF - VOUCHER`, mapeado em 03/12.** Apareceu pela primeira
> vez em 02/12, R$ 131,20, e **não existe em nenhum arquivo anterior** — nem
> nos exports de tipo de recebimento, nem no relatório geral de 18/11 a 01/12.
> Então não há nada retroativo para consertar.
>
> É vale-refeição, mesma família da ALELO, VR, PLUXEE e TICKET que já caem
> nessa linha, então entrou pela regra de 26/11, sem perguntar. **Avisei a ela
> no chat e pedi correção se liquidar diferente.**
>
> Com ele dentro, a venda bruta de 02/12 passou de R$ 199.532,16 para
> **R$ 199.663,36**. A entrada prevista não mudou: o voucher do dia sai do
> caderno de 15 dias atrás, então este GOOD CARD entra na previsão de 17/12.

> **O NOME VOLTOU A SER `DELIVERY DIRETO` — decisão dela, 07/12.** Ela
> perguntou *"o que ta sem forma definida? de qual caixa?"*, eu mostrei os três
> lançamentos (BIGG'S 05 cx 002 e 005 em 05/12, BIGG'S 07 cx 004 em 06/12,
> R$ 183,30) e ela cortou: ***"coloca delivery direto entao no nome"***.
>
> **Mudou o rótulo, NÃO o tratamento.** Ele continua entrando na venda bruta e
> continua **fora da entrada prevista**, pela mesma razão de 03/12: o PDV
> registra a venda e não registra em que ela foi paga. O que o nome novo ganha
> é que quem lê o card consegue ir atrás — `SEM FORMA DEFINIDA` não diz de onde
> veio, `DELIVERY DIRETO` diz.
>
> **Não muda número nenhum**: a forma não está em `CARTAO_E_PIX`, nem em
> `FORMAS_VOUCHER`, nem em `FORMAS_IGNORADAS`, e nada no `GRUPOS` aponta para
> ela — conferi os quatro antes de renomear. As **4 linhas do caderno**
> (01, 03, 05 e 06/12) foram renomeadas junto, para não ficarem dois nomes para
> a mesma coisa.
>
> **A regra de 03/12 continua valendo para o caso geral:** se aparecer outra
> forma assim — venda registrada sem o meio de pagamento —, ela entra na venda
> bruta **com o próprio nome**, fica fora da previsão e não grita.

> **`DELIVERY DIRETO` → `SEM FORMA DEFINIDA` — decisão dela, 03/12, SUPERADA
> PELA DE 07/12 acima. Fica só como histórico do porquê.** Eu
> perguntei como ele liquida e a resposta foi outra, melhor: *"delivery direto
> nao sabemos a forma de pagamento. Coloca sem forma definida"*.
>
> **Ele é canal, não forma.** O PDV novo registra a venda do delivery próprio
> (fora do iFood) mas **não registra em que ela foi paga** — então não existe
> resposta para "como liquida", e ficar esperando uma era o erro.
>
> Com um destino próprio, ele:
>
> - **entra na venda bruta** com o nome `SEM FORMA DEFINIDA`, que diz a
>   verdade para quem lê o quadrinho;
> - **fica fora da entrada prevista**, porque sem a forma não dá para dizer
>   nem quando liquida nem com que taxa;
> - **para de gritar**, porque deixou de ser desconhecida — está classificada
>   como "não classificável", que é diferente.
>
> `SEM FORMA DEFINIDA` entrou em `FORMAS_CONHECIDAS` para o aviso do lado
> agregado não disparar também.
>
> Ele vinha sendo descartado pelo bug acima desde o primeiro arquivo — pouco
> por dia (R$ 16,75 a R$ 119,25). **O 01/12 foi regravado no caderno** com a
> linha de R$ 40,00, e a venda bruta daquele dia passou de R$ 215.320,86 para
> **R$ 215.360,86**. O 02/12 não teve lançamento nessa forma.
>
> **Se aparecer outra forma assim** — venda registrada sem o meio de pagamento
> — o destino é este mesmo, não uma linha nova.

> **O SUFIXO DE CANAL É `(POS)` OU `(TEF)`, e os dois caem no mesmo lugar.** Em
> 24/11 apareceu `MASTER CREDITO (TEF)` (R$ 67,00) ao lado do
> `MASTER CREDITO (POS)`. Por isso as chaves do `FORMAS_OUTRO_SISTEMA` **não
> levam sufixo** e o `CANAL_OUTRO_SISTEMA` tira `(POS)`/`(TEF)` antes de
> procurar — se fosse mapa com sufixo, o `(TEF)` teria caído calado na lista de
> desconhecidas.

> **MAS O CANAL TAMBÉM VEM SEM PARÊNTESES, e aí a regex não pega.** Em 30/11
> apareceram `DEBITO TEF` (R$ 196,20) e `CREDITO TEF` (R$ 68,50), ao lado dos
> `VISA DEBITO (TEF)` e `ALELO REFEICAO (TEF)` de sempre. O
> `CANAL_OUTRO_SISTEMA` só tira `(POS)`/`(TEF)` **entre parênteses**, então
> esses dois caíram na lista de desconhecidas.
>
> **A correção foi mapear as duas chaves inteiras**, não alargar a regex: sem
> a bandeira na frente, `DEBITO TEF` virando `DEBITO` precisaria de uma chave
> `DEBITO` solta no mapa, que é mais fácil de colidir com um rótulo futuro.
> São débito e crédito no TEF sem bandeira informada — mesma família do que o
> mapa já traduz, então entraram sem perguntar.

Como usar:

```bash
python3 gerar_relatorio.py cupons.xlsx \
    --outro-sistema "22/11/2026=Vendas-por-Tipo-de-Recebimento_1.xlsx" --saida saida
```

> **O ARQUIVO NÃO TEM DATA NEM HORA, e isso custa duas coisas.**
>
> 1. **Sem data**, não dá para saber a que dia ele pertence. Com `DATA=` a venda
>    entra naquele dia e segue para o caderno junto com o resto; **sem** `DATA=`
>    ela entra toda no último dia do bloco — a previsão do dia fecha certo, mas o
>    dia a dia do caderno fica sem ela, e é o caderno que alimenta o voucher 15 e
>    30 dias depois. O script avisa quando isso acontece. **Pedir um export por
>    dia.**
> 2. **Sem hora**, a madrugada dessa loja não se separa. O que ela vendeu depois
>    da meia-noite continua na previsão de amanhã em vez de ir para depois de
>    amanhã. É pouco em reais, mas é um furo que o Cloudfy não tem.

> **O 19/11 SOZINHO FOI R$ 31.115,93 — CONFIRMADO, e eu tinha levantado falso
> alarme.** Os dois primeiros exports foram **20 a 22/11** (R$ 40.974,50) e
> **19 a 22/11** (R$ 72.090,43). Pela subtração, o 19/11 dava R$ 31.115,93 —
> 2,3× a média diária dos outros três, e o descompasso era **igual em todas as
> formas, inclusive no dinheiro**. Concluí daí que um dos exports não tinha
> devolvido o período que dizia, como o portal do iFood fez em 09–15/11.
>
> **Era falso.** Ela puxou o 19/11 isolado e o print bate **linha por linha**
> com a subtração, até o `FUNCIONARIO NOTURNO` de R$ 0,01. Os dois exports
> estão corretos e a subtração entre períodos encaixados é confiável.
>
> **A lição:** "o mesmo descompasso em todas as formas" não prova período
> errado — prova só que o dia inteiro foi diferente. Antes de acusar o export,
> **pedir o dia isolado**, que custa dois cliques.
>
> **E O DIA A DIA MOSTROU O FURO DE VERDADE: o fim de semana quase não
> registrou.** Com os prints de 19 e 20/11 isolados, a conta fecha nos dois
> exports:
>
> | Dia | BIGG'S 07 | A rede (15 lojas) |
> |---|---:|---:|
> | qui 19/11 | R$ 31.115,93 | R$ 248.537,08 |
> | sex 20/11 (feriado) | R$ 36.172,86 | R$ 264.180,14 |
> | sáb 21/11 | R$ 4.801,64 | R$ 276.178,65 |
> | **dom 22/11** | **R$ 0,00** | R$ 182.126,37 |
>
> Os dois exports concordam: `19 a 22 − 19 − 20` e `20 a 22 − 20` dão o **mesmo**
> R$ 4.801,64, e o print do 21/11 isolado mostra que **esse valor é todo do
> sábado** — linha por linha igual à subtração. Então **o domingo 22/11 é
> ZERO**, e o sábado foi 13% da sexta, justamente no melhor dia do bloco para a
> rede (1,045× a sexta).
>
> O sábado também tem a **cara de meio dia**: Pix em 15,37% do dia contra 9,16%
> na sexta, ELO crédito em 2,42% contra 0,41%, e `HIPERCARD`, `PLUXEE`,
> `DELIVERY DIRETO` e `FUNCIONARIO NOTURNO` **sem nenhum lançamento**. Parece o
> rabicho de um dia que parou de registrar no meio.
>
> Se a loja tivesse acompanhado a rede, sábado + domingo valeriam ~R$ 62,7 mil.
> Como 46,3% do dia dela é cartão + Pix, **faltariam ~R$ 27 mil na entrada
> prevista de 23/11** — 4,2% do total do dia. Ou a loja fechou no fim de
> semana, ou **o PDV novo parou de registrar**.
>
> **O teste que separa os dois é de graça:** o `relatorio-pedidos` do iFood da
> semana 16–22/11 traz a BIGG'S 07 dia a dia e **não depende do PDV dela**. Se
> o iFood mostrar sexta e sábado normais enquanto o PDV mostra metade, o furo
> é do PDV. Conferir junto com a prévia de terça.

> **RESPONDIDO EM 24/11: O FURO É DO PDV. A LOJA ESTAVA VENDENDO.** O relatório
> de pedidos de 16–22/11 chegou e o confronto é direto, porque o iFood não passa
> pelo PDV dela:
>
> | Dia | PDV: venda total | PDV: linha `IFOOD` | iFood (itens − incentivo) | PDV/iFood |
> |---|---:|---:|---:|---:|
> | qui 19/11 | R$ 31.115,93 | R$ 11.687,53 | R$ 10.913,58 | **107,1%** |
> | sex 20/11 | R$ 36.172,86 | R$ 15.522,26 | R$ 14.789,76 | **105,0%** |
> | **sáb 21/11** | R$ 4.801,64 | R$ 1.672,77 | R$ 13.881,93 | **12,0%** |
> | **dom 22/11** | **R$ 0,00** | **R$ 0,00** | **R$ 10.169,60** | **0,0%** |
>
> Nos dois dias bons o PDV bate com o iFood em 105% a 107% — a sobra é a virada
> das 02h, exatamente como acontece com o Cloudfy. No sábado ele registrou
> **12%** e no domingo **nada**, enquanto a loja fazia 13,62% e 13,36% do iFood
> da rede, que é a fatia normal dela (13,4% a 14,4% nos dias bons).
>
> **Calibrando pelos dois dias bons** (o iFood é 40,24% da venda da loja, e o
> PDV conta 1,06× o relatório), a venda que não foi registrada:
>
> | Dia | iFood | → venda estimada | PDV registrou | Não registrado |
> |---|---:|---:|---:|---:|
> | sáb 21/11 | R$ 13.881,93 | R$ 36.578,73 | R$ 4.801,64 | R$ 31.777,09 |
> | dom 22/11 | R$ 10.169,60 | R$ 26.796,78 | R$ 0,00 | R$ 26.796,78 |
> | **Total** | | | | **R$ 58.573,88** |
>
> A faixa, usando cada uma das duas calibrações em vez da média, é R$ 59,4 mil a
> R$ 67,9 mil de venda nos dois dias — ou seja, a ordem de grandeza não depende
> da escolha.
>
> **E isso confirma o ~R$ 27 mil que eu tinha levantado como hipótese em 23/11:**
> 46,3% da venda dela é cartão + Pix, então R$ 58.573,88 × 46,3% = R$ 27.119,70
> brutos, ~R$ 26,6 mil líquidos **faltando na entrada prevista de 23/11**. O
> fechamento daquele dia tem de vir curto nesse valor, e **não é erro de modelo**.
>
> **O que fica como regra:** quando o PDV novo mostrar um dia muito fora da
> curva, **o relatório de pedidos do iFood é a testemunha independente** —
> confrontar a linha `IFOOD` do PDV contra ele dia a dia. 105% a 107% é o
> normal; qualquer coisa muito abaixo disso é PDV que parou.

> **CORREÇÃO (01/12): O PDV NÃO PAROU. QUEM FALHOU FOI O EXPORT.** O relatório
> geral de 18/11 a 01/12 chegou e traz a BIGG'S 07 **com forma de pagamento**
> em todos os dias de 18 a 24/11. O confronto é direto:
>
> | Dia de operação | O export de tipo de recebimento dizia | O relatório geral diz |
> |---|---:|---:|
> | qui 19/11 | 31.115,93 | **31.115,93** |
> | sex 20/11 | 36.172,86 | **36.172,86** |
> | **sáb 21/11** | **4.801,64** | **38.245,49** |
> | **dom 22/11** | **0,00** | **23.854,68** |
> | soma 19 a 22 | 72.090,43 | **129.388,96** |
>
> **Os dois dias bons batem ao centavo** — o que valida o parser e a conversão
> para dia de operação. E os dois do fim de semana estão **R$ 57.298,53** acima
> do que o export mostrava.
>
> **A venda estava registrada no PDV o tempo todo.** O que não aparecia era no
> `Vendas-por-Tipo-de-Recebimento`. Eu escrevi em 24/11 que *"o furo é do PDV,
> a loja estava vendendo"* — a segunda metade estava certa, a primeira não: o
> PDV registrou, o export é que veio curto.
>
> **A estimativa pelo iFood, porém, acertou em cheio.** Eu tinha estimado
> **R$ 58.573,88** de venda não registrada, com faixa de R$ 59,4 a 67,9 mil, e
> o buraco real é **R$ 57.298,53** — erro de 2,2%. A régua (iFood é 40,24% da
> venda da loja, PDV conta 1,06× o relatório) funcionou.
>
> **A LIÇÃO: "o sistema não registrou" e "o relatório não trouxe" são coisas
> diferentes, e o relatório é sempre o suspeito mais barato.** Antes de
> concluir que uma loja parou de vender, **pedir o outro relatório do mesmo
> sistema**. Três vezes agora o problema estava no export, não no fato:
> o 27/09 filtrado por loja, o retido da ZOOP, e este.

> **FEITO EM 02/12 — os quatro dias foram reprocessados.** O caderno ganhou
> **R$ 77.041,14**, e o 19 e o 20/11, que já estavam certos, voltaram ao
> **mesmo centavo** depois de passar pelo mesmo caminho — o que mostra que o
> reprocessamento não inventou nada.
>
> | Dia | Caderno antes | Caderno agora | Diferença |
> |---|---:|---:|---:|
> | 18/11 | 171.489,67 | **189.351,00** | +17.861,33 |
> | 19/11 | 279.552,75 | 279.552,75 | — |
> | 20/11 | 299.972,13 | 299.972,13 | — |
> | 21/11 | 280.980,29 | **314.304,63** | +33.324,34 |
> | 22/11 | 182.607,50 | **206.347,87** | +23.740,37 |
> | 23/11 | 195.436,28 | **197.551,38** | +2.115,10 |
>
> O 23/11 subiu pouco porque ali o caderno **já tinha a estimativa** de
> R$ 22.264,81; o real da loja foi R$ 24.433,51. E o voucher dos dias que
> dependem disso mexeu pouco: **03/12 sobe R$ 544,55** (de R$ 4.447,29 para
> R$ 4.991,85 líquidos), 07/12 sobe e **08/12 cai R$ 390,90**, porque a
> estimativa de 23/11 estava um pouco alta.
>
> Os totais ficaram um fio abaixo do bruto da loja (R$ 189.351,00 contra
> R$ 189.432,80, por exemplo) porque `FORMAS_IGNORADAS` e o `DELIVERY DIRETO`
> saem da venda — que é a regra dela de 01/12, aplicada agora a todos os seis
> dias por igual.

> **ARMADILHA QUE CUSTOU UMA RODADA: `--dia` NÃO limita o que vai para o
> caderno.** O arquivo de cupons de 19 a 22/11 tem quatro dias dentro, e o
> script grava **todos** eles — está escrito aqui mesmo, no bloco do
> `historico_vendas.csv` (*"inclusive os dias que `--dia` deixa de fora"*), e
> eu esqueci. Resultado: ao reprocessar o 21 e o 22/11 com
> `--outro-sistema` daquele dia, o **19 e o 20/11 foram regravados sem a
> BIGG'S 07** e perderam R$ 31 mil e R$ 36 mil, calados.
>
> Pegou porque eu comparei o caderno inteiro contra o backup antes de
> commitar, não só os dias que eu tinha mexido de propósito.
>
> **A regra que fica: para reprocessar um dia de um arquivo com vários dias,
> PARTIR O ARQUIVO POR DIA primeiro.** Um xlsx por dia, mesmo cabeçalho, e aí
> cada rodada escreve só o dia dela. E **sempre** copiar o
> `historico_vendas.csv` antes e dar `diff` nos dias que não eram para mexer.
>
> Reprocessar também não pode sujar o resto: vai com
> `--sem-historico-previsao` (o que foi mandado não se reescreve) e com
> `--historico` e `--arrasto` apontados para cópias descartáveis, senão o
> histórico do Pix e o arrasto da madrugada são regravados com data velha.

> **DIAS DO CADERNO A REPROCESSAR com o relatório geral (01/12):**
>
> | Dia | O caderno tem | A BIGG'S 07 vale | Voucher D+15 |
> |---|---|---:|---|
> | **18/11** | só o Cloudfy (R$ 1.887,41 da loja) | +17.943,13 | **03/12** |
> | **21/11** | R$ 4.801,64 da loja | +33.443,85 | **06/12** |
> | **22/11** | R$ 0,00 da loja | +23.854,68 | **07/12** |
> | **23/11** | estimativa (R$ 22.264,81) | 24.433,51 real | **08/12** |
>
> 19, 20 e 24 a 29/11 já estão certos — os números batem ao centavo com o que
> foi gravado. **O 03/12 é o mais urgente**, porque cai depois de amanhã.

> **DECISÃO DELA, 23/11: compilar com o que está lançado, e pôr nota de
> rodapé.** Eu recomendei segurar o texto até o repuxe, porque a previsão podia
> estar ~R$ 26 mil baixa. Ela cortou: *"eu questionei pq é o que está lançado no
> sistema. Compila assim mesmo e me da a previsao de hoje e depois eu trago a
> resposta. Coloca uma nota de rodape para o biggs 07"*.
>
> **A regra que fica: o número sai com o que o sistema tem, e a ressalva vai no
> texto, não no lugar do texto.** Quem apura é ela; segurar o envio tira dela a
> previsão do dia inteiro por causa de uma loja. Para isso existe agora o
> **`--nota "texto"`** (repetível), que sai em itálico depois de tudo, separado
> por um travessão. Foi criado neste dia e vale para qualquer dia atípico.
>
> O dia a prazo e o caderno saíram com o dia a dia certo da BIGG'S 07
> (R$ 31.115,93 · R$ 36.172,86 · R$ 4.801,64 · R$ 0,00), derivado por
> **aritmética** dos dois exports mais o print do 21/11 — a conferência
> `19 + 20 + 21 == 19 a 22` fecha forma a forma.

> **CORREÇÃO (24/11): A MIGRAÇÃO COMEÇOU EM 18/11, NÃO EM 19/11 — e a previsão
> de 19/11 saiu curta por causa disso.** Eu respondi a ela em 23/11 que a
> previsão de quinta estava certa *"porque 18/11 tinha 17 filiais"*. A loja
> estava no arquivo, sim, mas **quase vazia**:
>
> | Dia | BIGG'S 07 no Cloudfy | Fatia da rede |
> |---|---:|---:|
> | qua 11/11 (quarta normal) | R$ 21.605,17 | 11,81% |
> | ter 17/11 | R$ 20.911,87 | 11,53% |
> | **qua 18/11** | **R$ 1.887,41** | **1,08%** |
> | 19/11 em diante | R$ 0,00 | 0% |
>
> A virada foi **no meio do dia 18/11**. Comparando com a quarta 11/11, faltaram
> no Cloudfy de 18/11 cerca de R$ 3.465,02 de crédito, R$ 3.407,36 de débito e
> R$ 3.498,46 de Pix.
>
> **Isso explica o único dia fora da faixa do cartão em 13 medições.** O cartão
> de 19/11 errou **+R$ 6.159,42**, e o cartão que faltou de 18/11 vale
> **~R$ 6.763,68 líquidos** — 91% da conta. **Não foi antecipação de véspera de
> feriado**, como eu levantei em 23/11: foi loja faltando na base. O Pix de
> 19/11 continua sendo o caso do D+0, mas o buraco dele também encolhe
> (R$ 3.498,46 dos R$ 9.592,23 são a loja).
>
> **A LIÇÃO: contar filiais NÃO pega loja que veio quase vazia.** O
> `FILIAIS_MINIMAS` e o olho na contagem funcionam quando a loja some; não
> funcionam quando ela aparece com 1/12 do dia. O que pega é **comparar cada
> loja contra os próprios dias recentes** — e isso agora existe, no
> `conferir_lojas.py` (ver abaixo).

### `conferir_lojas.py` — a conferência loja a loja

Criado em 26/11, quando ela perguntou *"veja se tem alguma loja faltando no
cloudfy"* e o arquivo tinha vindo com **13 filiais**: faltavam BIGG'S 05, 06 e
08 além da BIGG'S 07. A contagem de filiais diz *que* falta alguém; ela não diz
**quem**, nem **quanto**.

```bash
python3 conferir_lojas.py cupons_de_hoje.xlsx <pastas com os dias anteriores>
```

Ele compara cada loja contra os **próprios dias recentes, no mesmo dia da
semana**, e sai com `FALTA` (não apareceu) ou `CURTA` (veio abaixo de 60% da
mediana), somando quanto o dia está perdendo. **Rodar sempre que a contagem de
filiais vier diferente do esperado**, que hoje é 16 no Cloudfy.

**Duas armadilhas que ele trata, as duas aprendidas errando:**

1. **O nome da loja muda entre arquivos** — `BIGGS 05 - PORTUGAL` × `ZONA SUL`,
   `MARITACAS` × `MARITACAS 88`, com e sem apóstrofo. É o mesmo problema que
   duplicou a BIGGS 10 no painel, e a solução é a mesma: chave normalizada
   (`BIGGS 05`), nunca o nome cru. Na primeira rodada eu comparei pelo nome e
   metade das lojas apareceu como "faltando".
2. **Os arquivos antigos se sobrepõem** — vários exports trazem o mesmo dia, e
   somar todos conta a venda duas vezes. Na primeira rodada isso fez o sábado
   21/11 aparecer com **R$ 93.689,82** numa loja que faz R$ 21 mil. Para cada
   dia ele fica com **um** arquivo, o que tiver mais cupons.

> **`FALTA` é conclusivo; `CURTA` é só um olhar.** A mediana mistura regimes
> quando a loja mudou de tamanho — a `BIGGS 08 E 09` virou `BIGGS 08`, então
> ela sai como "curta" em dias que estão certos. **Conferir os dias recentes
> daquela loja antes de levar para ela.**

> **COMO ESTIMAR A BIGG'S 07 QUANDO O EXPORT NÃO CHEGAR** (pedido dela em
> 24/11: *"consegue estimar pela última segunda feira daquela loja em
> especifico?"*). Os arquivos de cupons antigos ainda estão no disco da sessão,
> e deles sai o histórico real da loja — **fatia muito estável, 11,5% a 13,7%
> da rede** em todos os dias normais:
>
> | Dia | BIGG'S 07 | Cartão + Pix |
> |---|---:|---:|
> | seg 09/11 | R$ 22.872,17 | R$ 10.661,97 (46,62%) |
> | seg 16/11 | R$ 21.657,39 | R$ 9.881,24 (45,63%) |
> | **média das duas segundas** | **R$ 22.264,81** | **R$ 10.271,61** |
>
> **O jeito de injetar é acrescentar linhas no próprio xlsx de cupons**, com
> `Filial = BIGG'S 07 - JAMIL (ESTIMADO)`, `Hora = 12:00:00` (para não cair na
> madrugada) e os nomes de forma do Cloudfy. Assim a estimativa passa pelo mesmo
> caminho de sempre — quadrinho, previsão, caderno e histórico do Pix — em vez
> de entrar por fora.
>
> **E o voucher NÃO leva estimativa:** ele sai do caderno 15 dias atrás
> (09/11 para a previsão de 24/11), quando a loja ainda estava no Cloudfy.
> Somar voucher estimado contaria duas vezes.
>
> **O PREÇO DISSO É O CADERNO.** O dia estimado entra no `historico_vendas.csv`
> como se fosse real, e dali alimenta o voucher de 15 e 30 dias depois.
> **Reprocessar o dia assim que o export verdadeiro chegar** — rodar de novo
> regrava.

> **26/11: AGORA SÃO QUATRO LOJAS EM MIGRAÇÃO, e a estimativa virou 29% do
> dia.** O relatório de 25/11 veio com 13 filiais; ela confirmou que
> **BIGG'S 05, 06 e 08 também estão migrando** e pediu para estimar as três,
> porque estava sem acesso ao sistema (*"essas lojas estao em migração ja
> tambem. E estou sem acesso ao sistema, entao faz essas tres pela media"*).
>
> | | Venda | Como entrou |
> |---|---:|---|
> | 13 lojas do Cloudfy | R$ 135.907,90 | relatório |
> | BIGG'S 07 | R$ 23.275,94 | export do PDV novo |
> | BIGG'S 05 · 06 · 08 | **R$ 31.449,22** | **~estimado**, média de 11 e 18/11 |
> | **Total** | **R$ 190.508,60** | |
>
> **A estimativa é por FORMA, não por total.** Cada loja entra com a média da
> própria venda em cada forma do Cloudfy (`TEF - CREDITO`, `PIX MAQUININHA`
> etc.), em linhas de cupom com `Hora = 12:00:00` e `Filial = <nome>
> (ESTIMADO)`. Assim crédito, débito, Pix e voucher caem cada um na sua linha
> da previsão — se fosse um total só, o rateio sairia errado.
>
> **O risco mudou de lugar.** Com uma loja estimada era ~12% do dia; com
> quatro é **~29%**. Enquanto durar a migração, o que pode estragar a previsão
> não é mais o modelo — é quantas lojas o Cloudfy ainda traz. **Conferir com o
> `conferir_lojas.py` todo dia.**
>
> **Dias no caderno com estimativa, para reprocessar:** 23/11 (BIGG'S 07, pelas
> duas últimas segundas) e 25/11 (BIGG'S 05, 06 e 08). Eles alimentam o voucher
> de **08/12** e **10/12**.

> **27 A 29/11: O EXPORT VEIO NUM ARQUIVO SÓ PARA OS TRÊS DIAS, e o caderno
> pagou.** Sem `DATA=`, os R$ 246.831,08 das quatro lojas entraram inteiros em
> **29/11** — então o caderno tem 27 e 28/11 **curtos** (só as 12 ou 13 lojas
> do Cloudfy) e 29/11 **inflado** com três dias de uma vez. A previsão de
> 30/11 fecha certa, porque o bloco inteiro liquida no mesmo dia; quem sai
> errado é o **voucher D+15 de 12, 13 e 14/12**.
>
> **Reprocessar quando vier o export por dia.** É o segundo caso do mesmo
> problema, e o pedido de *"um export por dia"* é o que o resolve de vez.

> **O EXPORT DO PDV NOVO TRAZ VÁRIAS LOJAS NUM ARQUIVO SÓ.** Ainda em 26/11 ela
> mandou o `Vendas-por-Tipo-de-Recebimento.xlsx` com a coluna `Unidade`
> separando **as quatro lojas**: `0006 - BIGGS 05 - PORTUGAL / ZONA SUL`,
> `0007 - BIGGS 07 - JAMIL`, `0008 - BIGGS 06 - HIGIENOPOLIS` e
> `0009 - BIGGS 08 - PARA`. O total da BIGG'S 07 bateu **exatamente** com o
> arquivo dela sozinha (R$ 23.275,94), o que confirma que é o mesmo dia.
>
> **Então um `--outro-sistema` só cobre todas** — o `ler_outro_sistema()` soma
> as linhas sem olhar a `Unidade`. Reparar que **o número da unidade não é o
> número da loja**: a BIGG'S 05 é a unidade 0006 e a BIGG'S 06 é a 0008.
> Conferir sempre pelo **nome**, não pelo código.

> **A ESTIMATIVA PELAS DUAS ÚLTIMAS QUARTAS FUNCIONOU — medido contra o real
> no mesmo dia.** Essa é a primeira vez que dá para conferir a régua de
> estimativa contra o número verdadeiro:
>
> | Loja | Estimei | Real | Erro |
> |---|---:|---:|---:|
> | BIGGS 05 | 19.424,80 | 18.786,49 | **−3,3%** |
> | BIGGS 06 | 8.174,25 | 6.243,94 | −23,6% |
> | BIGGS 08 | 3.850,17 | 3.145,07 | −18,3% |
> | **Total** | **31.449,22** | **28.175,50** | **−10,4%** |
>
> **A loja grande acerta e as pequenas erram ~20%** — mas como o peso delas é
> pequeno, o efeito na previsão foi de **R$ 549,88, ou 0,55%** (de
> R$ 100.082,57 para R$ 99.532,69), e na venda bruta R$ 3.201,20 (1,7%).
>
> Ou seja: **a média do mesmo dia da semana é régua boa o bastante para segurar
> um dia**, e o erro fica onde não dói. Vale manter o método e **não** trocar
> por nada mais elaborado.

> **25/11 JÁ FOI REPROCESSADO com o número real** — o caderno daquele dia não
> tem mais estimativa, e o voucher de 10/12 está limpo. **Falta só o 23/11**
> (BIGG'S 07), que alimenta o de 08/12.

> **O PRINT DA TELA TEM O PERÍODO; O XLSX NÃO.** O relatório na tela abre com
> `Período: dd/mm/aaaa até dd/mm/aaaa` e `Tipo de Relatório: Analítico`, mas o
> export perde isso. Então, quando vier só o xlsx, **perguntar o período** ou
> pedir o print junto — e a rotina boa é **um export por dia**, que resolve o
> período e o caderno de uma vez.

> **O TESTE DE COMPLETUDE CLOUDFY × IFOOD PRECISA DA BIGG'S 07 AGORA.** O
> `PAGAMENTO ONLINE` do Cloudfy deixou de incluir essa loja, então o lado Cloudfy
> do teste passa a vir sistematicamente curto — no primeiro arquivo, o `IFOOD` da
> BIGG'S 07 foi **R$ 17.195,03 em três dias, 41,97% da venda dela**. Sem somar
> isso, o teste que pegou a semana truncada de 09–15/11 vira alarme falso toda
> semana. O relatório de pedidos do iFood **não** muda: ele é do iFood e sempre
> cobriu todas as lojas.
>
> **MEDIDO EM 16–22/11: a BIGG'S 07 é 13,4% a 14,4% do iFood da rede** nos dias
> normais (16/11 13,68% · 17/11 14,44% · 20/11 13,46% · 21/11 13,62% · 22/11
> 13,36%; o 18/11 caiu a 8,15% e o 19/11 a 11,88%, que é a própria migração). O
> teste da semana saiu assim, e a queda a partir de 18/11 **é a loja saindo do
> Cloudfy**, não pedido faltando:
>
> | Dia | iFood (itens − incentivo) | Cloudfy | Cloudfy/iFood |
> |---|---:|---:|---:|
> | seg 16/11 | 68.022,69 | 65.746,45 | 96,65% |
> | ter 17/11 | 54.027,40 | 51.539,92 | 95,40% |
> | qua 18/11 | 68.914,45 | 61.974,33 | **89,93%** |
> | qui 19/11 | 91.881,31 | 95.429,77 | 103,86% |
> | sex 20/11 | 109.844,64 | 109.247,33 | 99,46% |
> | sáb 21/11 | 101.927,86 | 92.865,81 | **91,11%** |
> | dom 22/11 | 76.135,91 | 60.937,10 | **80,04%** |
> | **soma** | **570.754,26** | **537.740,71** | **94,22%** |
>
> **Enquanto a BIGG'S 07 estiver fora do Cloudfy, a referência do teste deixa de
> ser ~99% e passa a ser ~86%** (100% menos a fatia dela). O 19/11 a 103,86% e o
> 20/11 a 99,46% são os dias em que o export do PDV novo foi somado ao Cloudfy
> antes do teste; o 21 e o 22/11 ficaram baixos porque o PDV dela não registrou.
> Ou seja: **o teste continua servindo, mas só depois de somar a BIGG'S 07 no
> lado Cloudfy** — e quando não der para somar, comparar a fatia que falta
> contra os 13,4%–14,4% medidos aqui.

Isso entrega os três arquivos em `saida/`:

| Arquivo | O que é |
|---|---|
| `vendas_card.png` | o quadrinho roxo pronto para o print do WhatsApp |
| `texto_whatsapp.txt` | o texto de venda bruta + entrada prevista |
| `formas_agrupadas.csv` | a tabela em CSV (`;` e decimal BR, abre no Excel) |

Depois: mandar o PNG e o texto no chat, com a tabela também em markdown na
resposta, e o fechamento (soma dos dias) conferido.

> **O TEXTO VAI NA CONVERSA, NÃO EM ARQUIVO** — padrão dela, 11/12:
> *"padrão: enviar os textos de wpp na conversa, sem abrir janela"*. O
> `texto_whatsapp.txt` continua sendo gerado e fica no `saida/`, mas o que ela
> lê é a mensagem daqui: **colar o texto inteiro na resposta**, pronto para
> copiar, em vez de mandar o arquivo. O PNG continua indo como imagem, que é o
> único jeito de ele chegar. Vale para o envio 1 e para o envio 2.

> **NÃO MANDAR O PNG E O TEXTO ANTES DE TER TODAS AS PEÇAS DO DIA.** Bronca dela
> em 24/11: *"não mande a foto e o texto, antes de ter tudo! eu mandei sem o
> bloco do ifood pq esqueci que tinha"*. Eu entreguei o quadrinho e o texto de
> terça sem o bloco do iFood, ela repassou, e só depois lembrou que tinha o
> quadro do portal na mão.
>
> **O texto é um envio só, não vai em parcelas.** Antes de montar, conferir o
> que aquele dia exige e **cobrar o que faltar**:
>
> | Dia | O que o texto precisa além dos cupons |
> |---|---|
> | **terça** | a prévia do iFood — relatório de pedidos da semana seg–dom |
> | **quarta** | o repasse real — quadro do portal e/ou extrato financeiro |
> | **dia 16** | os três `CONSUMO COLABORADORES` do ciclo 16→15 |
> | qualquer dia | o export do PDV novo da BIGG'S 07 |
>
> Se a peça não vier, **perguntar antes de compilar**. Entregar e completar
> depois não conserta: o que foi para a diretoria já foi.

> **NUNCA AFIRMAR SUPERLATIVO SEM RODAR A CONSULTA.** "Melhor dia", "maior
> venda", "recorde", "o mais fraco", "acima da média" — **nada disso sai no
> chat sem antes somar o `historico_vendas.csv`**. Ela repassa o que eu escrevo
> para a diretoria.
>
> Em 29/10 eu disse que a venda de R$ 197.097,55 tinha sido *"o melhor dia de
> semana do mês"*, com a faixa *"os outros ficaram entre R$ 160 e R$ 191 mil"*.
> **Era falso**: no mês a quinta 08/10 fez R$ 218.045,26 e a 15/10 fez
> R$ 200.546,72. O dia ficou em **12º de 22** em outubro e **21º de 44** no
> caderno. Eu tinha o arquivo na mão e afirmei de cabeça, a partir dos últimos
> dias que tinha processado. A reação dela foi *"e se eu tivesse mandado isso
> pra diretoria?"* — e ela estava certa.
>
> A consulta é barata, três linhas de Python sobre o caderno. **Rodar sempre,
> e dizer o recorte** (do mês? do histórico? só das quintas?), porque o mesmo
> número muda de leitura conforme o corte: 29/10 é a 5ª melhor quinta de 7,
> mas o 21º dia de 44.
>
> Vale para o **comparativo de dias da semana** também: comparar sexta com
> sexta, sábado com sábado. Misturar dia útil com fim de semana não diz nada —
> sábado faz R$ 296 a 320 mil e quarta faz R$ 164 a 175 mil.

Flags úteis:

- `--dia 04/09/2026` — usa só aquele dia. **Sem a flag, todos os dias do PDF
  são somados num bloco único** (foi o que ela pediu: "em um dia só").
- `--mes-anterior <pdf>` — PDF do mesmo intervalo do mês anterior, de onde sai
  o voucher D+30. **Sem ele, o script procura esses dias no
  `historico_vendas.csv`** (ver abaixo) e só desiste se não tiver nenhum.

  > **SUPERADO EM 10/11: o voucher não sai mais do espelho do período.** Ele
  > sai do caderno pela **data de liquidação**, com o prazo mudando de 30 para
  > 15 dias na data de corte (ver *A migração do voucher para D+15*, no fim).
  > `--mes-anterior` continua aceito e continua alimentando o caderno, mas não
  > é mais a fonte do voucher. Tudo o que vem a seguir neste bloco descreve o
  > modelo antigo, que hoje só roda com `--voucher-espelho`.

  > **O par é o MESMO DIA DO RELATÓRIO, não o dia previsto.** Relatório de
  > 28/10 → voucher de **28/09**, mesmo que a entrada prevista seja 29/10.
  > Em 29/10 ela mandou o 29/09 por engano e eu levantei a dúvida — podia ser
  > que D+30 contasse a partir do dia previsto. **Ela respondeu que foi erro
  > dela** (*"não, mandei errado"*): a convenção do dia do relatório vale, e
  > `um_mes_antes()` está certo. **Não levantar isso de novo.**

  > **O PAR É O ESPELHO DO PERÍODO, e no mês curto ele tem um dia a menos.**
  > Ela confirmou em 03/11: *"eu tenho que tirar no mesmo período que eu tiro o
  > crédito e débito"*. O espelho de **30/10 a 02/11 é 30/09 a 02/10** — três
  > dias para quatro de venda, porque **não existe 31/09**. O bloco sai com um
  > dia de voucher a menos e o script avisa; em troca o 31/10 nunca é reclamado
  > por ninguém (novembro não tem dia 31), então na conta do mês se anula.
  >
  > **NÃO deslocar o alvo repetido para o dia seguinte.** Em 03/11 eu fiz isso —
  > mandei o par de 31/10 andar de 30/09 para 01/10 — e com isso pedi a ela o
  > **03/10**, que é o par de 03/11, o bloco do dia seguinte. Ela cortou na hora:
  > *"mas 03/10 eu mando amanhã, pq tenho que mandar hoje?"*. Deslocar empurra a
  > fila inteira e rouba do relatório seguinte o par dele. `alvos_do_voucher()`
  > mapeia dia a dia e **só tira a repetição**, sem andar com nada.
- `--dia-previsto dd/mm/aaaa` — força a data da entrada prevista (o padrão é o
  dia seguinte ao último dia do relatório, já tratando virada de mês).
- `--a-prazo outro.csv` — outra tabela de recebíveis (padrão: `vendas_a_prazo.csv`).
- `--entrada forcar.json` — sobrescreve na mão qualquer parcela:
  `{"vendas": 0, "voucher": 0, "a_prazo": 0}`

## Regras que ela já definiu (não perguntar de novo)

1. **Descartar** as colunas `QTDE. CLIENTES` e `TICKET MÉDIO`. A tabela final
   tem só **FORMA DE PAGAMENTO · TOTAL · % DO TOTAL**.
2. **Agrupar mantendo o nome do primeiro da dupla:**
   - `TEF - DEBITO` + `CARTAO DEBITO` → **TEF - DEBITO**
   - `TEF - CREDITO` + `CARTAO CREDITO` → **TEF - CREDITO**
   - `PIX MAQUININHA` + `PIX - TEF` → **PIX MAQUININHA**
   - `VOUCHER IFOOD (DESCONTO)` + `IFOOD` → **VOUCHER IFOOD (DESCONTO)**

   > **O Pix de TEF está entrando loja a loja, e com DOIS nomes diferentes.**
   > É Pix: mesma liquidação (venda do dia) e mesma taxa zero do
   > `PIX MAQUININHA`. Fora do `GRUPOS` ele some da entrada prevista.
   >
   > | Rótulo | Onde | Desde |
   > |---|---|---|
   > | `PIX - TEF` | BIGGS 07 - JAMIL E AÇAÍ | 07/10 (R$ 2.268,71) |
   > | `PIX - TEF` | BIGGS 11 - SANTO AMARO | 09/10 |
   > | `TEF - PIX` | BIGGS 01 - MARINGÁ | 09/10 (R$ 159,58, teste) e cheio em 10/10 |
   >
   > São o **mesmo meio com nomes trocados** — o Cloudfy nomeia conforme a loja.
   > Como a implantação está correndo, **esperar mais nomes e mais lojas**.
   > Se ela disser que é outra coisa, é tirar a linha do `GRUPOS`.

   > **LOJA NOVA COM PIX DE TEF AGORA GRITA** (pedido dela em 14/10). O aviso de
   > forma nova só pega **nome** novo — uma loja estreando com um nome já
   > conhecido passava calada. Agora o script olha a coluna `Filial` do xlsx de
   > cupons, compara com **`pix_tef_lojas.csv`** e, para cada par (loja, forma)
   > inédito, imprime `ATENCAO: PIX DE TEF ESTREOU EM LOJA NOVA` com o dia e o
   > valor, **e grava a estreia**. Avisa uma vez só; o caderno vira o mapa da
   > implantação sem ninguém manter tabela na mão.
   >
   > Só funciona com o **xlsx de cupons** (o PDF não tem filial). Outro caderno:
   > `--lojas-pix-tef`.

   > **Forma nova agora GRITA no console.** `FORMAS_CONHECIDAS` lista tudo o que
   > o Cloudfy já mandou, e qualquer nome fora dela sai como
   > `ATENCAO: FORMA NOVA que o script nao conhece`, com o valor. Antes disso a
   > forma entrava calada no quadrinho e **sumia** da previsão, que é exatamente
   > como o `PIX - TEF` passou batido na primeira rodada de 08/10.

   > **O histórico do Pix também lê a forma JÁ AGRUPADA** (`aplicar_grupos()`).
   > A madrugada vinha agrupada de `ler_cupons()` e o total do dia não — então
   > o `DIURNO` de 07/10 saiu R$ 17.059,08 contra um total de R$ 18.835,53, e a
   > fatia ficou 9,77% em vez de 10,95%. Corrigido.
3. **`TEF - TICKET` ENTRA NO `TEF - VOUCHER`** — decisão dela em 30/11, depois
   de perguntar *"o que é tef ticket?"* e eu responder que era a bandeira
   Ticket, mantida à parte por escolha dela: *"o tef ticket é voucher. Soma
   junto no card"*.

   **Isso desfaz a separação que valia desde o começo**, e que estava escrita
   aqui como "ela desfez esse agrupamento de propósito — não juntar de novo".
   A TICKET é vale no TEF, mesma família da ALELO, VR e PLUXEE que já caíam
   nessa linha.

   **O `VOUCHER` continua em linha própria**: é o vale lançado direto no
   caixa, outro canal. Ela falou da TEF - TICKET, não dos dois. Se quiser os
   três numa linha só, é uma linha no `GRUPOS`.

   **Não muda número nenhum da previsão** — o `FORMAS_VOUCHER` já somava as
   três com a mesma taxa de 6,90%. Muda só o card, que passa de 10 para 9
   linhas.
4. Ordenar o quadrinho **do maior para o menor percentual**, com linha `Total`
   no pé.
5. Valores em **padrão brasileiro** (`R$ 1.089.716,13`).
6. **Não usar o nome da loja do cabeçalho do PDF.** O PDF vem com "ROBS", mas
   isso é erro do relatório — o valor é de **todas as filiais**. O subtítulo do
   quadrinho é sempre `Vendas de <período> · Todas as filiais`.

As regras 2 e 3 vivem no dicionário `GRUPOS` no topo de `gerar_relatorio.py`.
Mudança de agrupamento se faz lá, não na mão na resposta.

## Entrada prevista — como cada parcela é calculada

| Parcela | De onde sai |
|---|---|
| **Cartão (D+1)** | `TEF - CREDITO` + `TEF - DEBITO` do período atual, **já agrupados** (ou seja, com CARTAO CREDITO e CARTAO DEBITO dentro), **líquidos de taxa**. |
| **Pix** | **a venda do dia**, junto com crédito e débito (decisão dela em 30/09). O modelo D+0 — parcela própria, estimada pelo histórico, fim de semana caindo na segunda — só entra com `--pix-d0`. |
| **Voucher D+30** | soma de `VOUCHER` + `TEF - VOUCHER` + `TEF - TICKET` do PDF de `--mes-anterior`. Voucher liquida em 30 dias, então o previsto de hoje é a venda de voucher de um mês atrás. |
| **Repasse do iFood** | **valor informado na mão** em `--ifood-valor`, já líquido, por entidade (Grupo Ragga, Dell Iris). Cai na quarta, referente à semana segunda a domingo anterior. |
| **Vendas a prazo** | `vendas_a_prazo.csv`, os títulos cujo `VENCIMENTO` é o **dia anterior** à data prevista: é boleto, compensa em **D+1** (vence 20/09 → entra na previsão de 21/09). Fora disso a parcela não entra. **Cobre todo o B2B, iKI inclusive.** |
| **Depois da meia-noite** | o que foi vendido depois do corte **sai** da previsão de amanhã e fica gravado em `pos_meia_noite.csv` para entrar sozinho na do dia seguinte. Valor informado em `--pos-meia-noite`. |

### O Pix: hoje entra como a venda do dia

> **DECISÃO DELA, 30/09: o Pix volta a ser a VENDA DE ONTEM**, na mesma linha
> de crédito e débito, sem estimativa. É o modelo antigo. Toda a máquina de
> D+0 descrita abaixo continua no código e volta com **`--pix-d0`**, mas o
> padrão (`PIX_D0_PADRAO = False`) é o Pix como venda do dia.
>
> Na prática: a linha do Pix no texto é o Pix do relatório menos a madrugada
> dele, mais a madrugada da véspera — igual ao cartão. O arrasto volta a levar
> o Pix junto.

O que está escrito abaixo é **por que o D+0 existe**, e vale se ela mandar
ligar de novo.

**O Pix não é D+1.** Ela confirmou em 23/09: o Pix da maquininha liquida no
mesmo dia da venda, e por isso a previsão estava saindo alta. Em 22/09 o texto
previu R$ 18.029,16 de Pix (o Pix vendido em 21/09) e caíram R$ 10.300,08 —
porque o Pix de 21/09 já tinha caído em 21/09.

Consequência: a previsão de hoje precisa do Pix de **hoje**, que de manhã ainda
não foi vendido. Ela sai de duas partes:

| Parte | De onde |
|---|---|
| **madrugada** | o que foi vendido depois da meia-noite no relatório de ontem — já é hoje no calendário, é número **real** |
| **resto do dia** | **estimativa**: mediana do mesmo dia da semana nas últimas `PIX_AMOSTRAS` (4) semanas, em `historico_pix.csv` |

#### Mas não cai em fim de semana

Ela confirmou em 23/09: **o Pix não liquida sábado nem domingo**. Os dois se
acumulam e caem **na segunda**, junto com a própria segunda. Então:

| Dia previsto | Parcela de Pix |
|---|---|
| terça a sexta | só o próprio dia |
| **sábado e domingo** | **nenhuma** — o script avisa e diz em que segunda aquilo entra |
| **segunda** | **três dias**: sábado + domingo + segunda |

Na segunda, só a parte da própria segunda é estimada: sábado e domingo **já
foram vendidos** e saem do histórico, com número real. Por isso o texto da
segunda sai com `de Pix de sábado, domingo e segunda` — quem lê na ponta
precisa saber que ali estão três dias, senão o número assusta (na segunda
21/09 teria dado R$ 66.279,83 contra ~R$ 17 mil de um dia comum).

Isso depende de o relatório ter rodado no domingo: é ele que grava o sábado no
histórico. Se faltar, o script **avisa** e estima aquele pedaço também.

`liquida_pix_em()` e `dias_do_pix()` cuidam disso, no topo de
`gerar_relatorio.py`. Feriado ainda **não** é tratado — só fim de semana.

O script **grava o histórico sozinho** a cada rodada (`DATA;DIURNO;MADRUGADA;TOTAL`,
com `DIURNO` = o Pix do dia fora a madrugada). Sem mesmo-dia-da-semana
suficiente ele cai para a mediana dos últimos 7 dias e **avisa no console**.

O mesmo dia da semana repete muito bem — medido entre agosto e setembro:
quarta 15.099,81 × 15.275,55 (1,2%), quinta 19.932,16 × 19.996,37 (0,3%),
segunda 16.137,65 × 16.898,14 (4,7%), sexta 24.210,28 × 22.923,79 (5,3%). O
sábado foi o pior (29.845,30 × 23.485,08, 21%).

Flags: `--pix-hoje VALOR` força a estimativa, `--sem-pix` tira a parcela,
`--historico outro.csv` aponta para outro arquivo.

#### Quanto a estimativa erra — medido

Comparando o mesmo dia da semana de agosto contra setembro (um mês de
distância), o erro do estimador em dia normal:

| Dia | Agosto | Setembro | Erro |
|---|---:|---:|---:|
| segunda | 17.368,32 | 17.747,02 | 2,1% |
| quarta | 15.879,42 | 16.239,68 | 2,2% |
| quinta | 21.475,26 | 21.785,56 | 1,4% |
| sexta | 26.683,15 | 26.180,01 | 1,9% |
| sábado | 34.289,17 | 27.711,73 | **23,7%** |

Ou seja: **2% em dia normal**, e o risco mora nos dias atípicos. Não adianta
refinar a fórmula — o que estraga a previsão é evento, não método.

#### O alerta de fatia (o que realmente quebra a estimativa)

**O Pix é uma fatia muito estável da venda**: 8,68% a 10,51% em 12 dos 13 dias
medidos, mediana **9,56%**. Quando foge disso não foi o cliente que mudou de
hábito — foi a operação.

Em **22/09 o Pix foi 4,97% da venda** e o débito bateu recorde (23,58%, contra
~20% de sempre), com a venda total quase igual à véspera. O dinheiro não sumiu:
**mudou de forma**, o que tem cara de maquininha sem Pix em alguma loja.

Por isso o script confere a fatia do dia anterior contra o histórico e, quando
o desvio passa de `PIX_DESVIO_ALERTA` (25%), **acende um ALERTA no console**
com os dois cenários: a estimativa normal (se foi pontual) e a estimativa
corrigida pela fatia de ontem (se o problema continuar), já com o comando
`--pix-hoje` pronto para colar.

**Isso não muda número nenhum sozinho** — quem decide é ela, que sabe se
resolveram ou não.

**Mas o dia anômalo sai da base de estimativa.** `dia_anomalo()` marca os dias
cuja fatia foge da faixa, e `estimar_pix()` os ignora: eles medem um problema
de operação, não o hábito do cliente. Sem isso, a terça 22/09 (Pix a 4,97%)
puxava a estimativa de todas as terças seguintes — em 29/09 daria R$ 12.819,23
em vez de R$ 17.437,63. Hoje estão marcados **22/09 (4,97%) e 23/09 (1,75%)**.

Junto com isso, **uma amostra do mesmo dia da semana já vale mais que a
mediana de sete dias misturados** — antes eram necessárias duas, e o fallback
de 7 dias mistura sábado com segunda.

> **O Pix não usa mais o `pos_meia_noite.csv`.** Quem guarda a madrugada dele
> é o próprio `historico_pix.csv`, que tem a coluna `MADRUGADA` de cada dia —
> o arrasto ficou só para crédito e débito, que são D+1.

> **Fica em aberto: o dia do Pix parece fechar por volta das 23h.** Em 22/09
> caíram R$ 10.300,08 contra R$ 8.655,58 de Pix vendidos no dia de calendário.
> A diferença bate com o Pix de 21/09 vendido depois das 23h (o melhor ajuste
> deu 22h58, erro de R$ 138). **É uma amostra só** — conferir conforme ela for
> passando o recebido de cada dia, e só então mexer.

`PAGAMENTO ONLINE` **é o iFood** e fica fora da parcela diária de cartão + Pix
porque tem repasse próprio, semanal. Isso confere com o modelo dela: no print
de 27/08 o previsto (R$ 101.481,14) bate com crédito + débito + Pix
(R$ 102.999,18) e não com nada que inclua o pagamento online.

### O corte da meia-noite

**O Cloudfy não vira o dia.** Ela confirmou em 17/09: a venda feita depois da
meia-noite continua gravada na data do dia anterior, o relatório não corta às
02h nem em hora nenhuma. Para a **venda** isso está certo — é a mesma noite de
operação, e o quadrinho tem que sair assim. Para o **recebimento** não: a
adquirente carimba a transação pela data do calendário, então o cartão passado
00h30 liquida junto com o dia seguinte.

Então esse pedaço **sai da previsão de amanhã e entra na de depois de amanhã**.
O jeito certo de fazer isso é com o relatório de cupons, que traz a hora:

```bash
python3 gerar_relatorio.py 16-09.pdf --mes-anterior 16-08.pdf \
    --cupons Relatriodecuponsdevendas_*.xlsx --saida saida
```

`--cupons` lê o `Relatriodecuponsdevendas_*.xlsx` do Cloudfy (aba `Planilha`,
cabeçalho na linha 1: `Filial · Caixa · Data · Cupom · Hora · Itens · Chave ·
CPF/CNPJ · Nome do cliente · Desc. pagam. · Nr. parc · Vl. pagamento`), agrupa
as formas pelas mesmas regras de `GRUPOS` e separa sozinho o que foi vendido
**da meia-noite até `HORA_ABERTURA` (05h)**. Ele também **confere o total
contra o PDF** e avisa se divergir.

> **O relatório de cupons bate exatamente com o PDF.** Medido em 16/09/2026:
> R$ 175.023,83 nos dois, e forma a forma idêntico (17 filiais, 4.454 cupons).
> É a mesma base, só que aberta — então dá para pedir esse arquivo junto com o
> PDF e o corte sai sem ninguém digitar nada.

Medido em 16/09: R$ 3.866,81 de cartão + Pix depois da meia-noite (crédito
R$ 1.652,52, débito R$ 1.250,16, Pix R$ 964,13), de um total de R$ 11.385,50
vendidos na madrugada — o resto é pagamento online, dinheiro, a prazo e
voucher, que não entram nessa parcela.

Sem o xlsx, dá para informar na mão:

```bash
python3 gerar_relatorio.py 15-09.pdf --mes-anterior 15-08.pdf \
    --pos-meia-noite "credito=1200" --pos-meia-noite "debito=900" \
    --pos-meia-noite "pix=400" --saida saida
```

- `--pos-meia-noite` aceita `[FORMA=]VALOR` e pode repetir. As formas são
  `credito`, `debito` e `pix` (também aceita o nome completo). **Sem forma, o
  valor é rateado** entre as três na proporção do próprio dia.
- O valor é subtraído da parcela de cartão + Pix **e gravado** em
  `pos_meia_noite.csv` (`DATA DE ENTRADA;FORMA;VALOR;ORIGEM;CORTE`), com data
  de entrada = dia previsto + 1.
- No dia seguinte o script **lê esse arquivo sozinho** e a parcela entra como
  linha própria, já líquida de taxa, no console e no texto.
- Rodar o mesmo dia duas vezes **não dobra**: as linhas daquela origem são
  regravadas.
- `--corte HH:MM` só muda o rótulo (padrão `00:00`); `--sem-arrasto` ignora o
  que está guardado; `--arrasto outro.csv` aponta para outro arquivo.

> **O PDF de vendas por forma de pagamento não tem hora** — por isso o
> `--cupons`. Sem `--cupons` e sem `--pos-meia-noite` nada é separado, e o
> script **avisa** que a previsão saiu com tudo e que nada foi guardado para o
> dia seguinte.

### A regra do iFood

O fechamento do iFood é de **segunda a domingo**, e isso abre **duas** datas em
que a parcela entra:

| Dia previsto | O que é | Entra no total? | De onde |
|---|---|---|---|
| **Segunda** | **prévia**: a semana fechou domingo, então o valor já dá para calcular | **NÃO** — sai num bloco à parte do texto | faturado do Cloudfy (`--ifood`) com as taxas |
| **Quarta** | o repasse **entra de verdade** | **SIM**, é parcela do total | valor na mão (`--ifood-valor`), já líquido |

**A regra que resolve tudo: a semana fecha no domingo e o dinheiro entra na
quarta.** Segunda é só quando já dá para saber o número — não é entrada de
segunda. Por isso a prévia fica **fora do total do dia** e vai no texto como
bloco separado (`🛵 REPASSE DO IFOOD — ENTRA QUARTA dd/mm`). Somar a prévia no
total de segunda contaria o mesmo dinheiro duas vezes, já que segunda 14/09 e
quarta 16/09 apontam ambas para a semana 07/09 a 13/09.

Nos outros dias da semana não há janela, e os PDFs de `--ifood` são ignorados
com aviso.

> **DECISÃO DELA, 10/11: A PRÉVIA PASSA A SAIR NA TERÇA.** Pedido dela no
> mesmo dia em que mudou o voucher: *"poe o bloco do ifood hoje, vou mudar pra
> terça"*. O motivo já estava medido — nas três vezes em que o relatório de
> pedidos foi puxado na terça (13/10, 28/10 e 03/11) ele veio praticamente
> fechado (1, 0 e 7 pedidos sem liquidar), e o chute de 72% sobre os não
> liquidados, que é a parcela mais frágil da prévia, desaparece.
>
> `eh_previa_ifood()` agora aceita **segunda e terça**. Os dois continuam
> valendo: a prévia fica fora do total, então sair nos dois dias não conta
> dinheiro duas vezes — só repete o bloco. A quarta continua sendo o repasse.
>
> **O ganho só existe se o relatório for puxado na terça de verdade.** Em
> 10/11 ela mandou o mesmo export da segunda (os mesmos 866 pedidos de domingo
> sem liquidar), e a prévia saiu com a estimativa igual à do dia anterior.

> **VALENDO DE VERDADE A PARTIR DE 16/11.** Ela confirmou na segunda 16/11:
> *"vou puxar o ifood amanhã na terça"*. Então a rotina mudou de lado:
> **não pedir o relatório de pedidos na segunda** — a segunda sai sem bloco do
> iFood, e a prévia é cobrada e montada na **terça**. A quarta continua sendo
> o repasse, e o repuxe de quarta continua valendo para fechar a semana com
> número real.

> **FERIADO NA SEGUNDA EMPURRA A PRÉVIA PARA A TERÇA.** Em 02/11 (Finados) não
> saiu texto nenhum, e a prévia da semana 26/10 a 01/11 ficaria sem dia: a
> quarta já é o repasse, não a prévia. Ela cobrou em 03/11 — *"cade o texto de
> hoje com o ifood de amanha?"*. A prévia escorrega junto com a liquidação, e
> `eh_previa_ifood()` trata terça com segunda parada igual a segunda. Continua
> **fora do total**, com `Previsão de recebimento` e `Entra na quarta, dd/mm`.

> **O RETIDO SÓ EXISTE NA QUARTA** — confirmado por ela em 03/11: *"o retido é
> estimado, só temos na quarta"*. Então na prévia ele vai com `~` no
> `--ifood-retido` (sai com `~` no texto, que é como ela marca estimativa), em
> ~4,1% do repasse, e na quarta é substituído pelo número do portal.

### O relatório de pedidos do iFood (fonte certa da prévia)

A Hylary exporta toda segunda o `relatorio-pedidos_*.xlsx` do iFood, cobrindo
a semana seg–dom. **Ele traz o `VALOR LIQUIDO (R$)` pronto, por pedido** — é a
fonte da prévia de segunda, muito melhor que estimar taxa sobre o Cloudfy.

Regra de limpeza: **descartar só os `CANCELADO`**. Manter `CONCLUIDO`,
`CANCELAMENTO PARCIAL` e `CONFIRMED`.

Identidade validada em 96,3% das linhas:

```
VALOR LIQUIDO = VALOR DOS ITENS − INCENTIVO PROMOCIONAL DA LOJA + TAXAS E COMISSOES
```

#### A estrutura de taxa — o que o arquivo permite afirmar

> **NÃO tentar decompor `TAXAS E COMISSOES` em comissão / transação /
> antecipação.** O arquivo traz **um número agregado por pedido** e não abre a
> composição. Uma tentativa anterior chegou a "10,600% × itens + taxa fixa"
> com erro de R$ 0,004, mas isso era **circular**: o ajuste foi feito num
> grupo selecionado por esse mesmo resíduo. Ajustando por loja, o percentual
> varia de **9,46% a 13,61%** com erro de ~R$ 1 por pedido — ou seja, a
> fórmula não se sustenta.

O que **é** medível, e basta para o relatório:

| Recorte | Taxa efetiva sobre os itens | Taxa média por pedido |
|---|---:|---:|
| ENTREGA (14.035 pedidos) | **20,41%** | R$ 9,41 |
| PARA RETIRAR (239 pedidos) | **12,10%** | R$ 6,27 |

**A taxa é fortemente regressiva** — quanto menor o pedido, maior a mordida:

| Itens do pedido | Taxa efetiva | Taxa por pedido |
|---|---:|---:|
| até R$ 25 | 30,27% | R$ 6,54 |
| R$ 25 a 40 | 24,31% | R$ 7,87 |
| R$ 40 a 60 | 19,85% | R$ 9,72 |
| R$ 60 a 100 | 16,97% | R$ 12,79 |
| acima de R$ 100 | 14,54% | R$ 19,60 |

A taxa por pedido sobe bem mais devagar que o valor do pedido, o que confirma
que existe **um componente fixo por pedido** — mas o tamanho exato dele não sai
deste arquivo.

#### O desconto real é ~40%, não 12%

Semana 07–13/09, pedidos liquidados:

| | | % dos itens |
|---|---:|---:|
| Valor dos itens | R$ 659.012,79 | 100% |
| − Incentivo promocional da **loja** | −R$ 110.321,83 | 16,74% |
| − Comissão + transação | −R$ 69.855,36 | 10,60% |
| − Taxa fixa por pedido | −R$ 63.648,41 | 9,66% |
| **= Valor líquido** | **R$ 397.039,13** | **60,25%** |

O incentivo promocional da loja é desconto que o Grupo banca, não taxa, mas
sai do líquido igual — e é a maior das deduções.

> **A antecipação de 1,59% não está no relatório.** O `VALOR LIQUIDO` é
> anterior a ela. Aplicar sempre no fim, sobre o total da semana.

> **Cuidado: o último dia da semana costuma vir incompleto.** Em 07–13/09,
> **803 dos 1.603 pedidos de domingo** estavam com taxa e líquido zerados (não
> liquidados). Os outros seis dias vieram completos. **Sempre conferir quantas
> linhas têm `VALOR LIQUIDO = 0` e em que dia caem**; se houver, estimar o que
> falta pela razão líquido/itens dos liquidados e avisar no chat.

#### Como montar a prévia a partir do relatório

1. Descartar só os `CANCELADO`.
2. Somar `VALOR LIQUIDO (R$)` dos pedidos liquidados.
3. Estimar as linhas com líquido zerado (o último dia costuma vir assim),
   aplicando aos itens delas a razão líquido ÷ itens dos já liquidados.
4. **Aplicar 1,59% de antecipação sobre o total.** O relatório de pedidos
   **não traz a antecipação** — ela incide depois, sobre o líquido, na média.

> **REGRA DURA: o número do iFood SEMPRE sai com a antecipação aplicada.**
> Nunca mandar o líquido cru do relatório de pedidos, nem na prévia de segunda
> nem no repasse de quarta, e nunca perguntar se aplica — ela já parametrizou
> isso. Em 14/09 a prévia foi mandada com R$ 422.999,70 (sem a antecipação) e a
> diretoria ficou esperando R$ 422 mil de um repasse de R$ 416.274,00.
>
> Para não depender de ninguém lembrar, passar o número do relatório em
> **`--ifood-liquido`**, que aplica os 1,59% sozinho e mostra a memória de
> cálculo. O `--ifood-valor` continua existindo para o **valor final**, já com
> tudo aplicado — e agora avisa no console quando é usado sozinho.
>
> ```bash
> python3 gerar_relatorio.py 15-09.pdf --mes-anterior 15-08.pdf \
>     --ifood-liquido "Semana 07 a 13/09=422999.70" --saida saida
> #   422.999,70 - 1,59% = 416.274,00
> ```

Feito em 07–13/09:

| | |
|---|---:|
| Liquidados | R$ 397.039,13 |
| + domingo estimado | R$ 25.960,57 |
| = líquido do relatório | R$ 422.999,70 |
| − antecipação 1,59% | −R$ 6.725,70 |
| **= previsão de recebimento** | **R$ 416.274,00** |

Faturamento da semana (`VALOR DOS ITENS`, sem cancelados): R$ 700.841,32.

No texto isso vai como bloco próprio, via `--ifood-valor` (a previsão já
líquida) e `--ifood-faturado` (o bruto, só para exibir):

```bash
python3 gerar_relatorio.py 11-13-09.pdf --mes-anterior 11-13-08.pdf \
    --ifood-valor "Previsao=422239.80" --ifood-faturado 700841.32 --saida saida
```

#### O que o iFood retém do repasse

Quando o iFood desconta algo do próprio repasse antes de creditar — hoje a
**parcela do empréstimo** (22 parcelas; a 18ª, de R$ 40.758,73, caiu na semana
21–27/09) — isso entra em `--ifood-desconto "[ROTULO=]VALOR"`, que pode
repetir. O valor é abatido da parcela e sai como **linha própria** no bloco do
iFood, para a Amanda ver o repasse cheio, o que foi retido e o que sobra:

```
· Faturamento: R$ 651.314,45
· Repasse previsto: R$ 401.767,14
· Parcela 18/22 do empréstimo: −R$ 40.758,73
· Retido (dívidas Santander/Safra): −R$ 16.900,01
· Previsão de recebimento: *R$ 361.008,41*
```

**O bloco sai nos dois dias, não só na segunda.** Na quarta o repasse já é
parcela do total, e o bloco vira a **abertura daquela linha**.
Ele aparece sempre que houver `--ifood-faturado` ou `--ifood-desconto`; sem
nada disso o texto sai só com a linha no total, como antes.

> **DECISÃO DELA, 14/10 — SUPERADA PELA DE 05/11, abaixo. Fica só como
> histórico.** Na época: no TOTAL do dia entra o REPASSE PREVISTO, não o
> líquido. O motivo é como a Amanda lê o texto: *"ela olha o que entrou e
> depois os descontos estão nas previsões"*. Então a linha da quarta leva
> R$ 407.149,40 (o repasse), e o bloco abaixo continua mostrando retido,
> empréstimo e a **previsão de recebimento** de R$ 324.085,04.
>
> Bate com a mecânica: o retido é segurado antes do crédito e a parcela do
> empréstimo é debitada **à parte, depois** — nenhum dos dois pertence à linha
> de entrada do dia.
>
> O fecho da quarta mudou junto, para ninguém somar errado:
> `Entra hoje, dd/mm. No total acima está o repasse de R$ X; os descontos saem
> à parte.`
>
> **A prévia de segunda continua saindo pelo LÍQUIDO.** Ela fica fora do total,
> então o que interessa ali é o que vai sobrar de fato. No `entrada`, a parcela
> `ifood` é o repasse e `ifood_liquido` é o que sobra.

> **REGRA DE 05/11: no total do dia entra o LÍQUIDO do iFood.** Pedido dela:
> *"para o iFood, nos próximos vc coloca o iFood líquido na linha das entradas
> tabom. Daí embaixo vc faz o bloco do iFood destacando cada entrada e saída
> dele, como já faz. No dessa semana por exemplo, os 326 entraria ali no
> entrada prevista"*. Eu levantei que com isso a linha deixa de ser "o que
> entra na conta" e passa a ser "o que sobra depois dos descontos do iFood",
> com a parcela do empréstimo saindo do total também, e ela confirmou:
> *"isso mesmo"*.
>
> Então `entrada['ifood']` é o **líquido** (repasse − retido − descontos), e
> `entrada['ifood_na_conta']` guarda o repasse − retido, que agora só aparece
> como linha intermediária no console. O fecho virou
> `Entra hoje, dd/mm. No total acima está o líquido, R$ X; o bloco acima abre a
> conta.`
>
> | Flag | O que é | No total do dia |
> |---|---|---|
> | `--ifood-retido` | segurado antes do crédito (dívidas Santander, Safra) | **sai** |
> | `--ifood-desconto` | debitado depois (antecipação, parcela do empréstimo) | **sai** |
>
> **O HISTÓRICO DESSA LINHA, para eu não ficar indo e voltando.** São quatro
> posições, nesta ordem: 14/10 o repasse cheio; **21/10** repasse − retido
> (*"no total lá de cima tem que ser o bruto que entra na conta de repasse
> mesmo"*); 28/10 ela pediu o cheio de novo e voltou atrás em minutos
> (*"desculpa, o texto tem que ser sem o retido mesmo, vc tava certo"*);
> **05/11** o líquido, confirmado. A diferença desta para as outras é que ela
> pediu com o número na mão e confirmou depois de eu apontar a consequência.
> **Mudar de novo só com pedido explícito e confirmação, do mesmo jeito.**

> **E o rótulo da última linha do bloco mudou** (pedido dela no mesmo dia): na
> quarta ela é `Líquido de recebimento`, porque o número já é o que sobra de
> fato. Na **prévia de segunda** continua `Previsão de recebimento` — ali ainda
> é estimativa.

Na quarta, passar em `--ifood-valor` o **repasse líquido de antecipação**, e os
descontos em `--ifood-desconto` — assim o bloco mostra a conta inteira e a
linha do total já sai abatida:

```bash
python3 gerar_relatorio.py cupons.xlsx --mes-anterior cupons_mes_anterior.xlsx \
    --ifood-valor "Semana 21 a 27/09=411789.77" \
    --ifood-retido "Retido (dívidas Santander/Safra)=16900.01" \
    --ifood-desconto "Parcela 18/22 do empréstimo=40758.73" \
    --ifood-faturado 651314.45 --saida saida
```

O **repasse** vai em `--ifood-valor`, o que o iFood **segura** em
`--ifood-retido` (sai do total) e o que é **debitado depois** em
`--ifood-desconto` (fica no total).

#### A cadeia inteira do repasse (o portal mostra, o relatório não)

Ela mandou em 28/09 o print do portal da semana 07–13/09, e ele fecha a conta
que o relatório de pedidos sozinho não fecha:

| | | |
|---|---:|---|
| Repasse | R$ 432.242,52 | as duas operações somadas |
| − Retido | −R$ 8.114,00 | **dívidas de bancos**: R$ 4.904,60 Santander + R$ 3.209,40 Safra |
| = Base bruta a receber | R$ 424.128,52 | |
| Caiu na conta | R$ 424.146,20 | R$ 17,68 a mais que a base |
| − Taxa de antecipação | −R$ 3.661,54 | debitada **à parte**, no mesmo extrato (R$ 1.058,48 devolvidos por exclusividade → custo líquido R$ 2.603,06) |
| **= Valor líquido recebido** | **R$ 420.484,66** | |

Três coisas que isso derruba:

1. **O relatório de pedidos SUBESTIMA o repasse.** O líquido dele foi
   R$ 422.999,70 e o repasse real R$ 432.242,52 — **2,19% acima**.
2. **A taxa de antecipação NÃO está errada — a base é que é menor.** Ela
   incide sobre pouco mais da **metade** do repasse (base implícita a 1,59%:
   R$ 230.285 de R$ 432.242, 53%; e R$ 240.578 de R$ 445.150, 54%), porque só
   parte do recebível é antecipada. **Não mexer na `IFOOD_ANTECIPACAO`** — ela
   foi confirmada por ela em 28/09. No efeito sobre a previsão, a antecipação
   pesa **~0,853% do repasse**.
3. **O retido só existe no portal.** São parcelas de dívida com Santander e
   Safra que o iFood segura antes de creditar — não saem em relatório nenhum,
   então **têm de ser perguntados a ela toda semana**.

A semana 14–20/09 (print de 28/09) confirma a estrutura e fecha a calibração:

| Semana | Líquido do relatório | Repasse | Relatório → repasse | Retido | % do repasse | Antecipação | % do repasse | Líquido recebido |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 07–13/09 | 422.999,70 | 432.242,52 | +2,19% | 8.114,00 | 1,88% | 3.661,54 | 0,847% | 420.484,66 |
| 14–20/09 | 437.288,24 | 445.150,58 | +1,80% | 19.839,19 | 4,46% | 3.825,19 | 0,859% | 421.490,89 |

**Dois dos três fatores são estáveis e viraram régua:**

| Fator | Valor | Uso |
|---|---:|---|
| **Não liquidados** | **66,4% dos itens** | medido direto em 30/09 (ver abaixo) — **não** 81,3% |
| Relatório fechado → repasse | **×1,0147** | sobra ~1,5% que o relatório não mostra, mesmo depois de tudo liquidado |
| Antecipação | **0,853% do repasse** | efeito prático dos 1,59% sobre ~54% de base |
| **Retido** | **imprevisível** | 1,88% numa semana, 4,46% na outra — **só sai do portal, perguntar sempre** |

#### A semana 21–27/09 fechou — e é a melhor medição que existe

Ela mandou o print do portal em 01/10, com o repasse já creditado em 30/09.
Essa é a **única semana com os dois lados reais**: relatório de pedidos
fechado (puxado na quarta) **e** repasse creditado.

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 409.315,62 | puxado na quarta |
| Repasse | R$ 414.830,96 | **×1,01347** sobre o relatório fechado |
| − Retido | −R$ 17.922,16 | R$ 14.663,32 Santander + R$ 3.258,84 Safra |
| = Base bruta a receber | R$ 396.908,80 | |
| Caiu na conta | R$ 396.913,49 | R$ 4,69 a mais |
| − Taxa de antecipação | −R$ 3.589,32 | **0,865% do repasse**; R$ 1.103,50 devolvidos por exclusividade → custo líquido R$ 2.485,82 |
| **= Valor líquido recebido** | **R$ 393.324,17** | |
| − Parcela 18/22 do empréstimo | −R$ 40.758,73 | **debitada à parte, não está dentro do repasse** |
| + Subsídio iFood | +R$ 3.667,05 | ver abaixo |
| **= o que sobrou de fato** | **R$ 356.232,49** | |

**A previsão que foi mandada em 30/09 era R$ 354.131,03** — ficou **0,44%
abaixo** do líquido recebido menos o empréstimo (R$ 352.565,44) e 0,59% abaixo
quando se conta o subsídio. É de longe o melhor acerto até hoje, e valida a
cadeia inteira.

Três coisas novas que esse print ensinou:

1. **O empréstimo NÃO está dentro do repasse.** `Caiu na conta` bate exatamente
   com `repasse − retido`; a parcela é debitada à parte, depois. Por isso ela
   entra como desconto **no fim** da conta, nunca abatida do repasse.
2. **Existe um `SUBSÍDIO IFOOD`**, R$ 3.667,05 nessa semana: o próprio iFood
   credita e abate do empréstimo dele, em 27 e 28/09, em 3 contas, categoria
   `Subsídio Empréstimo`. O custo real do empréstimo na semana foi
   R$ 37.091,68, não R$ 40.758,73. **Perguntar por ele junto com o retido.**
3. **Retido parcial é piso, não número final.** Ela passou R$ 16.900,01 como
   "semi atualizado" e fechou em R$ 17.922,16 — **6,0% acima**. Quando vier
   parcial, avisar no chat que a previsão tende a sair um pouco alta.

**As réguas, com três semanas:**

| Fator | 07–13/09 | 14–20/09 | 21–27/09 | Usar |
|---|---:|---:|---:|---|
| Relatório fechado → repasse | 1,0147* | 1,0147* | **1,01347** | **1,0135** — só esta foi medida com relatório fechado de verdade; as outras duas saíram de um fechado *estimado* |
| Antecipação / repasse | 0,847% | 0,859% | 0,865% | **0,857%** (média) |
| Retido / repasse | 1,88% | 4,46% | 4,32% | **imprevisível** — só sai do portal, perguntar sempre |

O retido não tem padrão (1,88% · 4,46% · 4,32%): **continua sendo pergunta de
toda semana**, e quando vier parcial, dizer isso no chat junto com a previsão.

#### A semana 28/09–04/10: segundo par fechado, e a régua se mexeu

Ela mandou em 07/10 o relatório da mesma semana puxado na quarta **e** o
quadro da API, com o repasse fechado. Segundo par completo seguido.

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 418.321,69 | nada zerado, 15.223 pedidos |
| Repasse total | R$ 424.901,97 | **×1,01573** sobre o relatório fechado |
| − Retido | −R$ 16.263,20 | **3,83% do repasse** |
| = Base bruta a receber | R$ 408.638,77 | |
| − Taxa de antecipação | −R$ 2.984,14 | **0,702% do repasse** |
| **= Valor líquido a receber** | **R$ 405.654,63** | sem empréstimo e sem subsídio nesta semana |

**A prévia de segunda foi R$ 398.542,31 — ficou 1,75% abaixo.** A conta do erro,
que é o que interessa:

| De onde veio | |
|---|---:|
| Retido: ela estimou ~R$ 18.450,00, veio R$ 16.263,20 | +R$ 2.186,80 |
| Não liquidados do domingo: usei 66,36%, valiam 80,42% | +R$ 3.372,21 |
| Fator relatório→repasse: usei 1,0135, foi 1,01573 | +R$ 932,94 |
| Antecipação: usei 0,857%, foi 0,702% | +R$ 620,37 |
| **Total** | **+R$ 7.112,32** |

> **A RAZÃO DOS NÃO LIQUIDADOS É RUÍDO, NÃO PADRÃO — usar 72% e parar de
> reajustar.** Quatro medições: **66,36%** (27/09), **80,42%** (04/10),
> **65,25%** (18/10) e **76,51%** (25/10). Duas em ~66% e duas em ~78%, sem
> mediana estável.
>
> Em 21/10 eu troquei a média de 73% pela "mediana de 66%" por ver padrão em
> três pontos — e a quarta medição desmentiu na semana seguinte: a prévia de
> 26/10 saiu **R$ 2.184,78 baixa** justamente por causa dos 66%. Antes disso,
> a de 19/10 tinha saído R$ 4.171 alta com 73%. **A régua erra para os dois
> lados e nenhum ajuste conserta**: cada medição nova move o número e a régua
> fica perseguindo barulho.
>
> Então: **média das quatro, 72%**, e não mexer mais sem uma explicação de
> *por que* a razão varia. Continua sendo a parcela mais frágil da prévia —
> dizer isso no chat toda segunda.
>
> **O que resolve não é a régua, é o dia de puxar.** Nas três vezes em que o
> relatório foi puxado na terça (13/10, 28/10 e 03/11) ele veio praticamente
> fechado — 1, 0 e 7 pedidos sem liquidar — e a estimativa deixa de existir.
> Em 03/11 os 7 zerados valiam R$ 268,84 de itens, ou seja R$ 193,56 de
> estimativa num repasse de R$ 372 mil.

**As réguas, agora com três pares fechados:**

| Fator | 21–27/09 | 28/09–04/10 | 12–18/10 | 19–25/10 | 26/10–01/11 | Usar |
|---|---:|---:|---:|---:|---:|---|
| Relatório fechado → repasse | 1,01347 | 1,01573 | 1,01533 | 1,00452 | 1,01034 | **1,0102** (média de seis, com 1,00198 de 09–15/11) |
| Antecipação automática / repasse | 0,865% | 0,702% | 0,863% | 0,879% | 0,560% | **0,77%** (média de cinco) |
| Retido / repasse | 4,32% | 3,83% | 4,23% | 4,02% | 4,11% | **~4,1%** — 8 de 9 semanas entre 3,83% e 4,46%, mas **perguntar sempre** |
| Não liquidados / itens | 66,36% | 80,42% | 65,25% | 76,51% | — | **71%** (média de cinco, com os 65,32% de 14/11) |

> **A MÉDIA ABSORVE O PONTO NOVO; O ESTIMADOR NÃO MUDA.** Reajustar a régua a
> cada semana foi o erro de 21/10 — mas aquilo era **trocar de estimador**
> (média → mediana → média) atrás de um padrão que não existe. Somar uma
> medição nova à mesma média é outra coisa, e mexe pouco: de 1,0123 para
> 1,0119 são ~R$ 150 num repasse de R$ 372 mil. **O que não se faz é mudar a
> forma de calcular.**

> **O RETIDO PAROU DE SER IMPREVISÍVEL.** As três últimas semanas ficaram em
> 3,83% a 4,32% do repasse — bem longe dos 1,88% de 07–13/09. Continua sendo
> pergunta de toda semana (só o portal tem o número), mas quando ela não tiver,
> **~4,1% do repasse** é uma estimativa defensável em vez de um chute. Em
> 12–18/10 ela chutou R$ 18 mil e veio R$ 17.997,73.

> **O quadro da API e o do Portal não dizem a mesma coisa.** A API mostra
> `Repasse total R$ 424.901,97` com a nota *"antes da antecipação · no Portal:
> R$ 421.917,83"*, e a diferença entre os dois é exatamente a antecipação
> (R$ 2.984,14). Ou seja: **o número do Portal nesta semana já está líquido de
> antecipação**, ao contrário do print de 21–27/09, onde o repasse do Portal
> era o bruto. Ao receber um número solto, conferir se `repasse − retido`
> bate com a base bruta antes de montar a cadeia.

**MEDIDO DIRETO EM 30/09: os não liquidados valem 66,4% dos itens.** Ela mandou
o relatório da MESMA semana (21–27/09) puxado na quarta, com tudo liquidado, e
isso matou o chute:

| | |
|---|---:|
| Domingo 27/09 na segunda | R$ 40.667,70 (1.119 pedidos) |
| Domingo 27/09 na quarta | R$ 59.898,35 (1.672 pedidos) |
| **Os 553 pedidos valiam** | **R$ 19.230,65** |
| sobre itens de R$ 28.977,17 | **66,36%** |

Eu tinha estimado 81,3% (R$ 23.558,44) e **errei 22,5% para cima**. A razão
certa é ~66%, um pouco acima da razão dos liquidados (~63%), não 80%.

**E sobra um resíduo que o relatório não explica.** Refazendo as duas semanas
com 66,36%, o repasse ainda fica **1,5% acima** do relatório fechado
(R$ 7.443,96 e R$ 5.237,29). Não é o domingo — é outra coisa, ainda sem nome.

> **Pedir o relatório de pedidos de novo na quarta.** É de graça, fecha a
> semana com número real e é o que permite medir o resíduo em vez de estimar.

| Semana | Liquidados | Repasse | Falta | Itens não liquidados | Razão |
|---|---:|---:|---:|---:|---:|
| 07–13/09 | 397.039,13 | 432.242,52 | 35.203,39 | 41.828,53 | 84,2% |
| 14–20/09 | 411.017,76 | 445.150,58 | 34.132,82 | 43.540,43 | 78,4% |

Então a conta da prévia passa a ser:

```
repasse estimado = (liquidados + itens não liquidados × 66,4%) × 1,0147
repasse líquido  = repasse × (1 − 0,853%)
previsão         = repasse líquido − retido − parcela do empréstimo
```

**Estimar os não liquidados é obrigatório**, e ela confirmou em 28/09: o
relatório só fecha na quarta e a prévia tem de sair na segunda.

> **Nas próximas semanas, pedir o print dessa tela.** É o único lugar onde
> aparecem o retido e a antecipação real. Sem o retido a previsão sai
> **incompleta e para cima** — avisar no chat quando ele faltar.

> **O `EMPRÉSTIMO IFOOD` do portal estava R$ 0,00 nas duas semanas medidas**,
> mesmo com a parcela 18/22 existindo. Conferir em 30/09 se os R$ 40.758,73
> aparecem nesse quadro ou em outro lugar.

#### A semana 05–11/10: puxada na TERÇA, veio fechada

A segunda 12/10 foi feriado e a prévia não saiu; o relatório foi puxado na
**terça 13/10**. Resultado: **12.884 pedidos válidos e UM só sem liquidar**
(R$ 31,90 de itens). Ou seja, **a parcela mais frágil da prévia — estimar os não
liquidados — praticamente desapareceu**.

| | |
|---|---:|
| Faturamento (itens, sem cancelados) | R$ 647.364,96 |
| Líquido do relatório | R$ 404.445,23 |
| Repasse estimado (×1,0146) | R$ 410.350,13 |
| − Antecipação (0,78%) | −R$ 3.200,73 |
| **= Antes do retido** | **R$ 407.149,40** |

> **UMA AMOSTRA SÓ.** É a primeira puxada de terça. Se a próxima também vier
> fechada, **vale mudar a rotina e puxar sempre na terça** em vez de segunda — a
> prévia atrasa um dia mas deixa de depender do chute de 66% a 80%. Conferir na
> semana 12–18/10.

#### A semana 12–18/10: a terceira medição dos não liquidados

Puxada na **segunda 19/10** (com domingo incompleto) e **de novo na quarta
21/10**, já fechada. É o terceiro par e mata a dúvida da régua:

| | Segunda 19/10 | Quarta 21/10 |
|---|---:|---:|
| Pedidos válidos | 12.879 | 12.877 |
| Líquido | R$ 383.766,38 | **R$ 418.908,72** |
| Itens | R$ 664.213,58 | R$ 664.044,00 |
| Sem liquidar | 912 (itens R$ 53.853,92) | **nenhum** |

| | |
|---|---:|
| Os 912 pedidos do domingo 18/10 valiam | **R$ 35.142,34** |
| sobre itens de R$ 53.853,92 | **65,25%** |

Na prévia eu usei a média de 73% e estimei R$ 39.313,36 — **R$ 4.171,02 a
mais**, o que fez o texto de 21/10 sair R$ 4.198,91 alto (1,0%). Com três
medições (66,36% · 80,42% · 65,25%), a régua passou a ser a **mediana, 66%**.

A cadeia desta semana, com o relatório fechado:

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 418.908,72 | 12.877 pedidos, nada zerado |
| Repasse estimado (×1,0146) | R$ 425.024,79 | |
| − Antecipação (0,78%) | −R$ 3.315,19 | |
| **= Antes do retido** | **R$ 421.709,59** | o que foi para o total da quarta |
| − Retido (estimativa dela) | −R$ 18.000,00 | **o real ainda não veio** |
| = Previsão de recebimento | R$ 403.709,59 | |

**E o extrato financeiro fechou tudo no mesmo dia** (ela mandou em 21/10 o
`financeiro-2026-10-12-a-2026-10-18.xlsx` e o quadro da API). O acerto:

| | Previsto no texto | Real | |
|---|---:|---:|---:|
| Repasse no total | R$ 421.709,59 | R$ 421.658,58 | **−R$ 51,01** |
| Previsão de recebimento | R$ 403.709,59 | R$ 402.536,45 | **+0,29%** |

O retido que ela chutou em R$ 18 mil veio **R$ 17.997,73** — R$ 2,27 de erro.

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 418.908,72 | |
| Repasse total | R$ 425.328,75 | **×1,01533**; no Portal R$ 424.204,35 |
| − Retido | −R$ 17.997,73 | Santander R$ 15.112,39 + Safra R$ 2.885,34 |
| = Base bruta a receber | R$ 407.331,02 | |
| − Taxa de antecipação (débito) | −R$ 6.818,94 | R$ 3.670,17 automática + R$ 3.148,77 nos lançamentos |
| + Desconto por exclusividade | +R$ 2.024,37 | o iFood devolve parte da taxa |
| **= Valor líquido a receber** | **R$ 402.536,45** | R$ 217.390,07 já caiu, R$ 185.146,38 a receber |

> **A ANTECIPAÇÃO TEM DUAS METADES, e só uma conta para a régua.** Os
> R$ 3.148,77 dos lançamentos são o `ANTICIPATION_FEE` da aba `Composição`, que
> **entra no repasse** — já estão descontados dentro dos R$ 425.328,75. Só a
> **antecipação automática** (R$ 3.670,17) é debitada à parte, e ela vale
> **0,863% do repasse** — exatamente os 0,865% medidos em 21–27/09. Usar os
> 1,603% do total seria contar o mesmo desconto duas vezes.

> **O REPASSE CAI PICADO, em mais de uma data.** Nesta semana R$ 217.390,07 já
> tinham caído e R$ 185.146,38 ainda viriam. A linha da quarta no texto trata
> como se tudo caísse no dia — é por isso que o recebido do dia pode vir bem
> abaixo da previsão sem nada estar errado. As colunas `Pago deste repasse` e
> `A receber deste repasse` da aba `Por loja` mostram a quebra.

#### Como ler o `financeiro-aaaa-mm-dd-a-aaaa-mm-dd.xlsx`

Três abas, `openpyxl` + `reset_dimensions()`:

| Aba | O que tem |
|---|---|
| `Por loja` | uma linha por loja (54) **mais uma linha `TOTAL (54 loja(s) somada(s))`** com `Conta iFood Pago` vazia |
| `Retido por banco` | retido por loja **mais duas linhas `TOTAL DA REDE`**, uma por banco |
| `Composição` | os lançamentos do repasse por loja, com a coluna `Entra no repasse` (sim/não) |

> **ARMADILHA: as duas primeiras abas trazem a linha de total junto com o
> detalhe.** Somar tudo dá exatamente o **dobro** — foi o que aconteceu na
> primeira leitura (repasse de R$ 848.408,70 em vez de R$ 424.204,35). Filtrar
> `Conta iFood Pago` vazia na `Por loja` e `TOTAL DA REDE` na `Retido por banco`.

Colunas da `Por loja` que importam: `Repasse` · `Retido` ·
`Taxa de antecipação (débito)` · `Desconto por exclusividade (crédito)` ·
`Líquido do repasse` · `Apurado no período` · `Pago deste repasse` ·
`A receber deste repasse`.

Na `Composição`, o `STORE_SUBSIDY` (−R$ 91.345,17 nesta semana) vem marcado
**`não` entra no repasse** — é o incentivo que a loja banca, igual ao
`INCENTIVO PROMOCIONAL DA LOJA` do relatório de pedidos.

> **Não houve parcela do empréstimo em 12–18/10** — nada no extrato financeiro
> nem no quadro da API. O `Valor líquido a receber` de R$ 402.536,45 é o que
> sobra de fato.

> **Puxar na quarta funcionou de novo.** Três semanas seguidas em que o
> relatório de quarta veio 100% liquidado. Manter o pedido fixo: prévia na
> segunda com a régua de 72%, e **sempre** o repuxe de quarta para fechar com
> número real.

#### A semana 19–25/10: quarta medição, e a régua volta para a média

Puxada na segunda 26/10 (361 pedidos de domingo sem liquidar, R$ 20.778,10 de
itens) e de novo na quarta 28/10, fechada: **11.961 pedidos, nenhum zerado**.

| | |
|---|---:|
| Líquido na segunda | R$ 378.686,41 |
| Líquido na quarta | **R$ 394.584,74** |
| Os 361 pedidos valiam | **R$ 15.898,33** |
| sobre itens de R$ 20.778,10 | **76,51%** |

Com 66% estimei R$ 13.713,55 — **R$ 2.184,78 a menos**. Foi o único erro da
prévia: aplicada ao repasse, ela saiu R$ 2.217,11 baixa.

| | Prévia de segunda | Com o fechado |
|---|---:|---:|
| Repasse | R$ 398.207,48 | **R$ 400.424,59** |
| − Retido (estimado, 4,1%) | −R$ 16.326,51 | −R$ 16.417,41 |
| = Entra na conta (vai no total) | R$ 381.880,97 | **R$ 384.007,18** |
| − Antecipação (0,81%) | −R$ 3.225,48 | −R$ 3.243,44 |
| = Líquido de recebimento | R$ 378.655,49 | **R$ 380.763,74** |

**E o quadro da API fechou a semana no mesmo dia.** Aqui a previsão saiu
**alta**, ao contrário da semana anterior:

| | Mandei | Real | |
|---|---:|---:|---:|
| Repasse | R$ 400.424,59 | **R$ 396.367,98** | −R$ 4.056,61 |
| Líquido de recebimento | R$ 380.763,74 | **R$ 376.064,61** | −R$ 4.699,13 (−1,23%) |

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 394.584,74 | |
| Repasse total | R$ 396.367,98 | **×1,00452**; no Portal R$ 395.484,58 |
| − Retido | −R$ 15.937,82 | **4,02%**; R$ 13.550,47 Santander + R$ 2.387,35 **sem informado** |
| = Base bruta a receber | R$ 380.430,16 | |
| − Taxa de antecipação (débito) | −R$ 6.389,92 | R$ 3.482,15 automática (**0,879%**) + R$ 2.907,77 nos lançamentos |
| + Desconto por exclusividade | +R$ 2.024,37 | |
| **= Valor líquido a receber** | **R$ 376.064,61** | R$ 152.340,01 já caiu, R$ 223.724,60 a receber |

> **O FATOR RELATÓRIO→REPASSE TAMBÉM É RUÍDO.** Quatro medições: 1,01347 ·
> 1,01573 · 1,01533 · **1,00452**. As três primeiras ficaram coladas em ~1,015
> e a quarta despencou para 1,0045 — e foi daí que veio praticamente todo o
> erro de R$ 4.056,61 desta semana (o retido e a antecipação quase se
> anularam, +R$ 479,59 e −R$ 238,71).
>
> Mesma lição da régua dos não liquidados: **três pontos juntos não são padrão**.
> Usar a **média das quatro, 1,0123**, e não reajustar a cada semana.

> **Duas coisas novas neste quadro, para perguntar no portal:**
> 1. O retido ganhou uma linha **`sem informado`** de R$ 2.387,35 — antes era
>    sempre Santander + Safra.
> 2. O **desconto por exclusividade veio R$ 2.024,37, idêntico ao da semana
>    anterior** até os centavos. Num número que depende do volume antecipado,
>    duas semanas iguais é estranho: pode ser valor fixo ou campo travado.

#### A semana 26/10–01/11: a melhor previsão até agora

Segunda 02/11 foi Finados, então o relatório foi puxado na **terça 03/11** e
veio praticamente fechado: 11.622 pedidos válidos e **7 sem liquidar**
(R$ 268,84 de itens, ou R$ 193,56 de estimativa). O quadro da API chegou na
quarta 04/11, no mesmo dia do repasse.

| | Mandei | Real | |
|---|---:|---:|---:|
| Repasse | R$ 372.614,58 | **R$ 371.891,64** | −R$ 722,94 (−0,19%) |
| Retido (estimei 4,1%) | R$ 15.277,20 | **R$ 15.271,31** | **−R$ 5,89** |
| Entra na conta (o total do dia) | R$ 357.337,38 | **R$ 356.620,33** | −R$ 717,05 (−0,20%) |
| Líquido de recebimento | R$ 326.979,84 | **R$ 326.249,63** | −R$ 730,21 (−0,22%) |

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 368.087,10 | 11.622 pedidos, 7 zerados |
| Repasse total | R$ 371.891,64 | **×1,01034**; no Portal R$ 370.944,26 |
| − Retido | −R$ 15.271,31 | **4,11%**; R$ 12.852,65 Santander + R$ 2.418,66 Safra |
| = Base bruta a receber | R$ 356.620,33 | |
| − Taxa de antecipação (débito) | −R$ 5.055,71 | R$ 2.083,96 automática (**0,560%**) + R$ 2.971,75 nos lançamentos |
| + Desconto por exclusividade | +R$ 2.024,37 | |
| **= Valor líquido a receber** | **R$ 353.588,99** | R$ 102.850,05 já caiu, R$ 250.738,94 a receber |
| − Parcela de 10/2026 do empréstimo | −R$ 27.339,36 | 0003-70 R$ 8.469,59 + 0005-32 R$ 18.869,77 |
| **= o que sobra de fato** | **R$ 326.249,63** | |

**O retido de 4,1% acertou por R$ 5,89.** Foi a quinta semana seguida entre
3,83% e 4,32%, e a segunda vez que a estimativa bate quase na unha (em
12–18/10 ela chutou R$ 18 mil e veio R$ 17.997,73). Continua sendo pergunta de
toda quarta — ela confirmou em 03/11 que *"o retido é estimado, só temos na
quarta"* — mas os 4,1% deixaram de ser chute.

> **A ANTECIPAÇÃO AUTOMÁTICA DESPENCOU: 0,560%.** As quatro anteriores ficaram
> entre 0,702% e 0,879%. É a mesma história do fator relatório→repasse: o
> número oscila e a média é o que se usa. Como ela entra depois do total do
> dia, errar nela não mexe na linha que vai para a diretoria — mexe só no
> `Líquido de recebimento`, e aqui valeu R$ 934,22.

> **O DESCONTO POR EXCLUSIVIDADE VEIO R$ 2.024,37 PELA TERCEIRA SEMANA
> SEGUIDA.** 12–18/10, 19–25/10 e 26/10–01/11, idêntico até os centavos, em
> semanas com volume antecipado bem diferente. Já não dá para chamar de
> coincidência: ou é **valor fixo de contrato**, ou é campo travado no quadro.
> **Perguntar no portal.**

#### A semana 02–08/11: o RETIDO DE 4,1% FALHOU

O quadro da API chegou na quarta 11/11, no dia do repasse. A previsão do dia
acertou — mas por **dois erros grandes que se anularam**:

| | Mandei | Real | |
|---|---:|---:|---:|
| Repasse | R$ 462.333,69 | **R$ 458.878,75** | −R$ 3.454,94 (−0,75%) |
| **Retido (estimei 4,1%)** | R$ 18.955,68 | **R$ 11.821,52** | **−R$ 7.134,16 (−37,6%)** |
| Entra na conta | R$ 443.378,01 | **R$ 447.057,23** | +R$ 3.679,22 (+0,82%) |
| Líquido de recebimento | R$ 439.818,04 | **R$ 441.796,59** | +R$ 1.978,55 (+0,45%) |

| | | |
|---|---:|---|
| Repasse total | R$ 458.878,75 | antes da antecipação; no Portal R$ 457.283,35 |
| − Retido | −R$ 11.821,52 | **2,58%**; R$ 8.763,53 Santander + R$ 3.057,99 Safra |
| = Base bruta a receber | R$ 447.057,23 | |
| − Taxa de antecipação (débito) | −R$ 7.285,01 | R$ 3.665,24 automática (**0,799%**) + R$ 3.619,77 nos lançamentos |
| + Desconto por exclusividade | +R$ 2.024,37 | |
| **= Valor líquido a receber** | **R$ 441.796,59** | R$ 192.497,50 já caiu, R$ 249.299,09 a receber |

> **O RETIDO VOLTOU A SER IMPREVISÍVEL — desfazer o que eu escrevi em 04/11.**
> As cinco semanas anteriores ficaram entre 3,83% e 4,32% e eu registrei que
> *"o retido parou de ser imprevisível"*. **Esta veio 2,58%**, e os 4,1%
> erraram R$ 7.134,16. A série agora é 1,88% · 4,46% · 4,32% · 3,83% · 4,23% ·
> 4,02% · 4,11% · **2,58%** — duas pontas fora da faixa em oito semanas.
>
> Os 4,1% continuam sendo o melhor chute quando ela não tiver o número, mas
> **voltam a ser chute**: na quarta, **pedir o quadro antes de mandar o texto**,
> e quando ele não vier, dizer no chat que a linha do iFood pode mexer ±R$ 7 mil.

> **O DESCONTO POR EXCLUSIVIDADE VEIO R$ 2.024,37 PELA QUARTA SEMANA SEGUIDA.**
> 12–18/10, 19–25/10, 26/10–01/11 e 02–08/11, idêntico até os centavos. Não é
> mais suspeita: é **valor fixo**. Pode entrar na régua como constante.

> **O FATOR RELATÓRIO→REPASSE NÃO FOI MEDIDO nesta semana**, porque o relatório
> de pedidos **não foi repuxado** — ele ainda tinha 866 pedidos de domingo sem
> liquidar, estimados a 72%. O repasse veio 0,75% abaixo do que a cadeia deu, e
> esse erro mistura as duas réguas (72% e 1,0119) sem separar uma da outra.
> *Se* o fator fosse 1,0119, os não liquidados teriam valido 65,14% — dentro
> da faixa medida e colado no piso. **Não registrar isso como medição**: só o
> repuxe de quarta separa os dois.

#### Teste de completude do relatório de pedidos (Cloudfy × iFood)

Para saber se o último dia veio inteiro, **comparar dia a dia de calendário** o
`PAGAMENTO ONLINE` do Cloudfy com `VALOR DOS ITENS − INCENTIVO DA LOJA` do iFood.
Em 05–11/10:

| Dia | iFood (itens − incentivo) | Cloudfy | Cloudfy/iFood |
|---|---:|---:|---:|
| sex 09/10 | R$ 96.682,54 | R$ 98.086,01 | 101,45% |
| sáb 10/10 | R$ 91.300,80 | R$ 90.976,78 | 99,65% |
| dom 11/10 | R$ 74.071,01 | R$ 71.260,01 | 96,20% |
| **soma** | **R$ 262.054,35** | **R$ 260.322,80** | **99,34%** |

A soma a 99,34% diz que **não falta pedido**. Domingo sozinho a 96,20% é só o
corte das 02h espalhando volume entre os dias.

> **ARMADILHA: o deslocamento de 2h NÃO vale no último dia da janela.** Agrupar
> por `DATA E HORA − 2h` reduz o erro no meio da semana, mas no último dia o
> balde perde as primeiras duas horas e **não recebe nada do dia seguinte**,
> porque o dia seguinte está fora do relatório. Com o deslocamento, o domingo
> 11/10 aparecia com 106,10% e parecia faltar R$ 4,8 mil de pedido — **falso
> alarme**. Para o teste de completude, usar o **dia de calendário puro**.

#### A semana 09–15/11: o relatório veio SEM O DOMINGO

Primeira terça da rotina nova, e o arquivo chegou **truncado**: o nome diz
`2026-11-09-2026-11-15`, mas **não há uma linha sequer de domingo 15/11**. O
último dia presente é sábado 14/11 — e com 866 pedidos sem liquidar, que é o
padrão do último dia da janela, só que um dia antes do esperado.

**Quem pegou foi o teste de completude contra o Cloudfy**, que até então só
tinha servido para confirmar que não faltava nada:

| Dia | iFood (itens − incentivo) | Cloudfy | Cloudfy/iFood |
|---|---:|---:|---:|
| seg 09/11 | 71.931,70 | 70.832,44 | 98,47% |
| ter 10/11 | 63.594,63 | 63.018,73 | 99,09% |
| qua 11/11 | 66.393,63 | 64.901,88 | 97,75% |
| qui 12/11 | 59.188,99 | 56.954,25 | 96,22% |
| sex 13/11 | 93.251,99 | 96.836,17 | 103,84% |
| sáb 14/11 | 105.434,80 | 106.007,94 | 100,54% |
| **dom 15/11** | **—** | **68.809,92** | **sem pedido nenhum** |
| soma 09–14 | 459.795,74 | 458.551,41 | **99,73%** |

Os seis dias presentes batem em 99,73%. O domingo simplesmente **não está no
arquivo**, e o Cloudfy mostra R$ 68.809,92 vendidos nele.

> **RODAR O TESTE DE COMPLETUDE EM TODA PRÉVIA, não só quando desconfiar.**
> Ele custa três linhas e foi o que impediu uma prévia R$ 50 mil baixa. Sem
> ele, o arquivo passaria como "semana fechada, só 866 zerados do último dia" —
> que é exatamente a cara que ele tem.

> **A CAUSA ERA O PORTAL, e o re-puxe NÃO conserta.** Pedi o arquivo de novo e
> ele voltou **idêntico** — 10.596 válidos, R$ 538.754,34 de itens,
> R$ 301.482,38 de líquido, os mesmos 866 zerados de sábado e nenhuma linha de
> domingo. Em seguida ela mandou o print do próprio portal:
> *"Estamos com instabilidade no Portal · Algumas funcionalidades podem ficar
> lentas ou indisponíveis no momento"*.
>
> Ou seja: **quando o export vier truncado, conferir se o portal está avisando
> instabilidade antes de pedir o arquivo de novo** — repuxar o mesmo dia não
> traz o que o portal não está gerando. O caminho é esperar, ou pedir a janela
> **um dia maior** (até 16/11, no caso), já que o que falta é sempre o último
> dia da janela.

**Para estimar um dia inteiro que falta, a razão é outra.** O 72% é
`líquido ÷ itens` e serve para pedidos não liquidados, onde os itens são
conhecidos. Quando o dia inteiro some, o que existe é o `PAGAMENTO ONLINE` do
Cloudfy, que espelha **itens − incentivo** — então a razão certa é
`líquido ÷ (itens − incentivo)`, medida nos dias fechados da própria semana:
**0,7227** em 09–13/11 (contra 0,6170 de `líquido ÷ itens`).

| | |
|---|---:|
| Liquidados no arquivo | R$ 301.482,38 |
| + 866 zerados de sábado, a 72% | R$ 37.479,77 |
| + **domingo 15/11 inteiro** (68.809,92 × 0,7227) | **R$ 49.731,51** |
| = líquido fechado estimado | R$ 388.693,67 |
| repasse (×1,0119) | R$ 393.319,12 |
| − retido (~4,1%) | −R$ 16.126,08 |
| = entra na conta | R$ 377.193,04 |
| − antecipação (~0,77%) | −R$ 3.028,56 |
| **= previsão de recebimento** | **R$ 374.164,48** |

A razão do domingo é **estimativa nova e não validada** — movê-la de 0,70 a
0,75 mexe R$ 3,5 mil no repasse. **Com um dia inteiro faltando, o certo é
pedir o repuxe**, não publicar o número: a prévia ficou no chat e **fora do
texto do WhatsApp**, e o número real sai na quarta com o quadro do portal.

#### O repuxe de quarta 18/11 fechou — e mediu as duas réguas

O portal normalizou e o arquivo veio inteiro: **12.181 pedidos válidos, nenhum
zerado**, domingo 15/11 presente, líquido **R$ 392.181,19**. O teste de
completude contra o Cloudfy deu **98,56%** na soma — não falta pedido.

| | Estimei na terça | Real na quarta | |
|---|---:|---:|---:|
| Domingo 15/11 inteiro | 49.728,93 | **56.694,78** | −6.965,85 |
| 866 zerados de sábado | 37.479,77 | **34.004,03** | +3.475,74 |

**Os dois erros foram em sentidos opostos e quase se anularam**, e por isso as
duas prévias de terça ficaram coladas no número fechado: a do relatório
(R$ 374.164,48) a **0,9%** e a do Cloudfy (R$ 376.553,59) a **0,26%**.

> **QUINTA MEDIÇÃO DOS NÃO LIQUIDADOS: 65,32%.** A série é 66,36% · 80,42% ·
> 65,25% · 76,51% · **65,32%**, e a média de cinco passa de 72% para **71%**.
> Vale a mesma regra de sempre: **a média absorve o ponto, o estimador não
> muda**. De 72% para 71% são ~R$ 500 num repasse de R$ 390 mil.

> **A RAZÃO DO DIA INTEIRO QUE FALTA ERA 0,7533, não 0,7227 — e agora dá para
> ver por quê.** O dia que some é sempre o **último da janela**, e é justamente
> nele que o Cloudfy fica curto por causa do corte das 02h: domingo 15/11 deu
> **91,42%** do iFood, contra 96% a 104% dos outros seis dias.
>
> Ou seja: **estimar um dia inteiro pelo Cloudfy sai sistematicamente baixo**,
> porque a base já vem incompleta. Não é a razão que está errada — é o
> denominador. Quem precisar refazer isso, corrigir o Cloudfy do último dia
> para cima antes de aplicar a razão, ou aceitar que o número é piso.
> **Melhor ainda: pedir o repuxe**, que foi o que resolveu aqui.

#### A semana 09–15/11 fechou — e a primeira leitura foi de OUTRO quadro

O quadro chegou na quinta 19/11. **Vieram dois prints, e o primeiro era de
outra semana** — ela avisou logo depois: *"mandei errado"*. Os números abaixo
são do quadro certo, o que traz na lateral `qua 18/11/2026 · semana 09/11 – 15/11`.

| | Mandei (18/11) | Real | |
|---|---:|---:|---:|
| Repasse (apurado) | R$ 396.848,15 | **R$ 392.959,38** | −R$ 3.888,77 (−0,98%) |
| Retido (estimei 4,1%) | R$ 16.270,77 | **R$ 17.320,62** | +R$ 1.049,85 (+6,45%) |
| Entra na conta | R$ 380.577,37 | **R$ 376.028,21** | −R$ 4.549,16 (−1,20%) |
| Líquido de recebimento | R$ 377.521,65 | **R$ 373.619,10** | −R$ 3.902,54 (**−1,03%**) |

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 392.181,19 | repuxado na quarta, 12.181 pedidos, nada zerado |
| Repasse | R$ 393.348,83 | o que **cai na conta**; apurado na semana R$ 392.959,38 |
| − Retido | −R$ 17.320,62 | **4,408%**; R$ 14.439,65 Santander + R$ 2.880,97 Safra |
| = Base bruta a receber | R$ 376.028,21 | |
| Caiu na conta | R$ 376.028,21 | **fechou exatamente** com a base bruta |
| − Antecipação (já líquida da exclusividade) | −R$ 2.409,11 | **0,613% do repasse** |
| **= Valor disponível para uso** | **R$ 373.619,10** | sem empréstimo, sem subsídio, sem bloqueio |

**O retido de 4,1% errou +6,45%** (veio 4,408%). A série fica 1,88% · 4,46% ·
4,32% · 3,83% · 4,23% · 4,02% · 4,11% · 2,58% · **4,41%** — oito de nove entre
3,83% e 4,46%, com o 2,58% de 02–08/11 como único ponto fora. Os 4,1% seguem
valendo como chute, e a faixa prática é **±R$ 1 mil num repasse de R$ 390 mil**
quando o retido se comporta.

**O fator relatório→repasse teve a sexta medição: 1,00198**, o mais baixo da
série (1,01347 · 1,01573 · 1,01533 · 1,00452 · 1,01034 · **1,00198**). A média
de seis cai de 1,0119 para **1,0102**. A média absorve o ponto, o estimador
não muda — mas repare que **os três últimos pontos ficaram todos abaixo de
1,011**, então vale olhar se isso vira tendência em vez de ruído.

> **AS DUAS PRÉVIAS DE 17/11, conferidas contra o número certo:** a que saiu do
> **relatório truncado** (R$ 374.164,48) errou **−0,15%**, e a da **régua do
> Cloudfy** (R$ 376.553,59) errou **−0,78%**. As duas boas, mas ao contrário do
> que eu disse antes de ver o quadro certo: quem acertou mais foi a do
> relatório, não a do Cloudfy.

> **A RÉGUA DE EMERGÊNCIA, com cinco semanas:** repasse ÷ Cloudfy desta semana
> **0,7451** (média de cinco: **0,7489**), líquido ÷ Cloudfy **0,7085** (média
> **0,7129**). A amplitude continua em ~0,024, ou uns ±R$ 6 mil num repasse de
> R$ 390 mil — **cheque de sanidade, não substituto do relatório fechado**.

> **ARMADILHA NOVA: o quadro do portal NÃO DIZ a semana no recorte que ela
> manda.** O print do painel só mostra o período na **lateral**; o bloco dos
> cinco números não tem rótulo nenhum. Em 19/11 chegou primeiro um quadro de
> outra semana (repasse R$ 395.421,42, retido R$ 16.399,96, com empréstimo de
> R$ 13.419,37, subsídio de R$ 1.207,33 e uma linha de **bloqueio judicial**
> de R$ 1.300,48) e eu registrei como se fosse esta — inclusive levantei no
> chat uma pergunta sobre o empréstimo ter caído fora do calendário, que não
> existia.
>
> **Antes de medir, conferir se o print mostra a semana.** Quando não mostrar,
> **perguntar de qual semana é** — os números entre semanas vizinhas são
> parecidos demais para distinguir de cabeça (aqui a diferença no repasse foi
> de R$ 2 mil, 0,5%).

> **O `BLOQUEIO JUDICIAL` existe, mas é de outra semana.** Apareceu naquele
> primeiro quadro: *"das mesmas dívidas antigas que fazem o iFood reter nas
> contas, mas sobre dinheiro que já caiu — por isso fora da soma acima"*. Fica
> registrado porque é uma linha nova no portal, mas **não é desta semana** e
> ainda não se sabe de qual.

> **`REPASSE` e `APURADO NA SEMANA` são números diferentes.** Aqui, R$ 393.348,83
> e R$ 392.959,38 — a diferença de **R$ 389,45** é o *repasse diferido do
> China – Zona Leste*, que apura numa semana e credita 21 dias depois. O
> **repasse** é o que forma a base bruta (`repasse − retido` fecha na unha), e o
> **apurado** é o que casa com o export da API, então é ele que entra na régua.

> **A antecipação vem LÍQUIDA do desconto por exclusividade** neste quadro
> (R$ 2.409,11, 0,613% do repasse), enquanto nas semanas anteriores vinha
> aberta em `automática` + `lançamentos` com a exclusividade como crédito à
> parte. **Os dois números não são comparáveis**, então a régua de 0,77% fica
> como está. **Pedir o quadro aberto na próxima quarta** para decidir qual das
> duas leituras vale.

#### A semana 16–22/11: O RETIDO TRIPLICOU, e a antecipação mudou de lugar

Primeira semana com o **extrato financeiro e o relatório de pedidos no mesmo
dia** (terça 24/11, véspera do repasse). O relatório veio praticamente fechado:
**13.073 pedidos válidos, 231 cancelados, 5 sem liquidar** (R$ 282,88 de itens).

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 422.578,38 | itens R$ 672.816,24, incentivo da loja R$ 102.061,98 |
| Repasse total | R$ 428.332,21 | **×1,01362** sobre o relatório fechado |
| − Retido | −R$ 58.326,93 | **13,62%**, e **100% `sem banco informado`** |
| = Base bruta a receber | R$ 370.005,28 | |
| Antecipação (débito) | R$ 3.344,53 | **já dentro do repasse** — não descontar de novo |
| Desconto por exclusividade | R$ 0,00 | depois de **quatro semanas** em R$ 2.024,37 |
| **= Valor a receber** | **R$ 370.005,28** | R$ 0,00 já caiu; empréstimo só em 02/12 |

> **O RETIDO DE 13,62% É O MAIOR DA SÉRIE, POR LARGA MARGEM.** A série vira
> 1,88 · 4,46 · 4,32 · 3,83 · 4,23 · 4,02 · 4,11 · 2,58 · 4,41 · **13,62%**. Os
> 4,1% teriam dado R$ 17.561,62, ou seja **R$ 40.765,31 a menos** — numa linha
> que vai direto para o total do dia. Se o quadro não tivesse chegado, a
> previsão de 25/11 sairia R$ 41 mil alta.
>
> **E o retido não está espalhado: ele pega 8 CNPJs dos 29**, e nesses leva
> **43,68% do repasse**:
>
> | Conta | Repasse | Retido | % |
> |---|---:|---:|---:|
> | BIG FOME 0005-32 | 43.766,37 | 18.373,92 | 42,0% |
> | BIG FOME 0003-70 | 19.507,27 | 10.558,47 | 54,1% |
> | SERBASE 0004-90 | 25.816,59 | 9.713,46 | 37,6% |
> | AMGEZA 0002-00 | 13.676,32 | 6.542,32 | 47,8% |
> | BIG FOME 0008-85 | 13.941,10 | 6.282,54 | 45,1% |
> | BIG FOME 0006-13 | 8.321,55 | 3.716,34 | 44,7% |
> | SERBASE 0002-29 | 5.799,33 | 1.951,85 | 33,7% |
> | SERBASE 0003-00 | 2.694,63 | 1.188,03 | 44,1% |
> | **os outros 21 CNPJs** | **294.809,05** | **0,00** | **0%** |
>
> As oito ficam todas entre **33,7% e 54,1%**, o que **não tem cara de parcela
> fixa** — tem cara de acordo que segura uma fatia do repasse daquele CNPJ até
> quitar. **Perguntar a ela o que mudou nesses oito CNPJs**, e por que o portal
> deixou de informar o banco: até 19–25/10 o retido vinha como Santander + Safra
> com uma linha `sem informado` de R$ 2.387,35; em 09–15/11 ainda era Santander
> R$ 14.439,65 + Safra R$ 2.880,97; **agora as 16 lojas atingidas estão todas
> sem banco**.

> **A ANTECIPAÇÃO ESTÁ DENTRO DO REPASSE — e desta vez dá para PROVAR.** A aba
> `Composição` traz `ANTICIPATION_FEE −R$ 3.344,53` marcado **`sim` entra no
> repasse**, e a soma de tudo o que entra fecha **exatamente** nos
> R$ 428.332,21. Ou seja, a coluna `Taxa de antecipação (débito)` deste extrato
> é o mesmo número do lançamento, já descontado: **descontá-la outra vez contaria
> duas vezes**. É por isso que `Valor a receber = Base bruta`.
>
> Esta é a **terceira leitura** da linha da antecipação (12–18/10 aberta em
> automática + lançamentos; 09–15/11 líquida da exclusividade; agora inteira
> dentro do repasse). A régua de 0,77% foi medida na **automática**, que é a
> parte debitada à parte — e nesta semana ela **não existe**. Então a régua fica
> como está, e a conferência que vale é sempre a mesma: **se
> `repasse − retido` fecha com `a receber`, a antecipação já está dentro.**

> **A COMPOSIÇÃO DO REPASSE, para referência** (o que entra, R$ 428.332,21):
> `ORDER_PAYMENT` +583.164,60 · `DELIVERY_FEE_IFOOD` −105.409,47 ·
> `IFOOD_SUBSIDY` +97.319,27 · `DELIVERY_COMMISSION` −60.594,46 ·
> `ORDER_COMMISSION` −49.790,51 · `SERVICE_FEE` −17.101,23 ·
> `PAYMENT_TRANSACTION_FEE` −15.123,56 · `STORE_REFUND` +3.823,35 ·
> `ANTICIPATION_FEE` −3.344,53 · **`Cobrança Pacote Anúncios` −3.275,49** ·
> `CONVENIENCE_FEE` −784,79 · `TAKEOUT_COMMISSION` −521,50 · o resto abaixo de
> R$ 50. Fora do repasse: `STORE_SUBSIDY` −103.532,96 e `ORDER_PAYMENT`
> +19.612,74.
>
> A **`Cobrança Pacote Anúncios`** é linha nova (R$ 3.275,49) e **sai do
> repasse** — não é taxa de pedido, é mídia. **Perguntar se é recorrente.**

**As réguas, com o ponto novo:**

| Fator | Série | Média |
|---|---|---:|
| Relatório fechado → repasse | 1,01347 · 1,01573 · 1,01533 · 1,00452 · 1,01034 · 1,00198 · **1,01362** | **1,0107** (era 1,0102) |
| Retido / repasse | … 4,41% · **13,62%** | **4,1% só serve quando o retido se comporta** |
| Repasse / Cloudfy | 0,7650 · 0,7463 · 0,7408 · 0,7475 · 0,7451 · **0,7452** | **0,7483** |
| Líquido / Cloudfy | 0,7240 · 0,7081 · 0,7044 · 0,7197 · 0,7085 · **0,6437** | — **não usar esta semana** |

> **A RÉGUA DO LÍQUIDO QUEBROU, e a do repasse não.** `repasse / Cloudfy` deu
> 0,7452, colado na média (0,50% de erro — o Cloudfy desta semana precisou de
> estimativa para a BIGG'S 07 de 18/11 em diante). Mas `líquido / Cloudfy` deu
> **0,6437** contra 0,7129 de média, porque a régua do líquido **embute o retido
> na média** e o retido triplicou. Lição: **a régua de emergência serve para o
> repasse; para o líquido ela só vale enquanto o retido estiver no normal.**

> **E ELA PROVOU QUE O DADO ESTÁ ERRADO: a repuxada trouxe OUTRO NÚMERO.**
> *"eu puxei de novo e a api trouxe 72k. impossivel, nao ta certo entendeu. O
> export q eu te dei é da fonte da api, entao o dado ta errado"*. A mesma
> semana, já fechada, devolveu **R$ 58.326,93 numa puxada e ~R$ 72 mil na
> outra** — e o retido de uma semana fechada é um número só. Não é preferência
> dela, é a fonte se contradizendo.
>
> **E isso derruba o argumento que eu usei.** Eu disse que *"o extrato
> corrobora o quadro, loja a loja"* como se fossem duas confirmações — **são a
> mesma fonte**, o quadro e o xlsx saem os dois da API. Concordarem não prova
> nada; a repuxada mostra que nem com ela mesma a fonte concorda.
>
> **A LIÇÃO: duas fontes só confirmam quando são INDEPENDENTES.** Antes de
> defender um número, perguntar de onde vem cada confirmação. Aqui, o
> **repasse** sobrevive porque o relatório de pedidos e a régua do Cloudfy
> **não vêm da API**; o **retido** não tem nenhuma checagem de fora.
>
> **Quando um número do portal parecer absurdo, PEDIR A REPUXADA** — ela custa
> dois cliques e separa "número estranho" de "dado errado", que é exatamente o
> que nenhum cruzamento de arquivo consegue fazer. É o mesmo movimento do
> 19/11, quando pedir o dia isolado da BIGG'S 07 desmontou um falso alarme meu;
> aqui ele confirmou um alarme verdadeiro dela.

> **DECISÃO DELA, 24/11: O RETIDO SAI PELA MÉDIA DO MÊS ANTERIOR.** *"esse
> retido ta muito alto, a api nao deve ta certa.. considera a media da mesma
> semana no mes anterior"*. Eu apontei que o extrato corrobora o quadro loja a
> loja e que `repasse − retido` fecha na unha com o `a receber`, mas quem apura
> é ela. Então o texto de 24/11 saiu com **4,05% do repasse, R$ 17.332,85**, e
> `Previsão de recebimento` de **R$ 410.999,36** em vez de R$ 370.005,28 —
> **R$ 40.994,08 de diferença**, com nota de rodapé dizendo que o portal mostra
> R$ 58.326,93 e que o número está em conferência.
>
> A régua é a média das semanas de outubro, que é o mês cheio mais recente:
> 3,8275% · 4,2315% · 4,0210% · 4,1064% → **4,0466%**. A semana espelho sozinha
> (19–25/10) daria 4,0210%, ou R$ 17.223,09 — **R$ 110 de diferença**, então
> entre "a média" e "a mesma semana" não muda nada na prática.
>
> **A regra que fica: retido muito fora da faixa medida vira estimativa pela
> média do mês anterior, com nota de rodapé dizendo o que o portal mostra e
> quanto a linha mexe se ele se confirmar.** O número do portal **não** se perde
> — ele fica aqui e no chat, e o fechamento de quarta decide quem estava certo.

> **A PERGUNTA CERTA DELA, 24/11: *"o relatório de pedidos 'bate' com o export
> da api?"*** — e a resposta mostra por que o retido é o único ponto cego.
>
> | O que | Confere? |
> |---|---|
> | Repasse ÷ líquido do relatório de pedidos | **1,01362**, dentro da série (1,00198 a 1,01573) |
> | Repasse pela régua do Cloudfy | R$ 430.485,15, **0,50%** |
> | `INCENTIVO DA LOJA` × `STORE_SUBSIDY` | R$ 102.061,98 × R$ 103.532,96, **+1,44%** |
> | **Retido** | **nada confere** |
>
> O relatório de pedidos e a régua do Cloudfy medem o **repasse**, que acontece
> *antes* do retido; o retido é aplicado depois e só existe no portal e no
> extrato — que são a mesma fonte. **Três caminhos independentes confirmam o
> repasse e nenhum alcança o retido**, então um retido errado só se pega no
> fechamento, nunca cruzando arquivo. Quando ele sair da faixa, é isso que se
> diz no chat, em vez de defender o número do portal.

> **O `Apurado no período` ficou R$ 72.350,83 abaixo do repasse** (R$ 355.981,38
> contra R$ 428.332,21), contra R$ 389,45 de diferença em 09–15/11.

#### E O SEGUNDO EXPORT RESOLVEU: era a ZOOP, o iFood Pago

Ela mandou em 25/11 o `financeiro-2026-11-16-a-2026-11-22_1.xlsx`, a mesma
semana exportada de novo, com uma instrução: *"nao considera a retenção de
'ifood pago'"*. Desta vez **os bancos vêm nomeados**, e o retido cheio é o
R$ 72.350,83 da repuxada dela:

| Instituição | Retido | % do repasse | Lojas |
|---|---:|---:|---:|
| **ZOOP TECNOLOGIA E MEIOS DE PAGAMENTO S.A.** | **R$ 54.221,48** | **12,66%** | 17 |
| BANCO SANTANDER (BRASIL) S.A. | R$ 16.111,21 | 3,76% | 19 |
| BANCO SAFRA S.A. | R$ 2.018,14 | 0,47% | 5 |
| **Total** | **R$ 72.350,83** | **16,89%** | |

**Tirando a ZOOP, Santander + Safra dão 4,23% — colado na mediana das nove
semanas.** Ou seja, **o retido de banco nunca saiu da faixa**: o que apareceu
foi uma linha nova por cima. Desfaz a leitura de *"o retido triplicou"* e o
desenho dos 8 CNPJs com 43,68%, que era a ZOOP concentrada neles.

A cadeia, com a regra dela:

| | | |
|---|---:|---|
| Repasse | R$ 428.332,21 | |
| − Retido Santander + Safra | −R$ 18.129,35 | **4,23%** |
| = entra na conta | R$ 410.202,86 | |
| − Antecipação automática | −R$ 1.476,86 | **0,345%** do repasse |
| **= Líquido de recebimento** | **R$ 408.726,00** | foi o que entrou no total de 25/11 |
| *(ZOOP / iFood Pago, fora por decisão dela)* | *R$ 54.221,48* | |

**A antecipação voltou a ter as duas metades**, como em 12–18/10: a coluna
`Taxa de antecipação (débito)` traz R$ 4.821,39, dos quais R$ 3.344,53 são o
`ANTICIPATION_FEE` que **entra** no repasse e R$ 1.476,86 a **automática**,
debitada à parte. O que prova isso é `pago R$ 178.754,29 + a receber
R$ 175.750,23 = R$ 354.504,52`, exatamente `base bruta − automática`.

> **A CONFERÊNCIA QUE EU DEIXEI PASSAR: `repasse − apurado no período` É O
> RETIDO, dentro do próprio arquivo.** No primeiro export o apurado já era
> R$ 355.981,38, e `428.332,21 − 355.981,38 = 72.350,83` — o retido cheio, que
> a coluna `Retido` daquele arquivo não mostrava (ela trazia R$ 58.326,93, sem
> banco). Eu registrei o apurado como *"anômalo, não usar nesta semana"* quando
> ele era **a única coluna consistente**.
>
> **Então a régua da leitura é esta, e vale em todo extrato:** conferir
> `repasse − apurado` contra a soma da aba `Retido por banco`. Divergiu, a
> coluna `Retido` veio incompleta — **pedir o export de novo**, que foi
> exatamente o que resolveu aqui. E quando a aba vier com
> `sem banco informado`, desconfiar antes de medir: o arquivo bom nomeia a
> instituição.

> **A ORDEM DOS FATOS, para eu não reescrever a história.** O primeiro export e
> o quadro dizem R$ 58.326,93 sem banco; a repuxada dela diz ~R$ 72 mil; o
> segundo export confirma os R$ 72.350,83 **e abre em três instituições**. A
> conclusão dela (*"o dado tá errado"*) estava certa quanto ao primeiro
> arquivo, e o meu argumento de que *"o extrato corrobora o quadro"* estava
> errado por olhar duas saídas da mesma fonte. O que faltava não era outra
> fonte — era **a mesma fonte exportada direito**.

> **A ZOOP É DINHEIRO QUE O IFOOD SEGURA DE FATO**, mesmo fora do total. Fica a
> pergunta aberta: **é o empréstimo do iFood sendo cobrado por outro caminho?**
> A parcela de 11/2026 está marcada para **02/12** no calendário que ela mandou,
> e se ela já está saindo pela ZOOP, aquela data não pode ser lançada de novo.
> **Não lançar o empréstimo de 02/12 sem confirmar isso com ela.**

#### A semana 23–29/11: a prévia mais limpa da série

Ela mandou o relatório de pedidos na terça 01/12 — primeiro o do **mês inteiro**
(01 a 30/11) e em seguida o da semana. **Os dois batem dia a dia ao centavo**,
então o export do mês serve igual ao da semana, e de quebra dá a série de
novembro inteira num arquivo só.

| | |
|---|---:|
| Pedidos válidos | 13.655 (218 cancelados) |
| **Sem liquidar** | **nenhum** |
| Faturamento (itens, sem cancelados) | R$ 695.360,58 |
| Incentivo promocional da loja | −R$ 111.083,14 |
| **Líquido do relatório** | **R$ 437.943,96** |

**Zero pedidos sem liquidar** — a parcela mais frágil da prévia (a razão de 71%)
simplesmente não existiu nesta semana. É a quinta vez que puxar na terça devolve
o relatório praticamente fechado, e a primeira em que ele vem **inteiramente**
fechado.

**O teste de completude passou em 99,83%**, com o lado Cloudfy já somando as
quatro lojas do Teknisa:

| Dia | iFood (itens − incentivo) | Cloudfy + Teknisa | Cloudfy/iFood |
|---|---:|---:|---:|
| seg 23/11 | 74.600,06 | 73.367,18 | 98,35% |
| ter 24/11 | 65.436,20 | 62.999,53 | 96,28% |
| qua 25/11 | 69.746,62 | 67.845,24 | 97,27% |
| qui 26/11 | 71.819,05 | 74.129,53 | 103,22% |
| sex 27/11 | 110.567,69 | 114.526,43 | 103,58% |
| sáb 28/11 | 105.748,96 | 109.087,17 | 103,16% |
| dom 29/11 | 86.358,86 | 81.357,96 | 94,21% |
| **soma** | **584.277,44** | **583.313,04** | **99,83%** |

> **A REFERÊNCIA VOLTOU A ~100%, e isso não é acaso.** Enquanto a BIGG'S 07
> estava fora do Cloudfy e fora da conta, o teste caía para ~86% e eu tinha
> registrado que seria assim até ela voltar. Com as quatro lojas do Teknisa
> entrando no `PAGAMENTO ONLINE` via `--outro-sistema`, o lado Cloudfy ficou
> completo de novo. **Então o teste voltou a valer com a régua antiga** — e um
> resultado perto de 86% agora significa que alguma das quatro lojas ficou de
> fora do dia, não que o modelo mudou.

A cadeia da prévia:

| | | |
|---|---:|---|
| Líquido do relatório fechado | R$ 437.943,96 | nada estimado |
| Repasse previsto | R$ 442.635,59 | **×1,0107** (média de sete) |
| − Retido (~4,1%) | −R$ 18.148,06 | estimativa |
| = Entra na conta | R$ 424.487,53 | |
| − Antecipação (~0,77%) | −R$ 3.408,29 | estimativa |
| **= Previsão de recebimento** | **R$ 421.079,24** | |

**A segunda opinião pela régua do Cloudfy bate:** R$ 583.313,04 × 0,7483 =
R$ 436.493,15 de repasse, **1,39%** abaixo da cadeia. Dois caminhos
independentes concordando é o melhor sinal que existe de que o número está bom,
e foi o mesmo movimento que autorizou a prévia de 17/11.

A semana ficou **3,64% maior** que a de 16–22/11 (R$ 437.943,96 contra
R$ 422.578,38 de líquido).

> **O EMPRÉSTIMO DE 02/12 NÃO FOI LANÇADO, de propósito.** A parcela de 11/2026
> (R$ 40.758,73, as três contas na mesma quarta) cai exatamente no dia deste
> repasse, mas desde 16/11 o iFood vem segurando a retenção da **ZOOP / iFood
> Pago** — e continua sem resposta se ela já é o empréstimo cobrado por outro
> caminho. Lançar os dois contaria duas vezes. **Saiu como nota de rodapé no
> texto**, pela regra de 23/11: o número vai com o que o sistema tem e a
> ressalva vai no texto, não no lugar dele.

> **COBRAR O QUADRO DO PORTAL NA QUARTA, ANTES DE MONTAR O TEXTO.** O retido e a
> antecipação acima são estimativa, e a semana de 16–22/11 mostrou o que isso
> custa: a ZOOP apareceu e a linha mexeu R$ 41 mil. Com o quadro na mão a linha
> da quarta fecha abaixo de 1%; sem ele, ela pode errar dezenas de milhares.

#### A semana 23–29/11 fechou — e O IFOOD PAGO GANHOU NOME

O quadro chegou na quarta 02/12, no dia do repasse, com uma frase dela que
fecha a pergunta aberta desde 25/11: *"desconsidera o retido de ifood pago que
esse é o repasse que ainda falta cair"*.

| | | |
|---|---:|---|
| Repasse total | R$ 441.705,86 | o do Portal, sem descontar nem creditar nada |
| − Retido | −R$ 74.185,67 | **R$ 53.528,08 iFood Pago** + R$ 17.528,54 Santander + R$ 3.129,05 Safra |
| = Base bruta a receber | R$ 367.520,19 | R$ 91.734,90 já caiu, R$ 275.785,29 a receber |
| Taxa de antecipação (débito) | R$ 3.556,53 | **já dentro do repasse** |
| Desconto por exclusividade | R$ 2.059,66 | **já dentro do repasse**, em Ajustes |
| **= Valor líquido a receber** | **R$ 367.520,19** | |

**A cadeia que foi para o texto, com a regra dela:**

| | | |
|---|---:|---|
| Repasse | R$ 441.705,86 | |
| − Retido Santander + Safra | −R$ 20.657,59 | **4,68% do repasse** |
| = entra na conta | R$ 421.048,27 | |
| − Parcela de 11/2026 do empréstimo | −R$ 40.758,73 | |
| **= Líquido de recebimento** | **R$ 380.289,54** | foi o que entrou no total de 02/12 |
| *(iFood Pago, fora por decisão dela)* | *R$ 53.528,08* | |

> **O QUE É O IFOOD PAGO: repasse que ainda não caiu, não dívida.** Em 25/11 ela
> só mandou desconsiderar a linha; agora ela disse **por quê**. Isso muda a
> leitura de três coisas que ficaram em aberto:
>
> 1. **Não é o empréstimo por outro caminho.** A pergunta de 25/11 (*"é o
>    empréstimo do iFood sendo cobrado por outro caminho?"*) está respondida:
>    **não é**, então a parcela de 02/12 foi lançada sem risco de contar duas
>    vezes. **Não levantar isso de novo.**
> 2. **O desenho dos 8 CNPJs com 43,68% não era acordo de dívida** — era
>    repasse pendente concentrado neles.
> 3. **Ele é grande e oscila:** 12,66% do repasse em 16–22/11 e **12,12%**
>    agora. Como fica fora do total por decisão dela, não mexe na linha; mas é
>    o motivo de o retido cheio aparecer em 16,80% quando a régua de banco é
>    ~4%.

> **A PRÉVIA DE ONTEM ACERTOU POR R$ 30,97 — por dois erros que se anularam.**
> Mandei R$ 380.320,51 na terça e o real é R$ 380.289,54, **0,008%**. Mas o
> acerto é sorte, e as peças contam outra história:
>
> | | Prévia de 01/12 | Real | |
> |---|---:|---:|---:|
> | Repasse | 442.635,59 | **441.705,86** | −R$ 929,73 (−0,21%) |
> | Retido (banco) | 18.148,06 | **20.657,59** | +R$ 2.509,53 (**+13,8%**) |
> | Antecipação | −3.408,29 | **já dentro** | +R$ 3.408,29 |
>
> **A régua do repasse funcionou muito bem** (0,21%); quem errou foi o retido,
> e o erro foi quase exatamente compensado por eu ter descontado uma
> antecipação que não existia fora do repasse. **Não ler o 0,008% como
> validação da cadeia** — ler as três linhas.

> **A ANTECIPAÇÃO ESTAVA DENTRO, e a conferência de sempre provou isso em um
> segundo:** `441.705,86 − 74.185,67 = 367.520,19`, que é o `Valor líquido a
> receber` ao centavo. É a quarta leitura dessa linha, e a regra continua a
> mesma: **se `repasse − retido` fecha com `a receber`, a antecipação já está
> dentro e não se desconta.** O próprio quadro agora diz isso em letrinha
> embaixo de cada número, o que facilita.

> **O DESCONTO POR EXCLUSIVIDADE NÃO É VALOR FIXO — desfazer o que eu escrevi
> em 11/11.** Depois de quatro semanas em R$ 2.024,37 eu registrei que *"não é
> mais suspeita: é valor fixo"*. Veio **R$ 2.059,66** nesta semana, R$ 35,29 a
> mais. É pouco em reais e não muda número nenhum (está dentro do repasse), mas
> **quatro repetições não fazem uma constante** — é a mesma lição dos três
> pontos colados do fator relatório→repasse.

**As réguas, com o ponto novo:**

| Fator | Série | Média |
|---|---|---:|
| Relatório fechado → repasse | … 1,00198 · 1,01362 · **1,00859** | **1,0104** (era 1,0107) |
| Retido de banco / repasse | … 4,41% · 4,23% · **4,68%** | **~4,1% segue como chute**, com a faixa já em 3,83% a 4,68% |
| Repasse / Cloudfy | … 0,7452 · **0,7572** | **0,7496** (era 0,7483) |

#### DUAS LOJAS RECEBEM EM 30 DIAS, NÃO NA SEMANA (03/12)

Pergunta dela: *"na previsao de ifood da semana, vc ta considerando o
recebimento do china?"* — e, quando eu disse que sim, a correção:
***"china zona leste e marmitas santo amaro a gente recebe com 30 dias"***.

**Ela está certa, e a prévia não sabia disso.** As duas lojas entram no líquido
do relatório de pedidos junto com as outras 54, como se o dinheiro delas caísse
no repasse daquela semana. Não cai.

**A REGRA, medida no print que ela mandou, e exata nas duas linhas: o crédito
sai 30 dias depois do PRIMEIRO DIA da semana de apuração.**

| Linha do print | Valor | Situação | Apuração | Crédito |
|---|---:|---|---|---|
| 28 | R$ 5.290,93 | `RECEBIDO` | 02 a 08/11 | **02/12** = 02/11 + 30 |
| 27 | R$ 3.190,23 | `A RECEBER · AGENDADO` | 23 a 29/11 | **23/12** = 23/11 + 30 |

E os valores batem com o relatório de pedidos daquelas semanas, forma de
conferir que não depende do portal:

| | Relatório (líquido) | Print (repasse) | Razão |
|---|---:|---:|---:|
| China Z. Leste, 02–08/11 | 5.199,24 | 5.290,93 | 1,0176 |
| China Z. Leste, 23–29/11 | 3.159,33 | 3.190,23 | 1,0098 |

> **O jeito prático de pensar: essas duas lojas ficam TRÊS SEMANAS atrás da
> apuração normal.** Como segunda + 30 dias sempre cai numa quarta, que é o dia
> do repasse, a conta fecha redonda: a quarta que paga 23–29/11 para a rede paga
> **02–08/11** para elas. Vale conferir — 02/12 pagou 23–29/11 à rede e
> 02–08/11 ao China.

> **CONFIRMADO POR ELA EM 15/12, com o print dos repasses da loja — e agora com
> o PORQUÊ: *"China ZL, Marmitas Biggs - Santo amaro, nao tem antecipação,
> entao as vendas dessa semana serao pagas somente em 06/01"*.** Não é um prazo
> diferente de contrato: é o prazo **normal** do recebível, sem o iFood
> antecipar. As outras 52 lojas recebem na quarta porque a antecipação existe
> nelas.
>
> **O print tem três linhas e a regra reproduz as três** — é a primeira
> validação com mais de dois pontos:
>
> | Apuração | Previsão de pagamento | Situação | Valor |
> |---|---|---|---:|
> | 01 a 06/12 (semana de **30/11**) | 30/12/2026 | `Agendado` | R$ 2.432,60 |
> | 07 a 13/12 | **06/01/2027** | `Agendado` | R$ 3.549,09 |
> | 14 a 20/12 | 13/01/2027 | `Em aberto` | R$ 546,55 |
>
> **E o R$ 3.549,09 é o Marmitas Santo Amaro ao centavo** no extrato da API de
> 07 a 13/12, o que identifica de qual loja é o print sem precisar perguntar.
>
> **A conta é a SEGUNDA da semana de apuração + 30 dias, e ela cai sempre numa
> quarta** — 30 = 4×7 + 2, então segunda + 30 é quarta por construção. Repare
> que a primeira linha mostra `01 a 06/12` e mesmo assim paga em 30/12, que é
> 30/11 + 30: **o período exibido vem recortado pelo mês, a semana é a de
> segunda**. Usar o primeiro dia exibido erraria essa linha em um dia.

**Quanto vale**, pelo relatório de pedidos de novembro:

| Semana | China Z. Leste | Marmitas S. Amaro | As duas | % da semana |
|---|---:|---:|---:|---:|
| 02–08/11 | 5.199,24 | 4.022,12 | 9.221,36 | 2,03% |
| 09–15/11 | 4.060,39 | 2.840,43 | 6.900,82 | 1,76% |
| 16–22/11 | 4.259,32 | 3.918,79 | 8.178,11 | 1,91% |
| 23–29/11 | 3.159,33 | 5.062,46 | 8.221,79 | 1,88% |

> **EM REGIME ISSO QUASE SE ANULA, E O FATOR JÁ ABSORVE.** Sai a semana de hoje,
> entra a de três semanas atrás — e as duas são parecidas. Mais importante: o
> fator relatório→repasse de **1,0104** foi medido em oito semanas **com o China
> já atrasado**, então o atraso dele está dentro da média. **Corrigir o atraso
> explicitamente E manter o fator contaria duas vezes.** Não mexer na cadeia.

> **O QUE NÃO SE ANULA É A TRANSIÇÃO DO MARMITAS.** Ela avisou que ele
> *"virou pra 30 faz pouco tempo"* e que por isso **não houve recebimento dele
> em 02/12**. O extrato de 16–22/11 mostra por quê: naquela apuração o
> `Marmitas Biggs - Santo Amaro` sai com `Pago deste repasse R$ 3.731,65` e
> `A receber R$ 0,00` — ou seja, **ainda no regime semanal** —, enquanto o
> `China Biggs - Zona Leste` sai com `Pago R$ 0,00` e `A receber R$ 4.259,32`.
>
> Daí a leitura: a primeira semana do Marmitas em 30 dias é **23–29/11**, que
> credita em **23/12**. Entre o último pagamento semanal (~25/11) e essa data
> **não cai nada dele** — um buraco de ~4 semanas, de R$ 3 mil a R$ 5 mil por
> quarta. **Confirmar com ela a semana da virada**, porque é um ponto só.

**O que fazer na prévia, enquanto o buraco durar:** tirar o Marmitas Santo
Amaro do líquido da semana e dizer isso no chat. Nada mais — o China fica como
está, pelo motivo do fator acima. De 23/12 em diante as duas voltam ao regime e
a cadeia não precisa de nada.

> **O texto da quarta não foi afetado**, porque ele sai do quadro do portal, que
> já traz a realidade. Quem erra é a **prévia de terça**, que sai do relatório
> de pedidos. Na prévia de 01/12 isso valeu ~R$ 3.055 a mais de repasse — e
> repare que, naquela semana, corrigir teria **piorado** o acerto (a prévia
> errou −0,21%; corrigida erraria −0,48%). É ruído de uma semana; o buraco do
> Marmitas é direcional e dura um mês, que é a razão de tratá-lo.

> **AS TRÊS CHINA NÃO SÃO IGUAIS.** No extrato de 16–22/11, só a **Zona Leste**
> está diferida. A `Av. Higienópolis` (Biggs 06, CORN FOOD 0001-54) e a
> `Zona Sul` (Biggs 05, BIG FOME 0006-13) têm `Repasse = Apurado` e seguem o
> repasse normal da semana. **Não generalizar pelo nome da loja** — o que manda
> é a conta iFood Pago.

> **E ISSO NÃO É O `repasse diferido` DE R$ 389,45 DE 09–15/11.** Aquele número
> veio do quadro do portal como diferença entre `Repasse` e `Apurado na semana`,
> e é vinte vezes menor que a semana do China. São coisas diferentes; a de
> R$ 389,45 continua sem explicação e não vale caçar.

#### A semana 07–13/12: o extrato da API chegou JUNTO com o relatório (15/12)

Primeira vez que os dois chegam na **terça**, véspera do repasse. O relatório
de pedidos veio **inteiramente fechado** — 9.220 pedidos válidos, 138
cancelados, **zero sem liquidar** —, então a régua dos 71% não foi usada.

| | |
|---|---:|
| Faturamento (itens, sem cancelados) | R$ 488.555,02 |
| Incentivo promocional da loja | −R$ 40.876,90 |
| **Líquido do relatório** | **R$ 339.736,28** |
| **Repasse (extrato da API)** | **R$ 340.159,20** |

**A prévia saiu do extrato, não da cadeia** — com o número real na mão a régua
vira conferência:

| | | |
|---|---:|---|
| Repasse apurado | R$ 340.159,20 | do extrato |
| − Retido | −R$ 34.868,92 | **o do arquivo, por decisão dela** |
| − China Z. Leste e Marmitas S. Amaro de 07 a 13/12 | −R$ 7.068,30 | caem em 06/01 |
| + China Z. Leste de 16 a 22/11 | +R$ 4.259,32 | completa os 30 dias em 16/12 |
| **= Previsão de recebimento** | **R$ 302.481,30** | fora do total, é terça |

> **DECISÃO DELA, 15/12: O RETIDO VAI CHEIO — *"pode considerar os 30k de
> retido. Semana passada foi isso tb"*.** Eu tinha montado a linha com **~4,1%
> estimados** (R$ 13.946,53), argumentando que o desenho por loja era de iFood
> Pago e que a regra dela de 02/12 manda tirar essa parte. Ela decidiu o
> contrário, com a semana anterior na mão — **quem apura é ela**.
>
> Isso tira **R$ 20.922,39** da linha: de R$ 323.403,69 para **R$ 302.481,30**.
>
> E repare que `repasse − retido = R$ 305.290,28` é **exatamente o `A receber`
> do extrato** — ou seja, usar o retido cheio é usar o número que o próprio
> arquivo fecha, e o ajuste das duas lojas entra depois dele.
>
> **O que isso NÃO desfaz:** o `sem banco informado` continua sendo efeito de
> o extrato ser anterior ao pagamento, e o quadro do portal de quarta continua
> sendo o número que vale. Se ele vier diferente, é ele que manda.

> **O AJUSTE DAS LOJAS DE 30 DIAS, com as duas pontas explícitas.** Sem o fator
> no caminho, a regra de 03/12 (*"não mexer na cadeia, o fator já absorve"*)
> não se aplica — ela existia para não descontar duas vezes. Aqui o extrato dá
> o número de cada loja, então a conta é direta:
>
> | | |
> |---|---:|
> | − China Z. Leste e Marmitas S. Amaro de 07 a 13/12 (caem em 06/01) | −7.068,30 |
> | + China Z. Leste de 16 a 22/11 (16/11 + 30 = **16/12**) | +4.259,32 |
> | **= ajuste** | **−2.808,98** |
>
> **AS DUAS PONTAS SAEM EM LINHAS SEPARADAS NO TEXTO — pergunta dela, 15/12:
> *"so 2808,98 das DUAS plataformas?"***. Eu tinha posto o líquido numa linha
> só, rotulada *"Ajuste das lojas de 30 dias"*, e ela leu o R$ 2.808,98 como se
> fosse o tamanho das duas lojas (que é R$ 7.068,30). **Líquido de duas pontas
> não cabe numa linha só** — quem lê não tem como desfazer a conta.
>
> Para isso, **valor NEGATIVO em `--ifood-desconto` agora sai como crédito**,
> com `+` no texto e `(+)` no console, em vez de um menos na frente de um
> número negativo. Serve para qualquer ponta que **entra**: esta, e o
> `SUBSÍDIO IFOOD` que já tinha aparecido em 21–27/09 e foi tratado na mão.
>
> O Marmitas não tem ponta de entrada porque ainda está no **buraco da
> transição**: a primeira semana dele em 30 dias é 23–29/11, que credita em
> 23/12. **De 23/12 em diante as duas pontas se fecham e o ajuste volta a ser
> quase zero.**
>
> **No extrato as duas aparecem com `Pago 0,00` e `A receber` cheio**, igual às
> outras 53 — ou seja, **o arquivo não separa o que cai na quarta do que cai em
> 06/01**. Quem separa é esta conta.

> **O RETIDO VEIO SEM BANCO, E ISSO É NORMAL: *"o banco so vem depois que eles
> pagam"* (ela, 15/12).** R$ 34.868,92, **10,25% do repasse**, e **as 13 lojas
> estão todas em `sem banco informado`** — porque o repasse é amanhã e o
> arquivo traz `Pago deste repasse 0,00` em **todas as 55 lojas**.
>
> **ISSO DESFAZ O QUE EU TINHA ESCRITO AQUI HÁ POUCO** (*"é o mesmo export ruim
> de 16–22/11"*) **e relê o caso de novembro.** Lá o primeiro export saiu em
> **24/11, véspera** do repasse, e o segundo em **25/11, no dia** — então a
> diferença entre os dois não era arquivo quebrado, era **antes × depois do
> pagamento**. A instituição só é escrita quando a retenção é efetivada.
>
> **A REGRA DE LEITURA QUE FICA:** `sem banco informado` **num extrato tirado
> antes do repasse não é defeito e não justifica pedir o arquivo de novo** —
> ele vai voltar igual. O arquivo com os bancos nomeados é o de **depois** do
> crédito. Pedir o repuxe só continua valendo quando o extrato é **posterior ao
> pagamento** e mesmo assim vem sem banco.
>
> A conferência interna **passa** (`repasse − apurado = 34.868,92` = a soma da
> aba `Retido por banco`), mas o **desenho** é o da ZOOP, não o de banco: cada
> loja atingida leva de **33,9% a 76,7% do próprio repasse**, concentrado em
> poucos CNPJs, e **nenhuma loja aparece com a retenção pequena de 3 a 5% que o
> Santander e o Safra sempre tiveram**.
>
> | Loja | Repasse | Retido | % |
> |---|---:|---:|---:|
> | Biggs - Refeições - Zona Leste | 1.342,50 | 1.029,59 | **76,7%** |
> | Biggs - Pizzaria - Gleba Palhano | 2.239,11 | 1.325,41 | 59,2% |
> | Biggs - Marmitas - Zona Norte | 1.203,90 | 640,53 | 53,2% |
> | … mais 10 lojas | | | 33,9% a 51,5% |
>
> **O desenho continua dizendo que a maior parte é iFood Pago**, que sai por
> decisão dela (02/12) — e **só 13 lojas têm retenção**, quando o Santander
> sozinho costuma pegar 19. Ou seja, o retido de banco deste arquivo está
> incompleto, o que é a mesma coisa que ela disse por outro caminho: ele ainda
> não foi efetivado. Por isso a linha do texto foi **~4,1% estimados**.
>
> **O número real sai do quadro do portal na quarta**, como sempre, e o extrato
> com os bancos nomeados pode ser pedido **depois do crédito** — aí ele mede o
> ponto da série em vez de servir para o texto.
>
> **A conferência de 25/11** (`repasse − apurado` × a aba `Retido por banco`)
> **passa aqui**, e agora dá para dizer por quê: ela testa se o arquivo é
> consistente consigo mesmo, não se a retenção já foi aplicada.

> **A ANTECIPAÇÃO ESTÁ DENTRO DO REPASSE** — `repasse − retido = 305.290,28` é
> exatamente o `A receber`, e o `ANTICIPATION_FEE` de −R$ 2.313,17 vem marcado
> **`sim` entra no repasse** na aba `Composição`. Nada a descontar. É a quinta
> leitura dessa linha e a regra de sempre resolveu em um segundo.

> **NOVIDADES NA COMPOSIÇÃO:** `Reembolso de antecipação por combo contratado`
> +R$ 1.381,95 e `Desconto antecipação por exclusividade` +R$ 913,50 (os dois
> **dentro** do repasse — o desconto por exclusividade mudou de lugar outra
> vez), e `Retenção de pedido cancelado recebido pela loja (via Vale
> Alimentação ou Vale Refeição)` −R$ 52,01. A **`Cobrança Pacote Anúncios`
> subiu para −R$ 5.228,58** (era R$ 3.275,49 em 16–22/11): é mídia, sai do
> repasse, e **continua sem resposta se é recorrente**.

> **SÉTIMA MEDIÇÃO DO FATOR RELATÓRIO→REPASSE: 1,00124**, a mais baixa da
> série (1,01347 · 1,01573 · 1,01533 · 1,00452 · 1,01034 · 1,00198 · 1,01362 ·
> 1,00859 · **1,00124**). A média de nove cai de 1,0104 para **1,0094**. Vale a
> regra de sempre: **a média absorve o ponto, o estimador não muda** — mas
> repare que **os cinco últimos pontos ficaram abaixo de 1,011**, o que já é
> série demais para chamar de ruído. Olhar na próxima.

> **O IFOOD CAIU 26% EM DUAS SEMANAS, e as duas fontes concordam.** Não é
> arquivo faltando — o `PAGAMENTO ONLINE` do caderno, que não depende do
> portal, mostra o mesmo:
>
> | Semana | Cloudfy + Teknisa | |
> |---|---:|---:|
> | 23–29/11 | 583.286,70 | |
> | 30/11–06/12 | 511.979,18 | −12,2% |
> | **07–13/12** | **433.717,13** | **−15,3%** |
>
> No relatório de pedidos, os **pedidos** caíram de 13.655 para 9.220 (−32%)
> com o ticket médio parado (R$ 50,92 → R$ 52,99), e o **incentivo promocional
> da loja caiu de 16,0% para 8,4% dos itens**. Ou seja: menos promoção, menos
> pedido. **Avisado a ela** — é decisão comercial, não erro de dado.

> **O teste de completude deu 96,88%**, abaixo dos 98,6% a 99,8% das semanas
> anteriores, mas **nenhum dia está faltando** (o pior é 13/12 a 90,65%, e o
> relatório tem zero pedidos sem liquidar). A contagem de filiais do Cloudfy
> bate dia a dia com a tabela de migração (13 · 12 · 11 · 9 · 10 · 9 · 9). A
> suspeita para a queda da razão é o **vale dentro do iFood nas 7 lojas do
> Teknisa**: se o Por Caixa registra esse pedido com o nome da operadora em vez
> de `IFOOD`, ele sai de `PAGAMENTO ONLINE` e encurta o lado Cloudfy — e isso
> cresce a cada loja que migra. **Medir quando sobrar tempo**, não mexer em
> nada antes.

#### A semana 07–13/12 FECHOU: o retido de banco era 3,76%, e os outros R$ 22 mil eram iFood Pago (16/12)

O quadro do portal chegou na quarta, no dia do crédito, e **desfaz o número que
foi para a prévia de ontem**:

| | | |
|---|---:|---|
| Repasse total | R$ 340.159,20 | **igual ao extrato de ontem, ao centavo** |
| − Retido | −R$ 12.780,59 | **3,76%**; R$ 10.920,50 Santander + R$ 1.860,09 Safra |
| = Base bruta a receber | R$ 327.378,61 | |
| − Antecipação automática | −R$ 3.404,44 | **1,001% do repasse**, debitada à parte |
| **= Valor líquido a receber** | **R$ 323.974,17** | R$ 219.304,03 já caiu, R$ 104.670,14 a receber |
| *(a antecipação dentro do repasse)* | *R$ 2.313,17* | não se desconta |
| *(desconto por exclusividade, dentro)* | *R$ 913,50* | não se soma |

**A cadeia que foi para o texto:**

| | | |
|---|---:|---|
| Repasse | R$ 340.159,20 | |
| − Retido Santander + Safra | −R$ 12.780,59 | |
| − Antecipação automática | −R$ 3.404,44 | |
| − China Z. Leste e Marmitas S. Amaro de 07 a 13/12 | −R$ 7.068,30 | caem em 06/01 |
| + China Z. Leste de 16 a 22/11 | +R$ 4.259,32 | completou os 30 dias em 16/12 |
| **= Líquido de recebimento** | **R$ 321.165,19** | entrou no total de 16/12 |

> **A PRÉVIA DE ONTEM SAIU R$ 18.683,89 BAIXA (−5,8%), e a causa tem nome.** Eu
> montei a linha com ~4,1% estimados (R$ 13.946,53), ela mandou usar o retido
> cheio do arquivo (R$ 34.868,92), e o quadro diz **R$ 12.780,59**. Ou seja,
> **os 4,1% erraram por R$ 1.165,94 e o retido cheio errou por R$ 22.088,33.**
>
> **E os R$ 22.088,33 são exatamente o iFood Pago**, que pela regra dela de
> 02/12 sai da linha. Não é número errado do arquivo — é o retido **cheio**,
> com o iFood Pago somado por cima do de banco.
>
> **A regra de leitura, agora completa e verificável dentro do próprio arquivo:**
>
> | | |
> |---|---|
> | `repasse − apurado no período` | o retido **CHEIO** (banco + iFood Pago) |
> | soma da aba `Retido por banco` | só o de **BANCO** |
> | a diferença entre os dois | **o iFood Pago** |
>
> Aqui: 340.159,20 − 305.290,28 = 34.868,92 de cheio, contra 12.780,59 de banco
> — e a diferença de R$ 22.088,33 é o iFood Pago. **Isso corrige o que ficou
> escrito em 25/11**, onde eu tratei a divergência entre os dois como "a coluna
> `Retido` veio incompleta, pedir o export de novo". Às vezes é isso; mas
> quando a aba de banco traz instituição nomeada e o `apurado` traz mais,
> **a diferença é iFood Pago e o arquivo está certo**.
>
> **O QUE FICA PARA A PRÓXIMA QUARTA: os ~4,1% são a melhor linha de prévia que
> existe**, e o retido do extrato pré-pagamento **não** serve para o texto —
> ele é o cheio. Quando os dois discordarem, é o de banco que entra.

> **A ANTECIPAÇÃO ESTAVA FORA DESTA VEZ, e a conferência de sempre resolveu.**
> `repasse − retido = 327.378,61` **não** bate com o `a receber` de
> R$ 323.974,17 — a diferença é exatamente a automática de R$ 3.404,44. Pela
> regra: **não fechou, então a automática está fora e se desconta.** É a sexta
> leitura dessa linha, e é a terceira forma diferente em três semanas.
>
> Ela veio em **1,001% do repasse**, a mais alta da série (0,865 · 0,702 ·
> 0,863 · 0,879 · 0,560 · 0,799 · 0,613 · 0,345 · **1,001%**). A média de nove
> fica em **0,74%**; vale a regra de sempre, **a média absorve o ponto e o
> estimador não muda**.

> **O "88" NÃO É LOJA DE 30 DIAS — e isso é para não perguntar de novo.** Ela
> escreveu *"dai o china e o 88 la vc tira ta"*, e eu fui conferir antes de
> aplicar. **As quatro Biggs 88 (Lanches, Pizza, Marmitas e Refeições, todas
> Biggs 10) receberam normalmente** nesta semana:
>
> | Loja | Repasse | Pago | A receber |
> |---|---:|---:|---:|
> | Lanches Biggs 88 | 6.014,59 | 5.930,99 | **0,00** |
> | Pizza Biggs 88 | 3.373,00 | 3.326,12 | **0,00** |
> | Refeições Biggs 88 | 648,53 | 639,51 | **0,00** |
> | Marmitas Biggs 88 | 420,84 | 414,99 | **0,00** |
>
> As que estão com `Pago 0,00` e `A receber` cheio são a **China Zona Leste**
> (R$ 3.519,21) e a **Marmitas Santo Amaro** (R$ 3.549,09) — o par de sempre.
> Perguntei e ela confirmou: ***"é a marmitas santo amaro mesmo"***. Tirar as
> 88 teria tirado **R$ 10.456,96 que caíram na conta**.
>
> **A LIÇÃO: `Pago` × `A receber` identifica a loja diferida, o nome não.** A
> Marmitas Santo Amaro é a **Biggs 11** e as 88 são a **Biggs 10** — dois
> números perto um do outro, e no apelido isso se mistura. Antes de tirar loja
> da linha, **olhar as duas colunas**, que resolvem em um segundo.

**As réguas, com o ponto novo:**

| Fator | Série | Média |
|---|---|---:|
| Retido de **banco** / repasse | … 4,23% · 4,68% · **3,76%** | faixa de 3,76% a 4,68%, **~4,1% segue valendo** |
| Antecipação automática / repasse | … 0,613% · 0,345% · **1,001%** | **0,74%** |
| iFood Pago / repasse | 12,66% · 12,12% · **6,49%** | oscila muito, e sai da linha por decisão dela |

#### O empréstimo do iFood

Separado do retido: é empréstimo do **próprio iFood**, abatido do crédito. Na
semana 07–13/09 estava zerado; na semana 21–27/09 entrou a **parcela 18/22, de
R$ 40.758,73**. Vai em `--ifood-desconto`, com rótulo próprio.

**A PARCELA É QUEBRADA EM TRÊS CNPJs, com datas diferentes** (ela mandou o
calendário em 28/10). As três somam exatamente os R$ 40.758,73 da parcela
cheia:

| Conta | Dia base | Valor |
|---|---:|---:|
| BIG FOME **0001-09** | **28** | R$ 13.419,37 |
| BIG FOME **0003-70** | **29** | R$ 8.469,59 |
| BIG FOME **0005-32** | **29** | R$ 18.869,77 |
| **Total** | | **R$ 40.758,73** |

**A regra da data:** *a partir do dia base, cai na próxima quarta — ou no
próprio dia, se o dia base já for quarta.* Como o repasse do iFood também cai
na quarta, é ele que supre o desconto (*"conforme caixa disponível vai
descontando, o repasse da semana supre"*).

Datas calculadas:

| Competência | 0001-09 (dia 28) | 0003-70 e 0005-32 (dia 29) |
|---|---|---|
| **10/2026** | **28/10** (28 é quarta) | **04/11** (29 é quinta) |
| 11/2026 | 02/12 (28 é sábado) | 02/12 (29 é domingo) |
| 12/2026 | 30/12 (28 é segunda) | 30/12 (29 é terça) |
| 01/2027 | 03/02 (28 é quinta) | 03/02 (29 é sexta) |

Repare que **em quase todo mês as três caem na mesma quarta** — outubro é a
exceção, porque o dia 28 caiu exatamente numa quarta e separou o 0001-09 das
outras duas.

> **EXISTIA UM SEGUNDO EMPRÉSTIMO, DE ~R$ 80 MIL — E ELE ACABOU EM 11/11.**
> Ela perguntou em 11/11 *"cade o emprestimo de 80k?"* e eu não tinha nada:
> a única programação que eu guardava era a do iFood, de R$ 40.758,73. No dia
> seguinte ela fechou o assunto: *"a de 80k acabou ontem. Não vai ter mais.
> tudo certo"*.
>
> **Não tem efeito na entrada prevista** — ele era saída, paga pela conta, e
> nunca passou pelo repasse do iFood (que é o único empréstimo que mexe no meu
> número, porque é descontado antes do crédito). Fica registrado só para eu
> **não procurar de novo** e para o caso de aparecer um resíduo dele no extrato.
>
> **A lição que fica:** quando ela cita um compromisso que eu não tenho, a
> resposta é dizer exatamente o que eu guardo e pedir a programação — foi o que
> destravou. Nunca encaixar um número solto num calendário que não é dele.

> **"CONFORME CAIXA DISPONÍVEL" SIGNIFICA QUE PODE SAIR PICADO.** O valor
> programado é o teto, não a certeza — está escrito na própria programação que
> ela mandou. Quando sair parcial, lançar o que saiu de verdade e levar o resto
> para a quarta seguinte; **perguntar a ela, não assumir que saiu inteiro**.
>
> O exemplo que estava aqui (*"tinha 87.404,25 pra cair e caiu somente
> 22.339,89"*, 13/10) **era do outro empréstimo, o de 80 mil** — o fechamento
> de 11/11 mostrou esses R$ 87.404,25 saindo como `Empréstimos` no dia em que
> ele terminou. A parcela do iFood é R$ 40.758,73 e nunca foi 87 mil.

#### A previsão vem saindo ~2% acima do que entra

Medido na semana 14–20/09, o único par previsão × recebido fechado até agora:

| | |
|---|---:|
| Líquido do relatório de pedidos | R$ 437.288,24 |
| Previsão enviada (−1,59%) | R$ 430.335,36 |
| **Recebido de verdade** | **R$ 421.490,89** |
| **Desconto real sobre o líquido** | **3,613%** |

**Não foi a estimativa do domingo.** O domingo 20/09 teve razão líquido/itens
de 62,36% nos pedidos já liquidados, *acima* dos 60,34% aplicados — se houve
erro, foi para menos. Ou seja: entre o `VALOR LIQUIDO` e o dinheiro na conta
some mais ~2% que o relatório não mostra (plano/assinatura, chargeback, pedido
cancelado depois do snapshot).

O teste que sustenta isso: aplicando 3,613% na semana 21–27/09 a previsão dá
R$ 393.509,82, o que implica 25,40% de desconto sobre o `PAGAMENTO ONLINE` do
Cloudfy — dentro da faixa das duas semanas medidas (25,06% e 25,46%). Com
1,59% daria 23,84%, **fora da faixa**.

> **Isso vale para a PRÉVIA de segunda feita só com −1,59%**, que foi como
> aquela semana saiu. A cadeia completa (relatório fechado × 1,0135 −
> antecipação − retido − empréstimo) acertou a semana 21–27/09 com **0,44%**
> de erro, então o desconto de ~2% não é para ser somado em cima dela. Na
> prévia de segunda, que ainda estima os não liquidados, continuar avisando no
> chat que o número tende a sair um pouco acima.

#### Cloudfy × relatório de pedidos

`PAGAMENTO ONLINE` do Cloudfy espelha **`VALOR DOS ITENS − INCENTIVO DA LOJA`**
do iFood — não o valor líquido, e não o valor dos itens puro.

A virada de dia é às **02h**, não à meia-noite: agrupar os pedidos por
`DATA E HORA DO PEDIDO − 2h` reduz o erro diário de R$ 3.877 para R$ 2.861.

Semana 07–13/09: Cloudfy R$ 555.505,94 × iFood R$ 579.344,26 → Cloudfy fica
**4,1% abaixo** (R$ 23.838,32), dos quais R$ 2.855,21 são pedidos com
`CANCELAMENTO PARCIAL`. Sobram ~3,6% sem explicação, que encolhem ao longo da
semana (−5,9% na segunda, −0,9% no domingo) — tem cara de atraso de
lançamento, não de perda.

**A Dell'iris está nas duas fontes e não tem relatório próprio.** É uma *dark
kitchen* dentro das lojas físicas: no iFood ela aparece como 4 lojas próprias
(988 pedidos, R$ 32.559,78 na semana), e no Cloudfy o faturamento dela sai
embutido no da loja que a hospeda. Não existe e não adianta pedir um relatório
de vendas separado dela.

> **Por que a estimativa por taxa dava errado:** aplicar 12,02% sobre o
> faturado do Cloudfy deu R$ 488.726,02 para 07–13/09, contra um líquido real
> de ~R$ 422 mil. **Erro de R$ 66 mil.** Por isso a prévia de segunda passa a
> sair do `VALOR LIQUIDO` do relatório de pedidos, não de taxa sobre o Cloudfy.

#### A RÉGUA DE EMERGÊNCIA: Cloudfy → repasse, medida (não de tabela)

Criada em 17/11, quando ela pediu *"uma previa bem por cima, com base nas
vendas do cloudfy"* porque o relatório de pedidos tinha vindo truncado.

**Não é taxa de tabela — é a razão medida nas semanas que já fecharam com
número real do portal:**

| Semana | Cloudfy (`PAGAMENTO ONLINE`) | Repasse real | Repasse/Cloudfy | Líquido/Cloudfy |
|---|---:|---:|---:|---:|
| 12–18/10 | 556.005,86 | 425.328,75 | 0,7650 | 0,7240 |
| 19–25/10 | 531.103,94 | 396.367,98 | 0,7463 | 0,7081 |
| 26/10–01/11 | 501.982,15 | 371.891,64 | 0,7408 | 0,7044 |
| 02–08/11 | 613.872,26 | 458.878,75 | 0,7475 | 0,7197 |
| 09–15/11 | 527.361,33 | 392.959,38 | 0,7451 | 0,7085 |
| **média de cinco** | | | **0,7489** | **0,7129** |
| amplitude | | | 0,0242 | 0,0196 |

Aplicada à semana 09–15/11 (Cloudfy R$ 527.361,33) deu líquido
**R$ 376.553,59**, contra os R$ 373.619,10 que o portal fechou — **0,78% de
erro**. A prévia feita pelo relatório truncado, no mesmo dia, errou 0,15%:
nesta semana a régua do Cloudfy foi a segunda melhor, não a melhor.

**Para que serve:** quando o relatório de pedidos não vier, vier truncado, ou
como **segunda opinião** sobre uma prévia que dependeu de estimativa. Dois
caminhos independentes batendo é o melhor sinal de que o número está bom —
foi exatamente isso que autorizou a prévia de 17/11.

**O que ela NÃO é:** substituta do relatório fechado. A amplitude da razão nas
quatro semanas vale uns **±R$ 5 mil** num repasse de R$ 390 mil, e ela embute
o retido na média, então não separa as peças. Para o número que vai no total
da quarta, continua valendo o relatório fechado + o quadro do portal.

> **Refazer a média quando fechar mais uma semana**, do mesmo jeito das outras
> réguas: somar o ponto novo, **não trocar o estimador**.

**O valor NÃO sai do Cloudfy.** O `PAGAMENTO ONLINE` do relatório é a *venda*,
não o *repasse* — medido em 09/09, a diferença foi de **24,72%**, muito acima
da taxa. Ela passa o valor na mão:

```bash
python3 gerar_relatorio.py 08-09.pdf --mes-anterior 08-08.pdf \
    --ifood-valor "Grupo Ragga=401827.58" --ifood-valor "Dell Iris=22224.02" \
    --saida saida
```

- `--ifood-valor` aceita `[ROTULO=]VALOR`, pode repetir e soma tudo. O rótulo
  aparece na abertura do console. Aceita `401827.58` e `401.827,58`.
- **O valor informado assim JÁ É LÍQUIDO — nunca aplicar taxa em cima.**
  Aplicar os 12,02% de novo tiraria uns R$ 51 mil de um repasse de R$ 424 mil.
- Chega **por entidade**: Grupo Ragga e Dell Iris são CNPJs diferentes e vêm
  em valores separados. Passar cada um com seu rótulo.
- **A Dell Iris é só iFood.** Ela não tem cartão, voucher nem venda a prazo
  para entrar no previsto — o relatório do Cloudfy (CNPJ 52.934.334/0001-36)
  cobre tudo o que não é iFood. Não procurar venda da Dell Iris.
- Se a data prevista é quarta e o valor não veio, o script avisa e diz a janela
  — aí é pedir o valor antes de mandar o texto.

`--ifood <pdf>` continua existindo como **estimativa** a partir do Cloudfy (aí
sim com a taxa de 12,02%), mas `--ifood-valor` tem precedência e o script avisa
quando os dois vêm juntos. Para o número que vai para a diretoria, usar sempre
o valor informado.

### As taxas (entrada prevista LÍQUIDA)

A entrada prevista sai **líquida de taxa**, como estimativa. As taxas vivem em
`TAXAS` e `TAXA_IFOOD` no topo de `gerar_relatorio.py` — mudança de taxa se faz
lá:

| Forma | Taxa |
|---|---:|
| Crédito (`TEF - CREDITO`) | **2,35%** — 0,826% de MDR + 1,52% de antecipação, do quadro de MDR de 15/12 |
| Débito (`TEF - DEBITO`) | **0,60%** — idem (era 0,77% até 13/12 e 0,64% em 14/12) |
| Pix maquininha | 0% |
| Voucher | **3,60%** — o teto legal do Decreto 12.712/2025 (era 6,90% até 07/12) |
| iFood (`PAGAMENTO ONLINE`) | **25,064% efetivos** (medido) — só na estimativa por `--ifood`; o valor de `--ifood-valor` já vem líquido |

Regras de uso:

- **Não descrever as taxas no texto do WhatsApp.** Ela pediu explicitamente:
  o texto mostra só o valor líquido. A abertura bruto → taxa → líquido sai no
  console, e vale reportar no chat.
- São **estimativas**, não a taxa real de cada transação. A taxa real sai do
  EDI — isso é a skill `ragga-conciliacao`.
- **A taxa do iFood é 25,064%, MEDIDA — não é a soma das taxas de tabela.**
  Está em `IFOOD_DESCONTO_EFETIVO`. Veio de cruzar o relatório de pedidos com
  o Cloudfy na semana 07–13/09:

  | | |
  |---|---:|
  | base Cloudfy (`PAGAMENTO ONLINE`) | R$ 555.505,94 |
  | recebido do iFood (já líquido) | R$ 416.274,00 |
  | **desconto efetivo** | **25,064%** |

  Os 12,02% de tabela (8% + 2,60% + 1,59%) erravam em **R$ 72.451,79** nessa
  semana, porque ignoravam a taxa fixa por pedido, o incentivo promocional
  bancado pela loja e os pedidos pagos em vale.

  > **Amostra de uma semana só.** Recalibrar conforme os pares faturado ×
  > recebido forem acumulando. A `IFOOD_ANTECIPACAO` (1,59%) continua separada
  > porque é aplicada à parte sobre o líquido do relatório de pedidos — ela já
  > está dentro dos 25,064%.
- **Voucher: 3,60%**, em `TAXA_VOUCHER`, desde 07/12. É o **teto legal** do
  Decreto 12.712/2025. A taxa cobre as três formas de `FORMAS_VOUCHER`:
  `VOUCHER`, `TEF - VOUCHER` e `TEF - TICKET`.

  **Era 6,90% — a maior taxa entre as operadoras de vale (Alelo, Pluxee,
  Ticket, Fepas), escolha conservadora dela** para o previsto não sair
  otimista, que substituiu os 5% fictícios do começo. Com 14 dias de
  previsto × realizado medidos, a conservadoria virou erro de um lado só: ver
  *A TAXA DO VOUCHER BAIXOU PARA 3,60%*, mais abaixo. **Se a média real por
  operadora for levantada, é trocar uma linha — não perguntar a cada envio.**
- **A venda a prazo sai bruta** — é boleto, sem adquirente no meio.
- `--bruto` desliga tudo e devolve a entrada prevista no bruto, para comparar.

#### SEGUNDA RENEGOCIAÇÃO DO SICREDI — vigente de 14/12/2026

Recado que ela repassou em 14/12, da negociação da semana anterior:

| | Era | **Agora** |
|---|---:|---:|
| Débito (Master/Visa) | 0,75% | **0,60%** |
| Crédito à vista com antecipação (Master/Visa) | 2,40% | **2,33%** |

Vigência de **12 meses**, formalização do contrato até **18/12**. Ela pediu
para ajustar **nas previsões a partir de 15/12**, que é o dia certo: a
previsão de 15/12 sai da venda de **14/12**, o primeiro dia com a taxa nova.
A de 14/12, já enviada, saiu da venda de 11 a 13/12 e está certa com a taxa
velha. **Não reprocessar nada para trás.**

**O que entrou no `TAXAS`**, pela mesma ponderação de sempre (o mix medido nos
extratos de 21 e 22/10). **ELO, AMEX e Cabal não foram citados no recado**,
então ficaram como estavam:

| | Conta | `TAXAS` |
|---|---|---:|
| Débito | 0,60% × 91,8% + 1,05% × 8,1% = **0,636%** | `0.0064` |
| Crédito | MDR 0,87% (= 2,33% − 1,46% de antecipação) × 97,1% + 1,35% × 2,9% = **0,884%**, + 1,46% = **2,344%** | `0.0234` |

> **O MDR de crédito é DERIVADO, não informado.** O recado dá o número
> com a antecipação dentro (2,33%); eu tiro os 1,46% de antecipação automática
> do quadro de 27/10 para chegar nos 0,87% de MDR. **Se a antecipação também
> tiver mudado, essa conta erra** — é o primeiro lugar para olhar quando o
> extrato chegar.
>
> E se o ELO também tiver caído, a taxa está um fio alta e a previsão sai um
> fio baixa. Conservador na direção certa.

**O que isso vale:** no cartão de dezembro (média de R$ 52,2 mil de crédito +
R$ 58,6 mil de débito por dia) são **~R$ 97/dia, ~R$ 2.900/mês**. No bloco de
11 a 13/12, se tivesse valido, teria devolvido R$ 343,71.

> **A CONFERÊNCIA QUE ELA FOI COBRADA DE FAZER é a da conciliação, não desta
> rotina.** O pedido no recado é validar a taxa **efetivamente descontada** em
> todas as unidades, e isso sai do EDI / extrato do Sicredi — skill
> `ragga-conciliacao`. **O primeiro extrato que serve é o de 15/12**, que traz
> o débito e o crédito antecipado da venda de 14/12. Medir por bandeira e por
> loja, porque o quadro de 27/10 foi igual nas 17 e vale confirmar que continua.

#### E O QUADRO DE MDR CHEGOU EM 15/12 — ele dá o que eu tive de derivar

Ela mandou o print do `MDR | TAXAS NEGOCIADAS` (*"sobre as taxas ta, pra vc
saber"*), e ele é melhor que o recado em três pontos: traz o **MDR puro** por
bandeira, traz o **parcelado**, e tem uma coluna de **voucher vazia**.

| | DÉBITO | CRÉDITO | PARCELADO 2-6 | PARCELADO 7-12 | VOUCHER |
|---|---:|---:|---:|---:|---:|
| **VISA E MASTER** | **0,58%** | **0,81%** | 3,05% | 3,39% | — |
| **DEMAIS BANDEIRAS** | **0,89%** | **1,35%** | 4,05% | 4,39% | — |

**O que entrou no `TAXAS`**, pela mesma ponderação do mix de 21 e 22/10:

| | Conta | `TAXAS` |
|---|---|---:|
| Débito | 0,58% × 91,8% + 0,89% × 8,1% = **0,605%** | `0.0060` (era `0.0064`) |
| Crédito | MDR 0,81% × 97,1% + 1,35% × 2,9% = **0,826%**, + 1,52% = **2,346%** | `0.0235` (era `0.0234`) |

> **O AVISO QUE EU DEIXEI EM 14/12 DISPAROU, e do jeito que estava escrito.**
> Eu tinha anotado que o MDR de crédito era **derivado** (2,33% do recado menos
> 1,46% de antecipação do quadro de 27/10 = 0,87%) e que *"se a antecipação
> também tiver mudado, essa conta erra"*. Erra mesmo: o MDR real é **0,81%**,
> 0,06 ponto abaixo. **E o que mudou foi a antecipação**, que subiu de 1,46%
> para **1,52%** — derivada agora ao contrário, 2,33% − 0,81%.
>
> Como os dois erros são de sinais opostos, o crédito quase não mexeu (2,344% →
> 2,346%). Quem mexe é o **débito**, que não tem antecipação no meio e cai de
> 0,636% para 0,605%.
>
> **A antecipação de 1,52% continua sendo DERIVADA** — o quadro não tem coluna
> para ela. Se ela for 1,46% mesmo, o crédito cai para **2,29%**. É o primeiro
> número a conferir no extrato.

> **DUAS DIVERGÊNCIAS PEQUENAS ENTRE O RECADO E O QUADRO, e eu fiquei com o
> quadro.** O recado de 14/12 diz débito 0,60% e o quadro diz **0,58%**; o
> recado diz crédito com antecipação 2,33% e o quadro só dá o MDR. Fiquei com o
> quadro por ser o documento da adquirente, por bandeira, e por ser o mais
> recente — mas **vale confirmar com ela qual é o contratado**, porque o
> contrato ia ser formalizado até 18/12.

> **O PARCELADO NÃO ENTRA, e isso é MEDIDO.** Varri `Nr. parc` em três arquivos
> de cupons (~3.400 cupons de crédito, 09 a 14/12): **100% vem com `1`**, em
> todas as formas. A rede não parcela. Se um dia aparecer, o efeito é grande —
> 3,05% a 4,39% contra 0,81% —, então **o `Nr. parc` vira conferência**: ele já
> está no xlsx de cupons, é uma linha de código, e hoje o `TAXAS` assume à
> vista para tudo.

> **A COLUNA DE VOUCHER VEM VAZIA, e isso fecha com o que já estava medido.** O
> Sicredi não cobra vale — a taxa do voucher é da **operadora**, e os 3,60% de
> `TAXA_VOUCHER` saíram de duas medições independentes (Alelo 3,6001% em 2.137
> transações, VR 3,5991% em 10 dias), que é o teto do Decreto 12.712/2025.
> **Três fontes dizendo a mesma coisa.**

> **O QUE ISSO VALE:** no bloco de 14/12 seriam **+R$ 13,98** (débito +R$ 18,87,
> crédito −R$ 4,89). Em dezembro, uns **R$ 420/mês**. É pouco, e é de graça.
> **A previsão de 15/12 já foi enviada com a taxa de 14/12 e NÃO se reprocessa**
> — a taxa nova vale **da previsão de 16/12 em diante**.

#### TAXA DO SICREDI DE 27/10/2026 — superada pela de 14/12, fica a ponderação

Ela mandou o quadro da renegociação, **medido venda a venda e igual nas 17
lojas** — isso fecha a dúvida de tratar loja a loja: não precisa.

| | Mastercard/Visa | ELO | Cabal | AMEX |
|---|---:|---:|---:|---:|
| Crédito à vista | **0,91%** | 1,35% | 1,40% | 1,35% |
| Débito | **0,75%** | 1,05% | 1,10% | — |
| Pix | **0%** | | | |

| | Agora | Era |
|---|---:|---:|
| Antecipação automática | **1,46%** | 1,53% a 1,54% |
| Crédito com antecipação | **2,37%** | 2,60% a 2,90% |

**A tabela é por bandeira, mas `TAXAS` é um número só por forma.** O que entra
no script é a **média ponderada pelo mix real**, medido nos extratos de 21 e
22/10 (as descrições do Sicredi trazem a bandeira: `SICREDI DEBITO MASTER`,
`SICREDI ANTEC ELO` etc.):

| | Mix medido | Ponderado |
|---|---|---:|
| Débito | Master 58,6% · Visa 33,2% · ELO 8,1% | **0,774%** → `0.0077` |
| Crédito (MDR) | Master 63,9% · Visa 33,2% · ELO 2,8% · AMEX 0,1% | 0,923% |
| + antecipação automática | | **2,383%** → `0.0238` |

Confere com o próprio quadro: 0,91% + 1,46% = 2,37% é a conta para
Master/Visa, e a ponderação sobe um fio por causa do ELO.

> **Refazer a ponderação quando o mix mudar.** O mix sai de qualquer extrato
> do Sicredi, somando por bandeira as entradas cujo `Descrição` começa com
> `SICREDI`. Cabal não apareceu em nenhum extrato até agora.

**O que a renegociação vale:** num dia de ~R$ 70 mil de cartão, cerca de
**R$ 230/dia**, ~R$ 7 mil/mês. Na previsão de 27/10 devolveu R$ 163,08.

> **FORA DA TAXA, mas no mesmo quadro: 154 máquinas alugadas, R$ 8.166,00 por
> mês**, com preço de R$ 39,00 a R$ 129,00 por máquina e **22 delas no preço
> mais alto**. Migrar essas 22 para o plano de R$ 39,00 economizaria
> **R$ 1.980,00/mês**. É aluguel, não entra na entrada prevista — mas vale
> perguntar por que estão no plano caro.

#### Validação contra o Sicredi (semana 08–14/09/2026)

Ela exporta o `vendas_<loja>_<data>.zip` do portal — **17 lojas**, um `.xlsx` por
loja, layout consolidado (crédito, débito, PIX e voucher no mesmo arquivo).
Cabeçalho na **linha 13**, achar pela célula `Data da venda`. **`openpyxl` não
abre** esses arquivos: usar `python-calamine`. Manter só `Aprovada` e
`Autorizada`.

Colunas que importam: `Produto`, `Bandeira`, `Status`, `Valor Bruto`,
`Valor da taxa (MDR)`, `Valor líquido`.

**As duas fontes batem — o Cloudfy é confiável:**

| Forma | Cloudfy | Sicredi bruto | Cloudfy/Sicredi |
|---|---:|---:|---:|
| Crédito | R$ 306.163,49 | R$ 307.014,01 | 99,72% |
| Débito | R$ 280.437,22 | R$ 279.031,72 | 100,50% |
| PIX | R$ 140.256,22 | R$ 140.648,89 | 99,72% |
| Voucher | R$ 47.064,03 | R$ 49.593,68 | 94,90% |
| **TOTAL** | **R$ 773.920,96** | **R$ 776.288,30** | **99,70%** |

**As taxas medidas confirmam a parametrização:**

| Forma | MDR medido | Parametrizado | Leitura |
|---|---:|---:|---|
| Débito | **1,00%** | 0,99% | confirmado |
| PIX | **0,00%** | 0% | confirmado |
| Crédito | **1,11%** | 2,63% | 2,63% = MDR + antecipação |
| Voucher | 0,05% | 6,90% | a taxa do vale **não está** neste arquivo |

O crédito **não está errado**: o MDR puro é 1,11%, e os 2,63% embutem a
antecipação automática (sem ela o crédito seria D+30). A antecipação implícita
é **1,52%**, coerente com os **1,6424%** medidos na conciliação em 14/08.

> **Falta o relatório de antecipação** para cravar a taxa da semana em vez de
> inferir. É um dos 4 relatórios do portal e não veio neste zip.

A taxa de voucher de 6,90% é cobrada **pela operadora do vale** (Alelo, Pluxee,
Ticket), fora do Sicredi — por isso aparece como 0,05% aqui.

Confere com o modelo dela: aquele print de 27/08 saiu 1,47% abaixo da soma
bruta, que era justamente o desconto de taxa.

O texto do WhatsApp só mostra as parcelas que têm número; o que está faltando
sai como aviso no console, para não mandar `[PREENCHER]` para a diretoria.
**Sempre avisar no chat o que ficou de fora.**

## vendas_a_prazo.csv

Tabela de recebíveis B2B a prazo (BGs, Casaria, iKI etc.) que ela manda de vez
em quando.

> **DECISÃO DELA, 02/10: B2B e venda a prazo são a MESMA coisa.** Não existe
> mais parcela separada de B2B na previsão, e a **iKI é só mais um cliente**
> desta tabela. A flag `--b2b` do `gerar_relatorio.py` deixou de existir; no
> `gerar_entradas.py` a forma virou `--a-prazo` (rótulo `A prazo`), e `--b2b`
> continua funcionando como apelido para não quebrar o que ela já digita.

Formato: `RAZAO SOCIAL;CNPJ;VALOR;VENCIMENTO;FORMA;ORIGEM DO CONSUMO`, com valor
em padrão BR e vencimento `dd/mm/aaaa`.

> **A COLUNA `FORMA` DECIDE O PRAZO** (criada em 06/10, quando ela passou o
> calendário de outubro com as três formas misturadas):
>
> | FORMA | Quando o dinheiro entra |
> |---|---|
> | `BOLETO` (padrão) | próximo dia útil do vencimento **+ D+1**, pulando fim de semana |
> | `PIX` | **no próprio dia**, inclusive sábado e domingo — **menos em feriado** |
> | `TED` | no próprio dia, mas só em **dia útil** |
>
> Tratar tudo como boleto jogava 42% do valor de outubro um dia para a frente.
> Coluna ausente ou vazia = `BOLETO`, então as tabelas antigas continuam valendo.

> **FERIADO SEGURA O PIX — correção dela em 19/11.** Eu tinha lançado os
> R$ 37.984,15 das empresas do grupo para sexta **20/11**, que é Consciência
> Negra, defendendo que *"Pix entra no próprio dia, inclusive feriado"*. Ela
> cortou: *"mas dia 20 a empresa não vai pagar né, se vence dia 20 ela vai
> pagar na segunda"*.
>
> **Eu estava confundindo o trilho com quem aperta o botão.** O Pix liquida
> 24/7 — mas quem manda o Pix é o financeiro da empresa que paga, e em feriado
> nacional ele está fechado. O que não para é a *liquidação*; o que para é o
> *pagador*. Por isso `entrada_do_titulo()` passou a rodar `proximo_util()`
> quando o vencimento do Pix cai em feriado, e os quatro títulos de 20/11
> (as três empresas do grupo + TAON) entram em **segunda 23/11**.
>
> **E O FIM DE SEMANA FOI JUNTO — ela confirmou em 21/12: *"dia 20, vai pro
> proximo dia util né porra"*, e em seguida *"pix de fim de semana nao cai no
> mesmo dia, cai no proximo dia util"*.** Ficou escrito aqui, em 19/11, que o
> argumento dela valia igual para um sábado e que era para **perguntar** antes
> de assumir. Perguntei, e a resposta fecha a regra:
>
> | FORMA | Quando o dinheiro entra |
> |---|---|
> | `PIX` e `TED` | no próprio dia **se for útil**; senão, no próximo dia útil |
> | `BOLETO` | próximo dia útil do vencimento **+ D+1**, pulando fim de semana |
>
> Ou seja, **Pix e TED viraram a mesma regra** (`proximo_util(venc)` nos dois),
> e a parte de fim de semana da decisão dela de 06/10 está desfeita. O que
> sobra daquela decisão é o que importava: **boleto não é Pix**, e tratar tudo
> como boleto jogava 42% do valor de outubro um dia para a frente.
>
> **O QUE DISPAROU A PERGUNTA, e é o caso que mostra o custo:** o
> `MEL - AGENCIA MKT` de **R$ 17.280,85** venceu no **sábado 20/12**. Pela
> regra velha ele caía no próprio sábado — só que **não existe previsão de
> sábado nem de domingo**, então ele não saiu em texto nenhum: a previsão de
> 21/12 foi enviada R$ 17.280,85 curta e teve de ser remandada
> (R$ 587.790,86 → **R$ 605.071,71**).
>
> **A LIÇÃO: título de fim de semana não é só "um dia deslocado" — ele SOME.**
> Com o Pix caindo no próprio sábado ou domingo, a parcela aponta para um dia
> que nunca é previsto, e nenhum aviso dispara. O boleto nunca teve esse furo
> porque o `proximo_util()` já o tirava do fim de semana. **Agora nenhuma forma
> tem.**
>
> **O mesmo vale para o consumo de colaboradores de 27/12** (domingo,
> R$ 31.412,45): entra na previsão de **segunda 28/12**. Era a pergunta que
> estava aberta desde 17/12, e esta regra a responde — **não perguntar de
> novo.**
>
> **Nada foi reprocessado para trás.** O `historico_previsao.csv` guarda o que
> foi mandado, e o que foi mandado com a regra velha fica como está.
>
> **E O MESMO 20/12 TINHA UM SEGUNDO TÍTULO QUE EU NÃO TINHA LANÇADO.** Ela
> mandou o print — *"tem DOIS DIA 20"* — e `EMPRESAS DO GRUPO · 2 empresas ·
> R$ 20.304,89` é o MEL de R$ 17.280,85 **mais o `INSTITUTO MESA VIVA`
> (59.472.218/0001-91) de R$ 3.024,04**, os dois em Pix. A previsão foi para
> **R$ 608.095,75**.
>
> **O MESA VIVA vem junto com o MEL todo dia 20**, e já estava na tabela em
> 20/10 e 20/11 — eu lancei o de dezembro pela metade. **Quando entrar título
> de `empresas do grupo`, conferir a linha de total do print contra a soma do
> que foi lançado**: ela é a única coisa ali que pega título faltando, e aqui
> fechava em R$ 20.304,89 na unha. Em 20/11 o grupo tinha **três** (MEL, MESA
> VIVA e HOLDING), então o número de empresas muda de mês para mês — é o total
> que confere, não a lista de cabeça.

> **A COLUNA `OBS` É A TAG QUE SAI NO TEXTO** (criada em 17/11, a pedido dela:
> *"Coloca na previsao e uma tag de 'reagendado de terça'"*). É uma nota curta
> por título; o script junta as notas distintas dos títulos que caem no dia e
> emenda na linha de a prazo:
>
> `· R$ 20.593,55 de vendas a prazo com vencimento em 18/11 (16 títulos) — reagendado de terça;`
>
> Serve para quando o dia foge do normal e quem lê precisa saber por quê —
> sem ela, R$ 20 mil a mais numa quinta não se explicam sozinhos. Coluna
> ausente ou vazia não muda nada, então as tabelas antigas continuam valendo.
>
> **REAGENDAMENTO SE FAZ MUDANDO O `VENCIMENTO`, não forçando a data de
> entrada.** Em 17/11 ela avisou que o recebimento **das lojas** (os 16 títulos
> `BG 05 · lojas`) seria pago na quarta 18/11, caindo na quinta 19/11. O certo
> é pôr `18/11/2026` no vencimento e deixar a regra do boleto fazer o D+1 —
> assim a conta continua saindo de uma regra só. Os 9 títulos de
> `empresas parceiras` do mesmo 16/11 **não** foram mexidos: ela falou só das
> lojas.
>
> **Consequência que não se conserta:** a previsão de 17/11 já tinha saído com
> os R$ 35.048,08 inteiros, então ela ficou **R$ 20.593,55 alta** na linha de
> a prazo. O `historico_previsao.csv` guarda o que foi mandado e **não é para
> reescrever** — quando o fechamento de 17/11 chegar, o a prazo vai aparecer
> curto nesse valor, e isso é reagendamento, não erro de modelo.

> **NÃO DAR BAIXA, NÃO COBRAR, NÃO PERGUNTAR SE PAGOU.** Decisão dela, 19/10:
> *"quem cuida se pagou ou não sou eu"*. Esta tabela é **só a programação** —
> o que entra em previsão, e nada mais. Título vencido que ficou para trás é
> **irrelevante**: ele nunca mais casa com uma data prevista, então não atrapalha
> número nenhum e **não vira assunto no chat**.
>
> O trabalho aqui é um só: **acrescentar o que ela mandar**. Nada de mover para
> `vendas_a_prazo_pagos.csv`, nada de listar o que está em aberto, nada de
> perguntar status.

> **NÃO PEDIR MAIS iKI E TAON — decisão dela, 21/12: *"nao precisa me pedir
> iki e taon mais ok"*.** Isso **desfaz a decisão de 13/10**, que me punha para
> cobrar os dois valores toda segunda. A cobrança semanal acabou: **não pedir,
> não lembrar, não listar como peça faltando** e não segurar o texto por causa
> deles.
>
> **O que NÃO mudou:** quando ela mandar título de iKI ou de TAON, ele entra na
> tabela como qualquer outro. Os dados dos dois continuam aqui para quando isso
> acontecer:
>
> | Cliente | CNPJ | Loja | Forma |
> |---|---|---|---|
> | IKI PRODUTOS ALIMENTICIOS LTDA | 51.757.765/0001-01 | BIGGS 07 | Pix |
> | TAON DELIVERY TECNOLOGIA LTDA | 33.292.501/0001-48 | TODAS | Pix |
>
> O consumo é semanal e o recebimento cai na **sexta seguinte ao fim do
> consumo** (consumo 05–11/10 → Pix em 16/10). A planilha dela traz as semanas
> futuras **zeradas**, e essas não entram, pela regra da linha zerada.
>
> **E isso explica o a prazo que vinha "acima da programação".** Em 07, 08, 11
> e 18/12 entrou a prazo sem nada previsto, e em 11/12 sobraram R$ 895,68 que
> eu atribuí à TAON não cobrada. Com a cobrança encerrada, **a tabela passa a
> ser só o que ela manda** — a prazo chegando sem previsão deixa de ser sinal
> de peça faltando e vira o normal. Não levantar isso de novo.
>
> O histórico da regra antiga: ela era decisão dela de 13/10, e em 15/12 ela já
> tinha respondido *"nao teve iki e taon"* para uma semana sem consumo.

> **A DATA DA SEXTA É A PROGRAMAÇÃO, NÃO A CERTEZA.** Em 10/11 ela cortou o
> título da iKI que eu tinha lançado para 19/11: *"iki ja pagou hoje, nao
> precisa incluir"* — pagou numa terça, nove dias antes da data programada.
> Quando ela avisar que um título já entrou, **tirar a linha e seguir**, sem
> perguntar nada: deixá-la no arquivo infla a previsão daquele dia, que é o
> único estrago que esta tabela consegue fazer.

> **O CONSUMO DE COLABORADORES É MENSAL, e também é minha tarefa cobrar.**
> Descoberto em 27/10, quando ela mandou o print e os três títulos não estavam
> na tabela. São **três linhas, uma por entidade**, todas em Pix e com o mesmo
> vencimento:
>
> | Título | Consumo 16/09 a 15/10 |
> |---|---:|
> | CONSUMO COLABORADORES RAGGA | R$ 14.243,53 |
> | CONSUMO COLABORADORES VESPA | R$ 6.965,69 |
> | CONSUMO COLABORADORES MEL | R$ 3.859,24 |
> | **Total** | **R$ 25.068,46** |
>
> O ciclo é **do dia 16 ao 15** e o recebimento cai por volta do **dia 27**.
> São R$ 25 mil — a maior parcela de a prazo do mês, e some da previsão se
> ninguém lembrar. **Pedir os três valores todo dia 16**, junto com a rodada
> daquele dia.
>
> Elas são exatamente as linhas que a regra da linha zerada manda deixar de
> fora **antes** do fechamento. O erro aqui foi tratar "fica de fora" como
> "esquece": a linha zerada não entra na previsão, mas **vira pergunta** quando
> o ciclo fecha.

Estado atual (atualizado em 13/10): **31 títulos, R$ 68.008,92**.

| Entra em | Títulos | Valor | |
|---|---:|---:|---|
| 13/10/2026 | 2 | R$ 2.102,20 | Pix · Cruciol R$ 300,00 + iKI R$ 1.802,20 (renegociada) |
| 16/10/2026 | 2 | R$ 1.753,34 | Pix · iKI R$ 1.183,80 + TAON R$ 569,54 (consumo 05–11/10) |
| **19/10/2026** | **23** | **R$ 40.591,09** | boletos do dia 16/10 (sexta → D+1 cai no sábado → segunda) |
| 20/10/2026 | 2 | R$ 21.722,59 | Pix |
| 30/10/2026 | 2 | R$ 1.839,70 | Pix |

Saíram da tabela em 13/10:

- **TAON R$ 503,40** — RECEBIDO em 09/10;
- **iKI R$ 1.802,20** de 08/10 — estava `A RECEBER` cinco dias depois do
  vencimento. Ela cobrou no mesmo dia e o cliente ficou de pagar em **13/10**;
  o título **voltou** para a tabela com a data nova. Foi a regra funcionando:
  tirar o vencido obrigou a cobrar, e a cobrança trouxe a data.
- **Evento Carrinho R$ 2.200,00** de 06/10 — *"NF 42. Evento será remarcado.
  Valor foi recebido e estornado em 06/10"*, e a planilha já mostra R$ 0,00.

> **ESTORNO NÃO É RECEBIMENTO.** O título do Evento Carrinho entrou e saiu no
> mesmo dia, então a previsão de 06/10 saiu R$ 2.200,00 alta. Quando a planilha
> trouxer valor **zerado com observação de estorno**, o título sai da tabela —
> não é caixa, é dinheiro que foi e voltou. Se o evento for remarcado, ele
> volta com data e valor novos.

**Fora da tabela, de propósito:**

- **UEL, R$ 1.208,30, TED** — ela não deu a data (“previsão: MONALISA”). Sem
  data o título não tem como entrar; cobrar a data e acrescentar a linha.
- **Permuta, R$ 3.324,23** — Alison Ceccotti (R$ 1.393,69) e HELP DESK
  (R$ 1.930,54). É troca, não é dinheiro.

Quando ela mandar títulos novos, acrescentar linhas no arquivo e commitar.

**O que entra e o que não entra** quando ela manda a planilha do B2B:

- entra o que está **A RECEBER com data futura** — é caixa que ainda vai cair;
- **não entra permuta** (HELP DESK, ALISON CECOTTI): é troca, não é dinheiro;
- **não entra linha zerada** (consumo de colaboradores antes do fechamento,
  cliente sem consumo no mês);
- **não entra o que já está RECEBIDO**, e o que está **VENCIDO ou A RECEBER com
  data passada fica de fora** até ela dar uma data nova — a parcela só entra no
  dia exato do vencimento, então uma data velha nunca mais apareceria.

**É boleto, então compensa em D+1 do pagamento** — e **vencimento em fim de
semana só é pago no próximo dia útil**. Ela confirmou isso em 21/09, com os
títulos que venceram no domingo 20/09: os clientes pagam na segunda e o
dinheiro cai na terça, então a parcela foi para 22/09 e não para 21/09.

A conta é `próximo dia útil do vencimento + A_PRAZO_COMPENSACAO`, pulando o
fim de semana de novo no fim — está em `entrada_do_boleto()`, e o intervalo
vive em `A_PRAZO_COMPENSACAO`, no topo de `gerar_relatorio.py`.

Cuidado para **não contar em dobro**: a venda a prazo já entrou na venda bruta
no dia da venda; o que entra aqui é o **caixa** na compensação. São coisas
diferentes, e é por isso que `VENDA A PRAZO` não está em `CARTAO_E_PIX`.

## FERIADO NÃO LIQUIDA NADA — e agora o script sabe disso

**Feriado é igual a domingo:** cartão, boleto e voucher não caem. O que estava
marcado para ele **acumula para o próximo dia útil**.

Isso custou um erro em 13/10/2026. Ela mandou o bloco **09 a 12/10** (sexta a
segunda) numa terça, e eu li a segunda como dia normal: concluí que sexta,
sábado e domingo tinham liquidado em 12/10 e que a previsão da terça devia sair
só da segunda, R$ 158.002,08. **Errado** — 12/10 foi Nossa Senhora Aparecida,
não caiu nada, e os quatro dias acumularam para 13/10. Ela corrigiu. O bloco
inteiro estava certo desde o começo.

**A regra completa do bloco único:** ele vale quando **todos os dias dele
liquidam no mesmo dia previsto**. Isso acontece no bloco normal de segunda
(sexta + sábado + domingo → segunda) **e** quando um feriado emenda. Só não vale
se houver um dia útil de liquidação no meio do bloco — aí a entrada prevista sai
de `--dia <último dia útil>`, com `--mes-anterior` filtrado no mesmo dia, senão o
voucher D+30 também sai somado.

`FERIADOS` vive no topo de `gerar_relatorio.py`, com os nacionais de 2026 e
01/01/2027, e `dia_parado()` trata feriado igual a fim de semana dentro de
`proximo_util()`. **Feriado municipal (Londrina, Maringá) ainda não está lá** —
acrescentar quando ela confirmar quais param a liquidação.

> **O arrasto parado em cima do feriado.** Antes dessa correção, a madrugada de
> 08/10 (R$ 8.944,11) foi datada para 12/10 porque `proximo_util()` só pulava
> fim de semana. Como nada foi previsto para o feriado, aquela linha ficaria
> parada para sempre — **o script nunca olha para trás**. As linhas foram
> redatadas para 13/10 na mão e entraram na previsão de hoje, R$ 8.840,79
> líquidos. Com `FERIADOS` no lugar, isso não se repete.

## Conferências que o script já faz

- A soma antes e depois do agrupamento tem de ser idêntica (erro se divergir).
- Avisa se alguma forma de `GRUPOS` não apareceu no PDF do dia.
- Imprime o total de cada dia para bater com o rodapé do PDF.
- Avisa quando o período do mês anterior tem número de dias diferente do atual
  (aí o voucher D+30 sai desproporcional).
- Mostra os vencimentos da tabela, com a data em que cada um entra (D+1),
  quando nenhum boleto compensa na data prevista.

Se o PDF vier sem nenhum dia reconhecido, o layout do Cloud Commerce mudou —
conferir `ROW_RE` e `DAY_RE`.

## Ambiente

- `pdfplumber` para ler o PDF. Se der `ModuleNotFoundError: _cffi_backend`,
  rodar `pip install --force-reinstall cffi`.
- Chromium para o PNG (usa `/opt/pw-browsers/chromium-1194/chrome-linux/chrome`
  ou o que estiver no PATH; dá para apontar com `CHROME_PATH`). Sem Chromium o
  script salva `vendas_card.html` em vez do PNG.
- `pillow` (opcional) para recortar a sobra branca do print.

# Envio 2 — entradas do dia (recebimento real)

Quando ela passar os valores que entraram:

```bash
python3 gerar_entradas.py --data 04/09/2026 --previsao 110000 \
    --pix 24739.28 --debito 44730.61 --credito 46217.25 \
    --voucher 6730.53 --a-prazo 1045.86 --saida saida
```

Ou com `--dados recebimentos.json`:

```json
{
  "data": "04/09/2026",
  "previsao": 110000.00,
  "recebido": {"PIX": 24739.28, "Débito": 44730.61, "Crédito": 46217.25,
               "Voucher": 6730.53, "A prazo": 1045.86},
  "total_informado": 128115.36
}
```

Formas disponíveis, na ordem em que saem no texto: `--pix`, `--debito`,
`--credito`, `--voucher`, `--a-prazo`, `--dinheiro`, `--online`. Só as que forem
passadas aparecem na mensagem.

## Regras do envio 2

1. **`--previsao` é a previsão que foi mandada para aquele dia** no envio 1 —
   não recalcular por outro caminho. Sem ela o script para: comparar
   recebimento com uma previsão inventada é pior do que não mandar nada.
2. **O `VALOR RECEBIDO` é sempre a soma das formas.** Nunca digitar um total à
   parte. Se ela informar um total, passar em `--total-informado`: o script
   confere e avisa se não fechar, mas o texto sai com a soma.
3. O tom muda sozinho conforme o resultado: acima da previsão sai `✅` +
   `🟢 ... ACIMA` + 🚀 no resumo; abaixo sai `⚠️` + `🔴 ... ABAIXO` e um resumo
   sem comemoração; empate sai `⚪ EM LINHA COM A PREVISÃO`.
4. **Sempre reportar no chat** a diferença entre previsto e recebido, e por
   forma quando der, para ela ver de onde veio o desvio.

## Sobre o exemplo de 04/09

Os valores daquele modelo **não são reais** — ela confirmou que era só para
mostrar o formato. Por isso a soma das formas (R$ 123.463,53) não fechava com
o total do texto (R$ 128.115,36). Não é para caçar essa diferença.

A trava do `--total-informado` continua valendo para os envios de verdade: se
a soma não fechar com o total que ela passar, avisar antes de mandar.

# Afinar a previsão — o caderno de previsto × realizado

**Pedido dela em 04/11:** *"vamos precisar tentar afinar um pouco mais a
previsão. vou compartilhando o realizado, pra gente ver onde que pode estar
furando"* — e, no mesmo dia, *"fica uns dias avaliando e daqui 7 dias a gente
movimenta alguma mudança"*.

**Então: NÃO mexer em modelo nem em taxa até ~11/11.** O trabalho até lá é
juntar dado e medir. Dois cadernos:

| Arquivo | Quem escreve | O que tem |
|---|---|---|
| `historico_previsao.csv` | o script, toda rodada | `DATA;PARCELA;PREVISTO`, uma linha por forma, com os mesmos números do texto |
| `historico_realizado.csv` | eu, quando ela manda o fechamento | `DATA;PARCELA;REALIZADO` |

As parcelas usam os nomes do fechamento de caixa dela (`credito`, `debito`,
`pix`, `voucher`, `ifood`, `a_prazo`, `total`), para casar direto. Rodar o
mesmo dia duas vezes regrava. Flags: `--historico-previsao` e
`--sem-historico-previsao`.

## O que o primeiro dia (03/11) mostrou

Previsto R$ 590.325,07 × realizado R$ 582.791,60 — **1,28% abaixo**. Mas o
total esconde dois erros grandes em sentidos opostos:

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| Crédito | 225.460,81 | 222.239,75 | −1,43% |
| Débito | 223.259,23 | 218.678,26 | −2,05% |
| **Pix** | 103.900,12 | 92.930,52 | **−10,56%** |
| **Voucher** | 37.704,90 | 48.393,07 | **+28,35%** |

**Pix e voucher erraram pelo MESMO motivo: o bloco único não vale para eles.**
O bloco foi desenhado para o cartão, que é D+1 — e o cartão de fato ficou
dentro de 2%. Pix e voucher têm calendário próprio:

- **Pix é D+0.** O Pix de sexta 30/10 caiu na própria sexta, não na terça. E o
  Pix da própria terça 03/11 caiu em 03/11. Testando contra o caderno:
  **31/10 + 01/11 + 02/11 + 03/11 = R$ 91.424,83** contra R$ 92.930,52
  realizados — **R$ 1.505,69 de diferença (1,6%)**, contra os R$ 10.465,08
  (11,3%) do bloco que eu usei. É exatamente o modelo `--pix-d0`, que ela
  desligou em 30/09.
- **Voucher é D+30 com fim de semana — CONFIRMADO em 05/11.** 30/09 + 30 dias
  = 30/10, sexta, e caiu na sexta. O que caiu na terça foi o D+30 de **01/10,
  02/10, 03/10 e 04/10** (sábado 31/10, domingo 01/11 e o feriado 02/11
  acumulando). Com o 04/10 na mão:

  | | |
  |---|---:|
  | 01/10 + 02/10 + 03/10 + 04/10, bruto | R$ 52.918,38 |
  | −6,90% | R$ 49.267,01 |
  | **Realizado em 03/11** | **R$ 48.393,07** |
  | diferença | +R$ 873,94 (**1,81%**) |

  Contra os 28,35% de erro do que eu mandei. **A regra do voucher é a data de
  liquidação, não o espelho do período.**

  > **E sobra uma taxa implícita de 8,55%**, acima dos 6,90% de `TAXA_VOUCHER`.
  > Pode ser a taxa real das operadoras, pode ser um pedaço que caiu noutro
  > dia. **Uma amostra só — não mexer em `TAXA_VOUCHER` por causa disso.**

  > **CONSEQUÊNCIA PARA O DIA SEGUINTE:** 05/10 + 30 = 04/11 e 06/10 + 30 =
  > 05/11. Ou seja, o voucher de 05/11 deveria sair de **06/10**, e não do
  > 04/10 que `um_mes_antes()` aponta — o 04/10 já caiu em 03/11. Faltam
  > **05/10, 06/10 e 07/10** no caderno para medir isso.

**Crédito e débito ficaram dentro da faixa**, mas a dedução implícita foi
**3,78% no crédito e 2,81% no débito**, contra os 2,38% e 0,77% parametrizados.
Débito a 2,8% não é taxa — nenhuma bandeira cobra isso. Tem cara de volume ou
prazo (parcelado, estorno, parte liquidando depois), não de alíquota. **Medir
nos próximos dias antes de mexer em `TAXAS`.**

> **UMA AMOSTRA SÓ, e um bloco de quatro dias emendado em feriado** — o pior
> caso possível para o modelo de bloco. Um dia normal pode não mostrar nada
> disso. É por isso que ela pediu uma semana.

## O segundo dia (04/11): um dia normal, e o retrato muda

Previsto R$ 452.149,84 × realizado R$ 460.355,19 — **1,93% acima**, para o
outro lado do dia anterior.

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| iFood | 356.620,33 | 357.062,33 | **+0,12%** |
| Crédito | 32.256,75 | 35.587,38 | **+10,33%** |
| Débito | 34.084,86 | 32.332,77 | −5,14% |
| Pix | 15.635,91 | 16.545,49 | +5,82% |
| Voucher | 13.551,99 | 15.920,64 | +17,48% |

**A DESCOBERTA DO DIA: a soma de crédito + débito é MUITO mais estável que
cada perna.** Dois dias, o mesmo padrão:

| Dia | Crédito | Débito | **Soma** |
|---|---:|---:|---:|
| 03/11 | −1,43% | −2,05% | **−1,74%** |
| 04/11 | +10,33% | −5,14% | **+2,38%** |

Em 04/11 as duas pernas erraram 10% e 5% em sentidos opostos e a soma ficou em
2,4%. **Isso não é taxa — é classificação.** Alguma coisa que o Cloudfy conta
como débito o banco credita como crédito, ou vice-versa (parcelado é o
suspeito óbvio). Mexer em `TAXAS` não conserta: o dinheiro está lá, só na
linha errada.

> **A hipótese das taxas de 3,78% e 2,81% de 03/11 cai por terra com isso.**
> Era dedução implícita calculada perna a perna, e a perna não é confiável.
> **Medir sempre crédito + débito junto.**

**O iFood com número real acertou por R$ 442,00 (0,12%)** — e o empréstimo
saiu inteiro, R$ 27.339,36 nas saídas do dia.

**O voucher continua sem explicação.** Nem o 04/10 que eu usei (R$ 6.765,54)
nem o 05/10 do D+30 (R$ 9.405,10) chegam perto dos R$ 15.920,64 realizados —
o realizado é maior que o **bruto** vendido em qualquer um dos dois dias
sozinho. Se for D+30 de 05/10 **mais** 06/10, o 06/10 teria de valer ~R$ 7.000
brutos, o que é plausível para uma terça. **Faltam 06/10 e 07/10 no caderno
para fechar isso.**

## O terceiro dia (05/11): o Pix fecha a questão

Previsto R$ 90.626,17 × realizado R$ 104.281,43 — **15,07% acima**, e dessa vez
dá para apontar o dedo em duas linhas.

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| Crédito | 35.089,12 | 34.524,31 | −1,61% |
| Débito | 32.374,42 | 31.807,85 | −1,75% |
| **Pix** | 16.397,09 | 23.119,62 | **+41,00%** |
| **Voucher** | 6.765,54 | 11.729,65 | **+73,37%** |

**A soma do cartão fechou em −1,68%** — terceiro dia dentro de 2,4%:

| Dia | Crédito | Débito | **Soma** |
|---|---:|---:|---:|
| 03/11 | −1,43% | −2,05% | **−1,74%** |
| 04/11 | +10,33% | −5,14% | **+2,38%** |
| 05/11 | −1,61% | −1,75% | **−1,68%** |

**O PIX: TRÊS DE TRÊS PARA O D+0.** Em 05/11 o modelo de hoje (Pix da véspera)
errou **+41,00%**, e o Pix vendido no próprio dia erra **+1,93%**:

| Dia previsto | Modelo de hoje (Pix da véspera) | Pix vendido no próprio dia (D+0) |
|---|---:|---:|
| 03/11 (bloco) | +11,3% | **+1,6%** |
| 04/11 | +5,82% | **+5,31%** |
| 05/11 | **+41,00%** | **+1,93%** |

O 05/11 é o caso limpo: o Pix saltou de R$ 15.710,84 na quarta para
R$ 22.682,77 na quinta, 44% em um dia, e um modelo que olha para ontem não
tem como acompanhar isso.

> **A RESSALVA QUE IMPORTA: esse teste usa o Pix REAL do dia**, que de manhã
> ainda não foi vendido. Ligar o `--pix-d0` troca o erro de calendário pelo
> erro do estimador, medido em **~2% em dia normal** e 23,7% no sábado atípico.
> Pelos três dias, ainda assim compensa — mas o ganho é menor que a tabela
> acima sugere.

**O voucher ficou pior, não melhor.** Realizado R$ 11.729,65 implica
**R$ 12.598,98 brutos** num dia só — e o D+30 de 05/11 seria o 06/10, uma
terça. As terças do caderno vendem R$ 4.400 a R$ 7.300 de voucher, e o maior
voucher de um dia em todo o caderno é R$ 15.968,30 (sexta 02/10). **Não cabe
em um dia:** mais de um dia caiu junto, o que casa com a transição de 30 para
15 dias do Decreto 12.712/2025 (ver adiante) ou com pagamento em lote semanal.

## O VOUCHER, com o caderno completo (09/11): nenhuma taxa explica

Em 09/11 chegaram **06/10, 07/10 e 08/10** e o buraco de outubro fechou —
**62 dias**, 08/09 a 08/11 sem falha. Com isso dá para mapear dia a dia quem
liquida quando, pela regra D+30 com fim de semana e feriado:

| Data | Venda que liquida nela | Bruto vendido | Realizado |
|---|---|---:|---:|
| 03/11 | 01, 02, 03 e 04/10 | R$ 52.918,38 | R$ 48.393,07 |
| 04/11 | 05/10 | R$ 10.102,15 | R$ 15.920,64 |
| 05/11 | 06/10 | R$ 8.292,30 | R$ 11.729,65 |
| **Soma** | | **R$ 71.312,83** | **R$ 76.043,36** |

**O realizado é 6,63% MAIOR que o BRUTO vendido nos dias que liquidam ali.**
Nenhuma taxa explica isso — taxa só tira. Ou cai mais dia do que o D+30
prevê (a transição de 30 para 15 dias do Decreto 12.712/2025), ou a operadora
paga em lote, sem casar com a data da venda.

**O que isso já custou:** nesses três dias eu previ R$ 58.022,43 e entraram
R$ 76.043,36 — **R$ 18.020,93 a menos, 23,70% abaixo**. É o maior erro
sistemático do modelo inteiro, bem maior que o do Pix.

**Duas coisas estão erradas ao mesmo tempo**, e por isso nenhum ajuste de uma
só fecha:

1. **A `TAXA_VOUCHER` de 6,90% está alta demais.** O teto legal virou 3,6%, e
   o realizado passando do bruto confirma que a dedução de hoje é muito menor.
2. **A janela de dias não é só D+30.** Está chegando dinheiro de dia que a
   regra não aponta.

> **NÃO AJUSTAR UM SEM O OUTRO, e não ajustar por tentativa.** Eu já tentei
> encaixar 05/10, 05/10+06/10, 06/10 e 07/10 em 04 e 05/11: nenhum fecha, e
> ficar procurando a combinação que bate é o mesmo ajuste circular que já deu
> errado na taxa do iFood. **O que resolve é o extrato de uma operadora com a
> data da venda ao lado da data do crédito** — uma só já serve.

> **A interoperabilidade (07/11) ainda não apareceu na venda.** A fatia do
> voucher em 07/11 foi 2,82% e em 08/11 2,61%, dentro da faixa normal de
> sábado (2,15% a 4,51%) e domingo (1,76% a 4,35%). Dois dias é pouco, mas por
> enquanto não há efeito de volume para contar.

## A MIGRAÇÃO DO VOUCHER PARA D+15 (10/11) — o modelo mudou

Pergunta dela em 10/11: *"vamos mudar os voucher pra 15 dias? como fazemos essa
migração?"*. A resposta saiu do caderno, e **não é trocar 30 por 15**.

**O que o realizado mostra.** Com um único parâmetro — uma **data de corte**,
antes dela a venda paga em 30 dias, depois em 15 — os quatro dias medidos
ficam assim:

| Dia | Previsto pelo corte | Realizado | |
|---|---:|---:|---:|
| 03/11 | 49.267,01 | 48.393,07 | **+1,81%** |
| 04/11 | 16.200,22 | 15.920,64 | **+1,76%** |
| 05/11 | 11.853,13 | 11.729,65 | **+1,05%** |
| 06/11 | 13.008,53 | 24.369,70 | **−46,62%** |

O corte que minimiza o erro é **19/10/2026**, e o mínimo é **agudo**: em 19/10
o erro absoluto total é R$ 12.638, em 18/10 sobe para R$ 16.416 e em 20/10 para
R$ 18.874. Não é um ajuste com graus de liberdade sobrando — é um parâmetro só,
com um fundo de poço visível.

**Por que as duas pernas convivem.** Encurtar o prazo cria uma janela em que
chegam os dois fluxos: as vendas antigas completando 30 dias e as novas
completando 15. Com corte em 19/10, a janela é **03/11 a 18/11** — a última
venda de 30 dias (19/10) cai em 18/11, e **de 19/11 em diante só existe a perna
de 15**. Isso é automático: não há segunda mudança a fazer no script.

**O que mudou no código:**

- `liquida_voucher_em(venda)` e `vendas_do_voucher(dia_previsto)`, com
  `VOUCHER_PRAZO = 30`, `VOUCHER_PRAZO_NOVO = 15` e
  `VOUCHER_CORTE = 19/10/2026` no topo do script;
- o voucher passa a sair do **caderno pela data de liquidação**, não mais do
  espelho do período. `um_mes_antes()` e `alvos_do_voucher()` continuam no
  arquivo, mas só servem ao modelo antigo;
- **`--mes-anterior` deixou de ser a fonte do voucher.** Quando vier, o arquivo
  ainda entra no caderno (e o script diz isso no console), mas o voucher sai do
  caderno. Com 63 dias contínuos (08/09 a 09/11), ele cobre as duas pernas sem
  ela mandar nada;
- `--voucher-espelho` volta ao modelo antigo inteiro, e `--voucher-corte
  dd/mm/aaaa` move a data de corte.

Medido na rodada de 09/11: o voucher de 10/11 sai de **11/10 (D+30) + 26/10
(D+15)**, R$ 9.264,15 contra os R$ 8.869,28 do espelho (10/10). Diferença de
R$ 394,87 — pequena naquele dia porque as duas pernas eram parecidas, mas em
04 e 05/11 o modelo antigo errou 17% e 73%.

> **O 06/11 CONTINUA SEM EXPLICAÇÃO**, e isso é parte da resposta, não um
> detalhe. Realizado R$ 24.369,70 contra R$ 13.008,53 das duas pernas somadas.
> Rodei a varredura de janelas consecutivas que dariam esse valor e ela devolve
> **mais de dez combinações plausíveis** entre lag 6 e lag 56 — é exatamente o
> ajuste circular que já deu errado na taxa do iFood. **Não escolher uma.**

> **A TAXA NÃO FOI MEXIDA JUNTO, de propósito.** Com `TAXA_VOUCHER = 6,90%` o
> modelo do corte fecha os três dias em ~1,7%. Mas o teto legal do Decreto
> 12.712/2025 é **3,6%** — se ele já estiver valendo, o ajuste é coincidência
> de dois erros que se anulam (prazo errado para menos, taxa errada para mais).
> Mexer nos dois ao mesmo tempo é perder a única régua que eu tenho.
> **O que resolve é o extrato de uma operadora com a data da venda ao lado da
> data do crédito** — uma só já serve.

### O quinto dia (09/11) muda a leitura: o corte acerta no ACUMULADO, erra no DIA

O fechamento de 09/11 chegou em 11/11 e é a primeira **segunda** medida. O
modelo do corte, que tinha fechado 03, 04 e 05/11 em ~1,5%, estourou:

| Dia | Corte (líq. a 6,90%) | Realizado | |
|---|---:|---:|---:|
| 03/11 ter | 49.267,01 | 48.393,07 | +1,81% |
| 04/11 qua | 16.200,22 | 15.920,64 | +1,76% |
| 05/11 qui | 11.853,13 | 11.729,65 | +1,05% |
| **06/11 sex** | 13.008,53 | 24.369,70 | **−46,62%** |
| **09/11 seg** | 41.987,40 | 29.162,41 | **+43,98%** |
| **Soma** | **132.316,29** | **129.575,47** | **+2,12%** |

**Os dois erros grandes quase se anulam** — R$ 11.361,17 a menos na sexta e
R$ 12.824,99 a mais na segunda. Não é um modelo errado: é **dinheiro no dia
errado**. O que a regra joga para a segunda (fim de semana acumulando pelo
`proximo_util()`) chega, pelo menos em parte, já na **sexta**.

**No acumulado de cinco dias o corte fecha em +2,12%**, contra **−30,08%** do
espelho (R$ 90.600,36 previstos contra R$ 129.575,47). Por isso o modelo novo
fica — mas com a ressalva que importa para quem lê o número do dia:

> **A LINHA DO VOUCHER DE UM DIA PODE ERRAR ±45%, mesmo com o modelo certo.**
> No dia 09/11 o modelo antigo por acaso errou menos (−20,54% contra +43,98%).
> Isso não é motivo para voltar atrás: no acumulado o antigo erra 30% e sempre
> para baixo, enquanto o novo erra ~2% e oscila. Mas **dizer no chat**, quando
> o dia for sexta ou segunda, que a linha do voucher pode estar deslocada.

> **NÃO SAIR CAÇANDO QUAL DIA MOVER.** O ajuste "tirar R$ 12,2 mil de bruto da
> segunda e pôr na sexta" tem combinação demais que encaixa — é o mesmo ajuste
> circular de sempre. O que resolve continua sendo o **extrato da operadora
> com a data da venda ao lado da data do crédito**.

**O Pix: cinco de cinco para o D+0.**

| Dia previsto | Modelo de hoje | Pix vendido no próprio dia |
|---|---:|---:|
| 03/11 | +11,3% | **+1,6%** |
| 04/11 | +5,82% | **+5,31%** |
| 05/11 | +41,00% | **+1,93%** |
| 06/11 | +42,06% | **−7,59%** |
| 09/11 | +12,74% | **−5,76%** |

Em 09/11 o modelo de hoje errou +12,74% (R$ 87.871,38 contra R$ 77.942,11) e o
Pix vendido em 07, 08 e 09/11 erra −5,76%. **O D+0 ganha nos cinco dias.**

**E o cartão fechou em +1,03%** — quinto dia dentro de 2,4%, com as duas pernas
agora juntas (+0,51% crédito, +1,51% débito). A soma crédito + débito é a
medida confiável, e ela já tem cinco dias de −1,74% a +2,38%.

### O sexto dia (10/11): a terça do voucher sai BAIXA, e o estorno infla o total

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| Crédito | 31.958,60 | 33.432,73 | −4,41% |
| Débito | 37.786,04 | 36.832,58 | +2,59% |
| **soma do cartão** | **69.744,64** | **70.265,31** | **−0,74%** |
| Pix | 20.251,47 | 18.886,14 | +7,23% |
| Voucher (espelho) | 8.869,28 | 11.260,09 | −21,23% |

**Sexto dia do cartão somado dentro de 2,4%** — a série é −1,74% · +2,38% ·
−1,68% · −0,25% · +1,03% · −0,74%. Essa é a medida que presta.

**O voucher saiu BAIXO numa terça**, que era justamente o dia em que o corte
vinha acertando. O modelo do corte daria R$ 9.264,15 (**−17,73%**) e o espelho
deu −21,23% — os dois para baixo. É o terceiro sentido diferente em quatro
dias (sexta baixo, segunda alto, terça baixo), o que reforça que **o problema é
a data de liquidação, não a taxa**.

**Pix: o D+0 ganha o sexto dia, mas de pouco** — +4,37% contra +7,23% do modelo
de hoje. Num dia em que a venda de Pix quase não mexeu, os dois modelos quase
empatam; o ganho do D+0 aparece é nos dias de salto.

### O sétimo dia (11/11): o modelo do corte se sustenta no acumulado

Previsto R$ 542.910,50 × realizado R$ 553.054,98 — **1,87% acima**, e as
quatro linhas fecharam bem:

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| iFood (número real do quadro) | 441.796,59 | 444.715,52 | **−0,66%** |
| Crédito | 35.049,63 | 36.195,40 | −3,17% |
| Débito | 36.539,71 | 35.611,02 | +2,61% |
| **soma do cartão** | **71.589,34** | **71.806,42** | **−0,30%** |
| Pix | 18.387,22 | 21.652,58 | −15,08% |
| Voucher | 11.137,35 | 13.373,88 | −16,72% |

**O VOUCHER, com sete dias medidos, fecha o acumulado em −0,97%:**

| Dia | Corte (líq. a 6,90%) | Realizado | | Sai de |
|---|---:|---:|---:|---|
| 03/11 ter | 49.267,01 | 48.393,07 | +1,81% | 01–04/10 |
| 04/11 qua | 16.200,22 | 15.920,64 | +1,76% | 05/10 + 20/10 |
| 05/11 qui | 11.853,13 | 11.729,65 | +1,05% | 06/10 + 21/10 |
| 06/11 sex | 13.008,53 | 24.369,70 | −46,62% | 07/10 + 22/10 |
| 09/11 seg | 41.987,40 | 29.162,41 | +43,98% | 08–10/10 + 23–25/10 |
| 10/11 ter | 9.264,15 | 11.260,09 | −17,73% | 11/10 + 26/10 |
| 11/11 qua | 11.137,35 | 13.373,88 | −16,72% | 12/10 + 27/10 |
| **SOMA** | **152.717,79** | **154.209,44** | **−0,97%** | |

**Sete dias, menos de 1% de erro acumulado.** O modelo do corte está certo no
agregado; o que continua errado é **em que dia** cada pedaço cai. O espelho,
no mesmo recorte, erraria ~30% e sempre para baixo.

> **A LEITURA DO DIA A DIA, agora com sete pontos:** três dias ~+1,5%, uma
> sexta −47%, uma segunda +44%, duas terças/quartas −17%. **Não há um padrão
> de dia da semana** — o que havia parecido "sexta baixo, segunda alto" já não
> se sustenta com as duas quartas-feiras baixas. Continuar avisando no chat que
> a linha do voucher de um dia tem ±45% de folga, e **não ajustar nada por
> causa de um dia**.

**O Pix: sete de sete para o D+0.** Em 11/11 o modelo de hoje errou −15,08% e o
Pix vendido no próprio dia erra **−2,98%**.

**E o cartão somado: sétimo dia dentro de 2,4%** (−0,30%). A série completa é
−1,74% · +2,38% · −1,68% · −0,25% · +1,03% · −0,74% · −0,30%.

**O iFood com o número real do quadro acertou por 0,66%** — segunda vez que a
linha da quarta fecha abaixo de 1% quando o retido vem do portal.

> **OS R$ 87.404,25 ERAM DO EMPRÉSTIMO DE 80K, NÃO DO IFOOD — correção.** O
> fechamento de 11/11 traz `Empréstimos: R$ 87.404,25` nas saídas, no mesmo dia
> em que ela disse que o de 80k acabou. É exatamente o número que eu tinha
> registrado como exemplo do *"conforme caixa disponível"* do empréstimo do
> iFood, a partir do aviso dela em 13/10. **Estava no bloco errado:** a parcela
> do iFood é R$ 40.758,73 e nunca foi 87 mil. A regra do "pode sair picado"
> continua valendo (ela está na programação do iFood, escrita por ela), mas o
> exemplo é de outro empréstimo — e esse já acabou.

> **ARMADILHA DO FECHAMENTO: estorno entra nas DUAS pontas e infla a
> comparação.** Em 10/11 um `Royalties R$ 8.500,00` apareceu nas entradas
> (*"pagamento indevido da Reti - estornado"*) e os mesmos R$ 8.500,00 nas
> saídas. O dia fecha igual, mas o `Realizado` de R$ 115.622,09 contra um
> previsto de R$ 98.865,39 vira +16,95% — quando **sem o estorno são
> R$ 107.122,09, ou +8,35%**. Mesma lição do Evento Carrinho em 06/10:
> **estorno não é recebimento.** Ao comparar previsto × realizado, tirar o que
> entrou e saiu no mesmo dia, e dizer isso no chat.






### O oitavo dia (19/11): a véspera de feriado quebra TRÊS linhas de uma vez

Previsto R$ 112.678,14 × realizado R$ 140.959,79 — **+25,10%**, a maior sobra da
série. E não é a BIGG'S 07: a previsão de 19/11 sai da venda de **18/11**, que
ainda tinha 17 filiais, e o voucher sai do caderno de outubro/novembro, quando
a loja também estava no Cloudfy.

| Forma | Previsto | Realizado | | Peso na sobra |
|---|---:|---:|---:|---:|
| Crédito | 35.033,74 | 38.789,05 | +10,72% | +3.755,31 |
| Débito | 33.584,96 | 35.989,07 | +7,16% | +2.404,11 |
| **soma do cartão** | **68.618,70** | **74.778,12** | **+8,98%** | +6.159,42 |
| Pix | 16.242,37 | 25.834,60 | +59,06% | +9.592,23 |
| **Voucher** | 7.223,52 | 20.582,22 | **+184,93%** | **+13.358,70** |
| A prazo | 20.593,55 | 19.689,85 | −4,39% | −903,70 |
| Não operacional | — | 75,00 | | +75,00 |

**O CARTÃO SOMADO SAIU DA FAIXA PELA PRIMEIRA VEZ EM OITO DIAS.** A série é
−1,74% · +2,38% · −1,68% · −0,25% · +1,03% · −0,74% · −0,30% · **+8,98%**. E
parte disso tem nome: a **madrugada de 18/11** (crédito R$ 2.420,02 + débito
R$ 1.547,98 líquidos) foi datada para 20/11, que é feriado, e de lá para 23/11
pelo `proximo_util()`. **Se ela caiu em 19/11 mesmo**, o erro do cartão cai de
+8,98% para **+3,02%** — ainda fora da faixa, mas perto.

**O VOUCHER: 19/11 É O PRIMEIRO DIA DO REGIME DE UMA PERNA SÓ, e ele errou
+185%.** Pelo corte de 19/10, a última venda de 30 dias (19/10) caiu em 18/11, e
de 19/11 em diante só existiria o D+15. O modelo apontou só o **04/11**
(R$ 7.223,52 líquidos) e entraram R$ 20.582,22.

> **A HIPÓTESE QUE EXPLICA AS TRÊS LINHAS DE UMA VEZ: véspera de feriado
> antecipa.** O que cairia no feriado 20/11 pode ter sido creditado em 19/11, em
> vez de empurrado para 23/11 como o `proximo_util()` assume. Isso explicaria o
> voucher, o Pix e o pedaço de madrugada do cartão ao mesmo tempo, com **um
> mecanismo só**, e não com um parâmetro ajustado.
>
> **MAS NÃO ESCOLHER A COMBINAÇÃO.** As candidatas do voucher span de −22% a
> +185%:
>
> | Pernas | Líquido | Erro |
> |---|---:|---:|
> | só 04/11 (o que mandei) | 7.223,52 | +184,93% |
> | 04/11 + 05/11 (o D+15 do feriado) | 15.560,00 | +32,28% |
> | 20/10 + 04/11 (as duas pernas) | 14.018,63 | +46,82% |
> | 20/10 + 21/10 + 04/11 + 05/11 | 26.488,11 | −22,30% |
>
> É o mesmo ajuste circular de sempre. **O teste limpo é o fechamento de 23/11**:
> se a antecipação é real, o voucher de hoje tem de vir BAIXO, porque o
> R$ 35.355,95 que o modelo mandou para hoje (05 a 08/11) já teria vindo em
> parte na véspera do feriado.

**O PIX: OITAVO DIA SEGUIDO PARA O D+0.** O modelo de hoje errou +59,06%; o Pix
vendido no próprio 19/11 erra **−7,23%** com a BIGG'S 07 dentro
(R$ 27.848,91) e **+2,79%** só com o Cloudfy (R$ 25.133,41). Curioso que o de
fora feche melhor — pode ser que o Pix do PDV novo ainda não caia na mesma
conta, mas **é um dia só**.

### Os cinco fechamentos que faltavam chegaram (23/11): 13 dias contíguos

Ela mandou 12, 13, 16, 17 e 18/11 de uma vez, e com isso a janela **03 a 19/11
ficou inteira em dia útil**. É a primeira vez que o acumulado do voucher pode
ser somado de verdade.

| Dia | | Cartão somado | Voucher pelo corte | Voucher real | |
|---|---|---:|---:|---:|---:|
| 03/11 | ter | −1,74% | 49.267,01 | 48.393,07 | −1,77% |
| 04/11 | qua | +2,38% | 16.200,22 | 15.920,64 | −1,73% |
| 05/11 | qui | −1,68% | 11.853,13 | 11.729,65 | −1,04% |
| 06/11 | sex | −0,25% | 13.008,53 | 24.369,70 | **+87,34%** |
| 09/11 | seg | −1,02% | 41.987,40 | 29.162,41 | **−30,54%** |
| 10/11 | ter | +0,75% | 9.264,15 | 11.260,09 | +21,54% |
| 11/11 | qua | +0,30% | 11.137,35 | 13.373,88 | +20,08% |
| 12/11 | qui | −2,90% | 10.364,44 | 9.878,00 | −4,69% |
| 13/11 | sex | +0,95% | 13.343,68 | 26.388,84 | **+97,76%** |
| 16/11 | seg | −1,24% | 55.648,91 | 43.072,24 | **−22,60%** |
| 17/11 | ter | +1,45% | 13.300,11 | 19.460,85 | +46,32% |
| 18/11 | qua | +0,12% | 11.756,62 | 14.055,50 | +19,55% |
| 19/11 | qui | **+8,98%** | 7.223,52 | 20.582,22 | **+184,93%** |
| **SOMA** | | | **264.355,06** | **287.647,09** | **+8,81%** |

**O CARTÃO SOMADO É A LINHA QUE PRESTA, e agora com 13 dias:** erro médio
absoluto de **1,83%**, ou **1,23%** sem o 19/11. Doze dos treze dias ficam
dentro de 2,9%, e o único fora é a véspera de feriado. Isso fecha a questão —
a soma crédito + débito é confiável e não precisa de ajuste.

**O iFood de 18/11, com o número real do quadro, errou −0,40%** — terceira vez
abaixo de 1% quando o retido vem do portal.

> **A SEXTA É O DIA QUE VAZA, e a segunda é onde ele deveria estar.** Com dois
> pontos de cada, o padrão é consistente e quase se anula em reais:
>
> | | Corte | Realizado | Diferença |
> |---|---:|---:|---:|
> | as 2 sextas | 26.352,21 | 50.758,54 | **+24.406,33** |
> | as 2 segundas | 97.636,31 | 72.234,65 | **−25.401,66** |
>
> Sobra **R$ 995,33** entre as duas pontas. O dinheiro que o `proximo_util()`
> joga para a segunda chega, em boa parte, já na **sexta**. Isso desfaz o que
> eu escrevi em 11/11 (*"não há um padrão de dia da semana"*): com um ponto de
> cada não havia; com dois de cada, há.

> **DUAS MECÂNICAS TESTADAS, AS DUAS FALHAM — e por isso o modelo NÃO mudou.**
>
> | Regra | Erro médio/dia | Sexta 06 e 13/11 | Segunda 09 e 16/11 | Acumulado |
> |---|---:|---|---|---:|
> | `proximo_util` (hoje) | 41,53% | +87% · +98% | −31% · −23% | +8,81% |
> | antecipa tudo (`util_anterior`) | 99,18% | −44% · −51% | +160% · +180% | +13,85% |
> | só o sábado antecipa | 31,79% | −16% · −24% | +12% · +25% | +14,93% |
>
> A antecipação total é **muito pior**. A do sábado só conserta sexta e
> segunda, mas **quebra o 03/11** (de −1,77% para +37,54%) e piora o acumulado.
> Nenhuma das duas é ganho limpo, e escolher entre elas por ajuste é o mesmo
> erro circular de sempre. **Fica o `proximo_util`.**

> **A TAXA: a janela de 13 dias INVERTE o que a de 7 dias dizia.** Eu respondi a
> ela em 23/11 que os 6,90% estavam fechando melhor — era verdade no recorte de
> 7 dias (03 a 11/11), e **deixou de ser** com a janela inteira:
>
> | Taxa | 7 dias (03–11/11) | **13 dias (03–19/11)** |
> |---|---:|---:|
> | 6,90% (hoje) | **+0,98%** | modelo curto em **8,81%** |
> | 3,60% | −2,48% | modelo curto em **5,09%** |
> | 0% | −5,99% | modelo curto em **1,30%** |
>
> Na janela cheia a **dedução implícita é −1,30%**: o realizado passou do bruto
> vendido nas pernas apontadas. Ou seja, **a dedução efetiva nesta janela está
> muito mais perto de zero do que de 6,90%**, o que casa com o teto de 3,6% do
> Decreto 12.712/2025 e com o que já tinha aparecido em 09/11.
>
> **Mas taxa e janela continuam entrelaçadas:** se a janela está perdendo dia
> (e a sexta mostra que está), o bruto sai subestimado e a dedução implícita sai
> baixa demais. **Continua valendo não mexer na taxa sozinha** — e continua
> valendo que o que resolve é **o extrato de uma operadora com a data da venda
> ao lado da data do crédito**.

> **O PIX: 10 × 3 PARA O D+0, em 13 dias.** Erro médio absoluto de **6,19%**
> (D+0) contra **18,47%** (modelo de hoje), tirando o 03/11 — que é bloco de
> feriado e o teste simples do D+0 não sabe tratar. O modelo de hoje só ganha em
> 03/11, 12/11 e 18/11, e sempre por pouco; o D+0 ganha nos dias de salto, que é
> onde o erro dói.

> **O A PRAZO DE 17/11 CONFIRMOU O REAGENDAMENTO, e sobra um pedaço que é
> dela.** Previsto R$ 35.048,08, realizado R$ 6.640,70 — faltaram R$ 28.407,38.
> Desses, **R$ 20.593,55 são exatamente o reagendamento das lojas** que eu
> registrei em 17/11; os outros **R$ 7.813,83** são dos 9 títulos de
> `empresas parceiras`, que não foram mexidos. Pela regra dela de 19/10, isso é
> cobrança, não é assunto meu — fica só anotado.

> **NÃO PERSEGUIR A DIFERENÇA DO `Líquido disponível`.** Em 04/11 ela informou
> R$ 329.342,10 e pelos próprios números do fechamento
> (357.062,33 − 27.339,36 empréstimo − 3.574,98 antecipação + 811,40 desconto)
> dá R$ 326.959,39 — R$ 2.382,71 a menos. Perguntei, e ela explicou:
> *"o repasse ficou líquido com outros dias que estão fora"*.
>
> Ou seja, **é o repasse caindo picado** — o mesmo que já estava medido em
> 12–18/10, quando R$ 217.390,07 caíram no dia e R$ 185.146,38 ficaram para
> depois. O que credita numa quarta é a semana fechada **mais rabicho de
> outras**, então a conta do dia nunca vai fechar ao centavo contra a cadeia
> de uma semana só.
>
> **Consequência prática: diferença pequena na linha do iFood é respingo de
> outro período, não erro de régua.** Não recalibrar nada em cima dela, e não
> voltar a levantar essa conta no chat.

### O 04/12, e A TAXA DO VOUCHER BAIXOU PARA 3,60% (07/12)

Ela mandou o fechamento de 04/12 dizendo *"ta dando muita diferença o previsto
realizado"*, e depois *"como ajustar?"* e ***"o pix ok, nao tem como, mas os
demais sim"***.

Previsto R$ 144.569,29 × realizado R$ 162.908,19 — **+12,69%**. Mas a diferença
inteira mora em duas linhas:

| Forma | Previsto | Realizado | | Peso na sobra |
|---|---:|---:|---:|---:|
| Crédito | 51.060,77 | 49.673,94 | −2,72% | −1.386,83 |
| Débito | 56.775,35 | 55.849,67 | −1,63% | −925,68 |
| **soma do cartão** | **107.836,12** | **105.523,61** | **−2,14%** | −2.312,51 |
| Pix | 28.116,85 | 35.917,17 | +27,74% | +7.800,32 |
| **Voucher** | 8.616,33 | 17.817,22 | **+106,78%** | **+9.200,89** |
| A prazo | — | 320,93 | | +320,93 |
| Fornecedores (estorno) | — | 3.217,26 | | +3.217,26 |
| Não operacional | — | 112,00 | | +112,00 |

**O CARTÃO É A LINHA QUE NÃO PRECISA DE AJUSTE, e agora com 14 dias:** a série
é −1,74% · +2,38% · −1,68% · −0,25% · −1,02% · +0,75% · +0,30% · −2,90% ·
+0,95% · −1,24% · +1,45% · +0,12% · +8,98% · **−2,14%**, e no acumulado
**R$ 2.019.477,61 previstos contra R$ 2.008.106,35 realizados, −0,56%**. Treze
dos catorze dias ficam dentro de 2,9% e o único fora é a véspera de feriado.
É ~65% do dia e fecha; **mexer nele seria estragar o que funciona.**

> **A dedução implícita do cartão é 2,13% contra ~1,54% parametrizados** (2,38%
> de crédito e 0,77% de débito, ponderados pelo mix real) — ou seja, somem
> 0,59 ponto que a taxa não explica. **NÃO é para pôr isso dentro de `TAXAS`:**
> o quadro do Sicredi de 27/10 foi medido venda a venda e dá 0,91% + 1,46% de
> antecipação no crédito e 0,75% no débito. A taxa está certa; o que come os
> 0,59 ponto é outra coisa (estorno, parcelado liquidando depois, pedaço
> caindo noutro dia). Enfiar um resíduo num parâmetro que se sabe certo é o
> ajuste circular de sempre — e custaria R$ 413 num dia de R$ 70 mil de cartão,
> contra o risco de corromper a única linha confiável do modelo.
>
> E a dedução **perna a perna não vale nada**: crédito 2,07% e débito 2,18%
> nos mesmos 14 dias, quando o débito contratado é 0,75%. Isso é
> classificação, não alíquota — **medir sempre crédito + débito junto**, como
> já estava escrito desde 04/11.

**O VOUCHER É ONDE A DIFERENÇA MORA, e a taxa foi mexida.** Com os 14 dias:

| Dia previsto | Sai de | Bruto no caderno | Realizado | Dedução implícita |
|---|---|---:|---:|---:|
| 03/11 | 01–04/10 | 52.918,38 | 48.393,07 | +8,55% |
| 04/11 | 05/10 + 20/10 | 17.400,88 | 15.920,64 | +8,51% |
| 05/11 | 06/10 + 21/10 | 12.731,61 | 11.729,65 | +7,87% |
| 06/11 | 07/10 + 22/10 | 13.972,64 | 24.369,70 | −74,41% |
| 09/11 | 08–10/10 + 23–25/10 | 45.099,25 | 29.162,41 | +35,34% |
| 10/11 | 11/10 + 26/10 | 9.950,75 | 11.260,09 | −13,16% |
| 11/11 | 12/10 + 27/10 | 11.962,78 | 13.373,88 | −11,80% |
| 12/11 | 13/10 + 28/10 | 11.132,59 | 9.878,00 | +11,27% |
| 13/11 | 14/10 + 29/10 | 14.332,63 | 26.388,84 | −84,12% |
| 16/11 | 15–17/10 + 30/10–01/11 | 59.773,26 | 43.072,24 | +27,94% |
| 17/11 | 18/10 + 02/11 | 14.285,83 | 19.460,85 | −36,22% |
| 18/11 | 19/10 + 03/11 | 12.627,95 | 14.055,50 | −11,30% |
| 19/11 | 04/11 | 7.758,88 | 20.582,22 | −165,27% |
| **04/12** | **19/11** | **9.254,92** | **17.817,22** | **−92,52%** |
| **SOMA** | | **293.202,35** | **305.464,31** | **−4,18%** |

**A dedução implícita é NEGATIVA: o realizado chega ACIMA do bruto vendido nos
dias que a janela aponta.** E isso é o que autoriza baixar a taxa:

| `TAXA_VOUCHER` | O modelo fica |
|---|---:|
| 6,90% (até 07/12) | **11,90% curto** |
| **3,60% (agora)** | **8,07% curto** |
| 0% | 4,18% curto |

> **POR QUE AGORA PODE, se desde 09/11 estava escrito "não ajustar um sem o
> outro".** O medo era legítimo: taxa alta demais e janela curta demais são
> dois erros que podem estar se anulando, e mexer num só estraga a régua. **Mas
> os dois erros apontam para o MESMO lado.** Mesmo com taxa **zero** o modelo
> fica curto — então baixar a taxa só encurta o erro, não tem como passar do
> ponto e inverter o sinal. O risco que segurava a mudança não existe nesta
> direção.
>
> E tem justificativa de fora do dado, que é o que quebra a circularidade: o
> **teto legal do Decreto 12.712/2025 é 3,6%**. Os 6,90% eram "a maior taxa
> entre as operadoras" — escolha conservadora dela —, mas acima do teto a
> escolha deixa de ser conservadora e vira erro de um lado só, que é
> exatamente a queixa dela. **Confirmar numa fatura de operadora quando
> aparecer.**

**O QUE A TAXA NÃO RESOLVE, E NÃO SE AJUSTA POR TENTATIVA: a janela.** Sobram
4,18% mesmo com taxa zero, e no **regime de uma perna só** (D+15 puro, de
19/11 em diante) o modelo aponta cerca de **metade**:

| Dia | Aponta | Previsto líq. | Realizado | Razão |
|---|---|---:|---:|---:|
| 19/11 | 04/11 | 7.223,52 | 20.582,22 | 2,85× |
| 04/12 | 19/11 | 8.616,33 | 17.817,22 | 2,07× |

Os dois dias do caderno estão **completos** (04/11 com 17 filiais, 19/11 com
16 e a BIGG'S 07 já reprocessada), então não é dado faltando. **Dois pontos
não fazem um lag** — não varrer combinação, que é o erro circular de sempre.
**O que resolve é o extrato de uma operadora com a data da venda ao lado da
data do crédito.** Uma só já serve, e é o pedido que fica de pé.

> **O PIX: 11 × 3 PARA O D+0.** Ela disse *"o pix ok, nao tem como"* — mas tem,
> e vale registrar o número: em 04/12 o modelo de hoje (Pix da véspera,
> R$ 29.603,87 vendidos em 03/12) errou **+27,74%**, e o Pix vendido no próprio
> 04/12 (R$ 38.214,97) erra **−6,00%**. O que trava não é falta de modelo, é
> que de manhã o Pix de hoje ainda não foi vendido: ligar o `--pix-d0` troca o
> erro de calendário (~18% médio) pelo erro do estimador (~2% em dia normal,
> 24% em dia atípico). **A decisão dela de 30/09 continua valendo até ela
> mandar o contrário** — não ligar por conta própria.

> **ESTORNO DE NOVO: R$ 3.217,26 de "Pagamentos de fornecedores" entraram em
> 04/12.** Entra na comparação como sobra e não é recebimento de venda. Sem
> ele e sem os R$ 112,00 de não operacional, o dia fecha em **+10,40%** em vez
> de +12,69%. Mesma lição do Evento Carrinho e do Royalties de 10/11.

### O EXTRATO DA ALELO CHEGOU (07/12) — a taxa e o prazo estão RESOLVIDOS

Ela mandou o `Recebimentos_Alelo_15_11_2026_15_12_2026.xlsx` depois de
perguntar *"extrato de vendas ou de recebimento?"*. **É o de recebimento, e é
exatamente o arquivo que faltava há um mês**: ele traz `Data da Venda` e
`Data de Pagamento` na MESMA linha, transação a transação.

| | |
|---|---|
| Abas | `Instruções` · **`Recebimentos`** · `Outras Transações` · `Não Exportadas` |
| Cabeçalho | linha 1: `CNPJ · N° Do EC · Nome Fantasia · EC da Transação · Data da Venda · Horário da Transação · Nº da Transação · Nº da Autorização · Tipo Cartão · Nº Cartão · PSR Física ou e-com · Valor Bruto · Valor Líquido · Status · Data de Pagamento` |
| Granularidade | **uma linha por transação** |
| Este arquivo | 2.137 transações, 28 CNPJs, venda de 30/10 a 06/12, pagamento de 16/11 a 15/12 |

**1. A TAXA É 3,6001% — medida em 2.137 transações.** Bruto R$ 115.584,62,
líquido R$ 111.423,45. É **o teto legal do Decreto 12.712/2025 na unha**, e
confirma a mudança de 6,90% → 3,60% feita hoje de manhã por outro caminho
(a dedução implícita negativa no caderno). **Duas fontes independentes, mesmo
número** — e os 6,90% erravam 3,3 pontos.

**2. O PRAZO É D+15 CORRIDO, ROLANDO PARA O PRÓXIMO DIA ÚTIL — e o script já
faz isso certo.** Rodei `liquida_voucher_em()` contra as 2.137 linhas: ele
reproduz **1.522 de 1.522** transações da maquininha física, sem exceção. Os
105 erros são todos do iFood (item 3). A distribuição do lag é
D+15 54,4% · D+16 15,5% · D+17 20,7% · D+18 4,4%, que é exatamente o fim de
semana empurrando.

> **`VOUCHER_PRAZO_NOVO = 15` e o `proximo_util()` estão CERTOS. Não mexer.**
> Isso encerra a dúvida aberta desde 10/11 sobre a janela — pelo menos para a
> Alelo, que é 35% do vale.

> **ELE CONTA PELO CALENDÁRIO, o caderno conta por dia de operação.** A venda
> das 01h25 de 28/11 vem como `Data da Venda: 2026-11-28 01:25`, e liquida com
> o lote de 28/11 + 15. No caderno aquela venda é do dia 27/11. Ou seja, **a
> madrugada liquida um dia depois do que o modelo pensa** — é o mesmo
> descasamento do cartão, pequeno, e por enquanto fica anotado.

**3. O FURO ESTRUTURAL: 31% do que a Alelo credita é VOUCHER USADO DENTRO DO
IFOOD, e o caderno nunca viu esse dinheiro.** A coluna `PSR Física ou e-com`
separa os dois mundos:

| Captura | Transações | Bruto |
|---|---:|---:|
| `FirsData` (maquininha da loja) | 1.522 | R$ 87.670,89 |
| **`Captura Digital - Ifood`** | **615** | **R$ 27.913,73** |

Na janela limpa de 31/10 a 30/11 (fora dela o arquivo corta por data de
pagamento, e por isso a física some em 01/12 — **não é loja parando, é o
recorte**):

| | |
|---|---:|
| Alelo física | R$ 81.557,57 — **35,34% do vale do caderno** |
| **Alelo iFood** | **R$ 25.232,03 — +30,94% em cima da física, e FORA do caderno** |

> **Por que ele some:** no Cloudfy o pedido pago com vale dentro do iFood cai
> em `PAGAMENTO ONLINE`, não em `TEF - VOUCHER`. Mas **quem credita é a
> Alelo**, direto na conta — então ele entra na linha de *voucher* do
> fechamento e o modelo, que sai do caderno de vale, nunca o enxergou.
>
> **E parte dele paga em D+7, não em D+15**: 105 transações, espalhadas por
> todo o período e ficando mais frequentes no fim (27/11: 10 · 01/12: 10 ·
> 04/12: 7). Então o iFood tem prazo próprio **e** mais curto.
>
> **ANTES DE MODELAR ISSO, CONFERIR SE NÃO CONTA DUAS VEZES:** é preciso saber
> se esses pedidos entram ou não no repasse do iFood. Se o iFood não repassa o
> valor da comida (porque a operadora pagou direto) mas cobra a comissão, a
> correção é limpa; se ele repassa, somar o vale seria contar o mesmo dinheiro
> duas vezes. **O relatório de pedidos é quem responde** — procurar a coluna de
> forma de pagamento nele.

**4. O 04/12 DESTRINCHADO — e o que ainda falta.** No dia em que ela reclamou,
a Alelo creditou R$ 4.527,75 dos R$ 17.817,22 realizados (**25,4%**):

| Venda | Captura | Líquido |
|---|---|---:|
| qua 18/11 | física | 610,56 |
| qua 18/11 | iFood | 125,57 |
| qui 19/11 | física | 2.689,27 |
| qui 19/11 | iFood | 653,64 |
| qui 26/11 | iFood | 21,10 |
| sex 27/11 | iFood | 427,61 |
| **Total** | | **4.527,75** |

O modelo só enxerga a parte física: **R$ 3.299,83 dos R$ 4.527,75**, ou seja
ele fica **1,37× curto só por causa do iFood**. Escalando isso para o dia
inteiro:

| | |
|---|---:|
| Previsão de 04/12 a 3,60% | R$ 8.921,74 |
| × 1,37 (fator iFood medido na Alelo) | R$ 12.241,67 |
| **Realizado** | **R$ 17.817,22** |
| **ainda falta** | **1,46×, ou R$ 5.575,55** |

> **A LEITURA: o iFood explica um terço do buraco, e o resto é prazo das
> OUTRAS operadoras.** A Alelo é 35% do vale e paga em D+15; as outras três
> (VR, Ticket, Pluxee, ~65%) não foram medidas. Se alguma delas pagar em D+2
> ou D+7, ela traz para 04/12 a venda de dias bem maiores que o 19/11
> (R$ 9,2 mil) — 02/12 fez R$ 11,1 mil e 01/12 R$ 14,4 mil de vale. Isso
> fecharia o 1,46× sem precisar de nenhum ajuste inventado.
>
> **PEDIR O MESMO ARQUIVO DA VR, DA TICKET E DA PLUXEE**, mesma janela. Com os
> quatro na mão o voucher deixa de ter parâmetro chutado: cada operadora entra
> com o próprio prazo e a própria taxa.

> **A fatia da Alelo bate por dois caminhos independentes:** 35,34% do vale do
> caderno neste extrato, e 34,5% das formas de vale medidas nas quatro lojas do
> Teknisa em 04 a 06/12 (onde o nome da operadora aparece). **Duas fontes que
> não se falam dando o mesmo número** — ao contrário do caso da ZOOP, aqui a
> confirmação vale.

> **A aba `Outras Transações` é irrelevante:** R$ −57,82 no mês inteiro, 49
> `Tarifa TOR` e 104 `Compensação` que se anulam. A aba `Não Exportadas` lista
> 7 ECs com *"Sem recebimentos no período"*.

### E A VR CONFIRMA A MESMA REGRA (07/12) — mas o arquivo veio estreito

Logo depois do da Alelo ela mandou o `extrato_refund_vr_43.zip`, com o mesmo
extrato em **três formatos** (`.xls`, `.txt` e `.pdf`) na pasta `extratos/`.

| | |
|---|---|
| Nome | `extrato_reembolsos_vr_2026-11-30_a_2026-12-07` |
| Colunas (PDF) | `Número Guia · Produto · Contrato · Status · Corte * · Pagamento * · Valor Bruto · Valor Líquido` |
| Granularidade | **uma linha por DIA de corte**, não por transação |
| Este arquivo | **10 linhas, R$ 794,65** |

> **COMO LER:** o `.xls` é binário antigo (CDFV2) e **o `openpyxl` não abre**;
> o `python-calamine` não está instalado nesta sessão e o `pip install` não
> passa pela rede. **O `.pdf` abre direto no `pdfplumber`** e vem limpo — é o
> caminho. O `.txt` é posicional, com o valor grudado em zeros de preenchimento
> (`0000R$ 32.150000R$ 30.99`), então **não dá para fatiar por largura fixa sem
> cuidado**; usar o PDF.

**A REGRA É EXATAMENTE A MESMA DA ALELO, 10 de 10:** `liquida_voucher_em()`
reproduz as dez datas de pagamento sem exceção.

| Corte | | VR pagou | Lag | Taxa |
|---|---|---|---|---:|
| 22/11 | dom | 07/12 | D+15 | 3,602% |
| 21/11 | sáb | 07/12 | D+16 | 3,597% |
| 20/11 | sex | 07/12 | D+17 | 3,608% |
| 19/11 | qui | 04/12 | D+15 | 3,585% |
| 18/11 | qua | 03/12 | D+15 | 3,603% |
| 17/11 | ter | 02/12 | D+15 | 3,604% |
| 16/11 | seg | 01/12 | D+15 | 3,604% |
| 15/11 | dom | 30/11 | D+15 | 3,599% |
| 14/11 | sáb | 30/11 | D+16 | 3,598% |
| 13/11 | sex | 30/11 | D+17 | 3,594% |
| **Total** | | | | **3,5991%** |

**Duas operadoras independentes, mesma mecânica e mesma taxa:** D+15 corrido
rolando para o próximo dia útil, e **3,60%** (Alelo 3,6001% em 2.137
transações, VR 3,5991% em 10 dias). Isso fecha a taxa com folga e reforça que
`VOUCHER_PRAZO_NOVO = 15` + `proximo_util()` estão certos.

> **MAS O ARQUIVO É ESTREITO, e isso é o que importa pedir de volta.** Ele cobre:
>
> | | Este arquivo | O que falta |
> |---|---|---|
> | CNPJ | **1** (60.663.917/0001-06, MARTI FOODS) | os outros 27 |
> | Produto | **só `Alimentação PAT`** | o `Refeição PAT`, que na Alelo é 57% das transações |
> | Janela de pagamento | 30/11 a 07/12 | 15/11 a 15/12, para casar com a da Alelo |
> | Valor | **R$ 794,65** | a Alelo nessa mesma loja fez R$ 6.378,14 |
>
> Ou seja: **ele prova a regra, mas não mede a VR.** Para fazer com a VR o que
> o arquivo da Alelo permitiu — medir a fatia dela e o pedaço de iFood —, o
> export tem de vir com **todos os CNPJs, os dois produtos e a janela cheia**.

> **E ELE NÃO TEM A COLUNA DE CANAL.** A Alelo separa `FirsData` de
> `Captura Digital - Ifood`, e foi isso que achou o furo dos 31%. O extrato de
> reembolso da VR é agregado por dia, então **não dá para saber se a VR também
> tem vale usado dentro do iFood** — e, pelo tamanho do iFood na rede, quase
> certamente tem. **Perguntar se existe um export analítico, transação a
> transação**, como o da Alelo.

#### O extrato de VENDAS da VR (07/12) — transação a transação, mas sem canal

`extrato_sales_vr_16.zip` → `extrato_vendas_vr_2026-11-15_a_2026-12-07`, nos
mesmos três formatos. Colunas: `CNPJ · Produto · Data · Hora · Cartão ·
Número Autorização · Valor`. **43 transações, R$ 2.047,43**, os dois produtos
(Refeição R$ 304,55 · Alimentação R$ 1.742,88), ainda só a MARTI FOODS.

**Três coisas que ele resolve ou fecha:**

1. **35% do valor é madrugada (<05h)** — 14 de 43 transações, R$ 716,42. É
   muito, e confirma que o descasamento de convenção importa: **a VR carimba
   por calendário, o caderno por dia de operação.**
2. **Ele NÃO tem coluna de canal.** Sem o equivalente ao `PSR Física ou e-com`
   da Alelo, **não dá para medir o vale de iFood pela VR** — esse caminho
   morre aqui.
3. **O `Corte` do extrato de reembolso NÃO é a data da venda.** Testei
   calendário, dia de operação e ±1 dia contra as 8 datas comparáveis: nenhuma
   convenção fecha (o melhor acerta 2 de 8). Exemplo: a venda de 20/11 01h50
   caiu no corte 20/11, mas as de 20/11 02h30 e 20h21 foram para o corte
   21/11. **É lote de processamento, não data.**

> **E isso NÃO invalida nada**, porque a régua que interessa é a **data de
> pagamento**, e ela já foi validada em 10 de 10 contra `liquida_voucher_em()`.
> **Não caçar a regra do corte** — é ajuste circular sobre R$ 2 mil de uma loja.

> **DECISÃO DELA, 07/12: PARAR DE PEDIR EXTRATO DE OPERADORA.** *"da mto
> trabalho puxar todas da vr, ja ta bom pra vc ter um parametro"*. E está
> mesmo: taxa (3,60%) e prazo (D+15 útil) ficaram medidos em duas operadoras
> independentes. **Não pedir Ticket nem Pluxee, e não pedir a VR cheia.**
>
> **O que isso fecha de hipótese:** Alelo e VR são ~63% do vale e pagam
> igual, então **o resto do buraco já não pode ser "prazo diferente das
> outras operadoras"** — era a minha leitura de 07/12 e ela caiu.
> O que sobra de pé é o **vale usado dentro do iFood**, e esse se mede no
> **relatório de pedidos da terça**, que já vem de graça: procurar a coluna de
> forma de pagamento nele.

#### RESPONDIDO POR ELA (07/12): O IFOOD NÃO REPASSA O VALE — NÃO HÁ DUPLO CÔMPUTO

Pergunta dela, que é o diagnóstico certo: *"o voucher entra tanto pela
maquininha quanto o pagamento online. Então, ali dentro do pagamento online
[...] a gente não tem essa separação do que é voucher. Então, isso vai implicar
também na nossa previsão, né?"* — e, em seguida, a resposta que fecha a dúvida
aberta no bloco da Alelo: ***"o iFood ele não repassa esse valor. Vem pela
própria adquirente mesmo. Lá no iFood ele desconta isso como pago na
entrega"***.

**Então o dinheiro não está contado duas vezes — ele não está contado nenhuma.**

| Onde ele aparece | |
|---|---|
| Venda (Cloudfy) | dentro de `PAGAMENTO ONLINE`, **sem separação** |
| Repasse do iFood | **fora** — o iFood abate como *pago na entrega* |
| Previsão: linha do voucher | **fora** — ela sai do caderno de `TEF - VOUCHER` |
| Conta bancária | **entra**, creditado pela operadora, em D+7 nos digitais da Alelo |

**O conserto é uma perna nova no voucher, não um ajuste de taxa nem de janela.**
E ele não depende de nada que ela precise puxar: o **relatório de pedidos da
terça** tem de dizer a forma de cada pedido.

> **E ISSO É MAIOR QUE O VALE.** *Pago na entrega* cobre também **dinheiro e
> cartão na entrega**, que pelo mesmo mecanismo ficam fora do repasse: o cartão
> na entrega liquida como cartão normal (D+1 pela adquirente) e o dinheiro nem
> entra na previsão. **Medir as três fatias separadas** quando a coluna
> aparecer — e não assumir que a sobra do voucher explica tudo sozinha.

> **A régua Cloudfy → repasse (0,7496) NÃO precisa de correção**: ela foi
> medida empiricamente contra o repasse real, então o pago na entrega já está
> descontado dentro dela. O que ela não faz é **devolver** esse pedaço para a
> linha certa — e é isso que a perna nova resolve.

### LIGADA A PERNA DO VALE DENTRO DO IFOOD (07/12)

Pergunta dela depois do diagnóstico: *"ta, como vamos ajustar entao? o que vai
precisar?"* — e **não precisa de nada novo**. O `relatorio-pedidos_*.xlsx` de
terça **já tem a coluna `FORMA DE PAGAMENTO`**, aberta por bandeira e por canal.

**O que ela mostra, e isso é a prova da mecânica** (semana 09–15/11):

| Forma | Pedidos | Venda | Líquido do iFood |
|---|---:|---:|---:|
| **Vale do PAT (VR, Sodexo, Alelo, Ticket)** | 498 | 21.303,84 | **−5.067,36** |
| Dinheiro | 303 | 11.717,36 | +8.921,81 |
| Cartão na entrega | 269 | 11.614,05 | +8.907,88 |

**O líquido NEGATIVO é a frase dela no dado**: no vale do PAT o iFood cobra a
comissão e não repassa a comida. **Dinheiro e cartão na entrega saem positivos —
esses ele repassa e NÃO precisam de ajuste nenhum.** Isso fecha o "medir as três
fatias" que tinha ficado em aberto: é **uma** fatia, não três.

> **CONFERIDO CONTRA O EXTRATO DA ALELO, dia a dia, 14 dias: 96,7%.** A fatia
> Alelo do relatório de pedidos contra o que a Alelo diz ter capturado no iFood.
> Duas fontes que não se falam — a mesma régua que validou a taxa.

**O prazo é o mesmo da maquininha:** 84% do valor em **D+15 útil**, que é o que
`liquida_voucher_em()` já faz. Os outros 16% pagam em **D+7** — fica como
resíduo medido (~R$ 4,5 mil/mês), **não** como perna separada.

| Canal (extrato da Alelo) | D+7 a D+10 | D+15 a D+18 |
|---|---:|---:|
| `FirsData` (maquininha) | — | 100% |
| `Captura Digital - Ifood` | 16,2% | 83,8% |

#### O que entrou no repositório

| | |
|---|---|
| `ler_pedidos_ifood.py` | lê o relatório de pedidos e escreve o caderno |
| `voucher_ifood.csv` | `DATA;VALOR`, por **dia de calendário** do pedido |
| `--voucher-ifood` · `--sem-voucher-ifood` | apontar para outro caderno / desligar a perna |

```bash
python3 ler_pedidos_ifood.py relatorio-pedidos_*.xlsx   # roda na terça, depois da prévia
```

Rodar o mesmo dia duas vezes **regrava**, igual ao caderno de vendas. Dia sem
vale nenhum é gravado como zero, de propósito: zero medido é diferente de dia
faltando, e o script avisa quando falta dia no meio.

> **SÓ MEXE NA ENTRADA PREVISTA, NUNCA NA VENDA BRUTA.** Esse dinheiro já está
> dentro do `PAGAMENTO ONLINE` no quadrinho — somar de novo contaria a mesma
> venda duas vezes. É o contrário da regra de 03/12 (*"a venda bruta é o
> relatório inteiro"*): ali faltava na venda, aqui falta só na previsão.

> **A FATIA DO VALE TEM CICLO MENSAL, então NÃO usar percentual fixo.** Ela sai
> de ~7% da venda do iFood no começo do mês para ~1,5% no fim, e volta a subir
> no dia 30: 01/11 7,49% · 05/11 6,47% · 15/11 3,23% · 26/11 1,53% · 29/11
> 1,53% · 30/11 2,90% · 02/12 5,24%. É o benefício sendo carregado uma vez por
> mês e acabando. Por isso a perna sai do **dia a dia real**, não de uma régua.

#### Quanto isso conserta — medido, e não é tudo

Dos 14 dias de realizado só dois têm os dias de venda inteiramente cobertos
pelo caderno novo (os outros apontam para outubro, que não tenho):

| Dia | Só maquininha | **Com a perna** | Realizado | Antes | **Agora** |
|---|---:|---:|---:|---:|---:|
| 19/11 | 7.479,56 | **11.618,48** | 20.582,22 | −63,7% | **−43,6%** |
| 04/12 | 8.921,74 | **11.784,00** | 17.817,22 | −49,9% | **−33,9%** |

**Fecha cerca de um terço do buraco, exatamente o 1,37× que a Alelo tinha
previsto — e sobra 1,5×.** A perna está certa e entra porque aquele dinheiro
entra de verdade; ela não é, sozinha, a explicação do erro do voucher.

> **E ISSO REABRE O QUE EU FECHEI DE MANHÃ.** Eu escrevi hoje que *"Alelo e VR
> são ~63% do vale e pagam igual, então o resto do buraco já não pode ser prazo
> diferente das outras operadoras"*. Com a perna do iFood medida e o buraco
> ainda em 1,5×, a **Ticket e a Sodexo/Pluxee (~37%, nunca medidas)** voltam a
> ser a suspeita principal. Não é motivo para voltar a pedir extrato — ela já
> disse que dá muito trabalho —, mas **não registrar como hipótese descartada**.

> **UMA PUXADA POR SEMANA BASTA.** A venda de segunda entra no arquivo da terça
> seguinte e liquida sete dias depois disso; a de domingo tem catorze dias de
> folga. O único apertado é o pedaço de **D+7 da segunda-feira**, que cai um dia
> antes do arquivo chegar — vale ~R$ 70/dia e se acerta sozinho na rodada
> seguinte. E a perna **não depende de pedido liquidado**: ela usa
> `VALOR DOS ITENS` e `FORMA DE PAGAMENTO`, que vêm preenchidos mesmo nos
> pedidos do último dia. A régua dos 71% não a toca.
>
> **O que a quebra é dia inteiro faltando no arquivo**, como o domingo 15/11 —
> e quem pega isso é o teste de completude contra o Cloudfy, que já roda em toda
> prévia.

**Semeado com 36 dias, 01/11 a 06/12**, dos dois exports que ela mandou em
07/12 (novembro inteiro + 01 a 06/12). O caderno cobre a partir de **16/12** com
folga; para dia previsto antes disso a perna sai curta e o script avisa.

> **O 06/12 VEIO PEQUENO NAS DUAS FONTES** — 1.044 pedidos contra 1.600 a 1.800
> nos outros domingos, R$ 54 mil de iFood contra R$ 76 a 86 mil, e o Cloudfy
> caiu proporcionalmente mais ainda. **Não é truncamento de hora** (tem pedido
> até 23h59, e a queda é parelha a noite inteira). Ou foi domingo fraco mesmo,
> ou faltou loja. **Conferir no repuxe de terça**, porque esse dia alimenta o
> voucher de 21/12.

### O 07/12 VALIDOU A PERNA DO VALE DO IFOOD (08/12)

Primeiro fechamento de um dia cuja previsão **saiu com a perna ligada**, e a
linha do voucher fechou:

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| Crédito | 150.142,77 | 151.083,03 | −0,62% |
| Débito | 195.060,13 | 192.990,60 | +1,07% |
| **soma do cartão** | **345.202,90** | **344.073,63** | **+0,33%** |
| Pix | 89.852,10 | 82.202,90 | +9,31% |
| **Voucher** | **24.521,58** | **24.181,94** | **+1,40%** |
| A prazo | — | 3.782,82 | |
| Não operacional | — | 1.008,00 | |
| Royalties | — | 793,07 | |
| **Total** | **459.576,58** | **456.042,36** | **+0,77%** |

**O voucher em 1,40% é o MENOR erro dessa linha em 15 dias medidos** — a série
é −22,09 · −14,88 · −42,32 · −61,41 · −20,54 · −21,23 · −16,72 · +4,92 ·
−49,43 · +29,20 · −31,66 · −16,36 · −64,90 · −51,64 · **+1,40%** (consulta
rodada sobre os dois cadernos, não de cabeça). E o **total em 0,77% é o 2º
melhor de 15**, atrás só do 18/11 (0,67%).

**Sem a perna o dia teria errado 32,8%:**

| | |
|---|---:|
| só a maquininha (16.845,66 × 0,964) | R$ 16.239,22 |
| **com a perna do iFood** | **R$ 24.521,58** |
| Realizado | R$ 24.181,94 |

> **E foi numa SEGUNDA, que era o pior dia da linha.** As segundas anteriores
> erraram −22,60% (16/11) e −30,54% (09/11) pelo corte, e esta fechou em 1,40%
> com três pernas de venda juntas (20, 21 e 22/11).

> **MAS É UM PONTO SÓ, e num dia de três dias de venda.** O buraco de 1,5× que
> sobrou em 19/11 e 04/12 foi medido no **regime de uma perna só** — um dia de
> venda apontando para um dia previsto. Este não é esse caso. **Não declarar o
> voucher resolvido**: o que o 07/12 prova é que a perna do iFood é real e
> entra no tamanho certo, não que a janela esteja fechada. O teste limpo é o
> próximo dia de perna única.

**O cartão somado: 15º dia dentro da faixa** (+0,33%), e no acumulado
**R$ 2.364.680,51 previstos contra R$ 2.352.179,98 realizados, +0,53%**.

**O Pix: 12 × 3 para o D+0.** O modelo de hoje errou +9,31% e o Pix vendido em
05, 06 e 07/12 (R$ 76.357,69) erra **−7,11%**. Continua desligado por decisão
dela de 30/09.

> **O A PRAZO ENTROU SEM ESTAR PREVISTO: R$ 3.782,82.** A tabela não tinha
> título nenhum vencendo para 07/12. Pela regra dela de 19/10 isso é cobrança e
> não é assunto meu — fica anotado porque, se virar rotina, é sinal de que a
> programação está chegando incompleta.

> **O `Royalties` de R$ 793,07 aparece nas entradas E a categoria `Royalties`
> está nas saídas do mesmo dia.** Pode ser o mesmo caso de 10/11 (estorno
> entrando nas duas pontas), mas as saídas vêm agregadas e não dá para separar.
> **Não afirmar que é estorno sem o detalhe.**

#### O FATURAMENTO DO PAINEL DELA CONTA O DIA PELO CALENDÁRIO (08/12)

Pergunta dela sobre o painel de faturamento onde ela sobe o extrato: *"o valor
de ontem deu 200171,85. queria entender a diferença. Nao era pra serem
iguais?"* — e depois *"vc ta considerando a coluna 'dt de venda' do teknisa?"*.

**Não era para serem iguais, e a diferença fecha a 25 centavos:**

| | Por calendário (`Dt. Ven.` cru) | Por dia de operação |
|---|---:|---:|
| Cloudfy, 13 lojas | 143.122,71 | **143.122,71** |
| Teknisa, 4 lojas | 57.057,99 | **60.514,25** |
| − TAXA EXTRA | −8,60 | −8,60 |
| **Total** | **200.172,10** | **203.628,36** |
| **O painel dela** | **200.171,85** | |

**O lado Cloudfy é idêntico nas duas colunas** — o Cloudfy não vira o dia, ele
já grava a venda da 01h na data anterior. Então os R$ 3.456,26 são, inteiros, a
madrugada das 4 lojas do Teknisa.

**É deslocamento, não dinheiro faltando:**

| Dia | Meu card | Painel dela | Diferença |
|---|---:|---:|---:|
| 01/12 | 215.360,86 | 205.015,67 | +10.345,19 |
| 02/12 | 199.663,36 | 204.632,01 | −4.968,65 |
| 03/12 | 236.184,15 | 236.398,44 | −214,29 |
| 04/12 | 297.732,74 | 286.151,86 | +11.580,88 |
| 05/12 | 298.355,52 | 295.912,07 | +2.443,45 |
| 06/12 | 157.248,35 | 174.499,41 | −17.251,06 |
| 07/12 | 203.628,36 | 200.171,85 | +3.456,51 |
| **Semana** | **1.608.173,34** | **1.602.781,31** | **+5.392,03 (+0,34%)** |

No dia a diferença chega a R$ 17 mil e na semana some para **0,34%** — o que
sobra são as duas pontas (a madrugada de 30/11 que eu puxo e a de 07/12 que eu
empurro). O domingo 06/12 é o maior desencontro porque, pelo calendário, ele
fica com a madrugada forte de sábado e entrega a fraca de domingo.

> **POR QUE EU CONVERTO, e por que não é escolha minha:** sem a conversão o dia
> mistura duas convenções — 13 lojas fechando às 05h e 4 fechando à meia-noite.
> E a conversão está provada: o export por dia do próprio Teknisa
> (`Vendas-por-Tipo-de-Recebimento`) bate **ao centavo** com ela em 27, 28 e
> 29/11.
>
> **Eu ofereci passar o card para a data crua se ela quiser os dois batendo** —
> mas aí a venda bruta deixa de ser comparável com o caderno inteiro, que está
> todo por dia de operação. A recomendação que dei é o contrário: o painel de
> faturamento adotar o corte das 05h nas 4 lojas.

> **ISSO NÃO MUDA A LEITURA DO 06/12.** A conclusão de que o domingo foi fraco
> veio do relatório de pedidos do iFood, que não depende de nenhuma das duas
> convenções.

#### DECISÃO DELA, 08/12: O TEKNISA PASSA A SER CARIMBADO PELO CALENDÁRIO

*"no cloudfy vc vai continuar fazendo isso, mas pro teknisa vamos considerar a
data de relogio ok"*. Eu tinha recomendado o contrário — que o painel de
faturamento adotasse o corte das 05h — e ela decidiu ao contrário. Fica assim:

| Fonte | Convenção de dia | Quem separa a madrugada |
|---|---|---|
| Cloudfy, 13 lojas | **dia de operação** (corte 05h) | o `--cupons`, que tem a hora, e o `pos_meia_noite.csv` |
| Teknisa, 4 lojas | **calendário** (`Dt. Ven.` cru) | **ninguém precisa** — ver abaixo |

> **E ISSO FECHA UM FURO, não abre.** Estava escrito aqui desde 04/12 que *"a
> madrugada [das 4 lojas] ainda não está sendo separada, de propósito"*, porque
> ligar num dia só abriria um buraco de uma ponta. **Pelo calendário o problema
> desaparece sozinho:** a adquirente carimba o cartão pela data de calendário,
> então a venda da 01h de um dia liquida com aquele dia e entra em D+1 dali. O
> balde de calendário já põe ela no lugar certo — não precisa de arrasto, que é
> o que o `--cupons` faz à mão para o Cloudfy.
>
> **Vale R$ 3.456,26 no dia 07/12** (Teknisa por operação R$ 60.514,25, por
> calendário R$ 57.057,99), e é esse pedaço que antes entrava um dia cedo
> demais na previsão.

> **O PREÇO: a venda bruta passa a misturar duas convenções** — 13 lojas
> fechando às 05h e 4 fechando à meia-noite. Foi o argumento que eu usei contra,
> e ele continua valendo; ela decidiu com o número na mão. **Dizer isso ao
> comparar a venda bruta com o caderno antigo**, que está todo por operação.

**A VIRADA TEM UM DIA DE RISCO, e ele é de DOBRA.** Sob a regra velha, o balde
de 07/12 ia de 07/12 05h até **08/12 05h** — e aquele texto já foi mandado.
Sob a regra nova, o balde de 08/12 começa à meia-noite. **As mesmas horas
00h–05h de 08/12 entrariam duas vezes.**

Por isso o script tem `SEM_MADRUGADA_EM = 08/12/2026`: **só nesse dia** os
lançamentos antes das 05h são descartados. De 09/12 em diante é calendário
puro, sem exceção.

```python
CALENDARIO_TEKNISA = True          # no topo de confere_caixa2.py
SEM_MADRUGADA_EM = datetime.date(2026, 12, 8)
```

> **ARMADILHA QUE EU CAÍ NA PRIMEIRA TENTATIVA:** o `bloco` e o mapa de
> `valores` do `ler_geral()` servem para **identificar de que loja e caixa é o
> arquivo**, não para somar o dia. Ao descartar a madrugada eu tirei aquelas
> vendas dos dois, e então **quatro arquivos inteiros viraram `ORFAO`** — o dia
> caiu de R$ 57 mil para R$ 27.990,86. O descarte tem de ser só no balde do
> dia; a venda continua registrada na identificação.
>
> Com a correção, os 9 caixas de 07/12 fecham em **R$ 57.057,99**, igual ao
> geral pelo calendário, com zero vendas divergentes.

**O caderno NÃO foi reprocessado**, de propósito: 18/11 a 07/12 ficam como
foram mandados. Reprocessar mudaria o voucher D+15 de dias que já têm previsão
enviada e invalidaria as 15 medições de previsto × realizado. A mudança vale
**de 08/12 em diante**.

### O 08/12 É O TESTE LIMPO DE PERNA ÚNICA — e o voucher ainda fica 1,36× curto

Ontem ficou escrito que o acerto de 1,40% do 07/12 era *"um ponto só, e num dia
de três dias de venda"*, e que **o teste limpo é o próximo dia de perna única**.
Ele chegou: 08/12 é terça, aponta só para **23/11**, e o fechamento dela saiu
**+1,48%** no total — o 4º melhor de 16 dias.

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| Crédito | 43.412,26 | 43.921,90 | +1,17% |
| Débito | 46.683,18 | 44.575,19 | −4,52% |
| **soma do cartão** | **90.095,44** | **88.497,09** | **−1,77%** |
| Pix | 25.773,28 | 26.449,55 | +2,62% |
| **Voucher** | **5.459,69** | **7.441,11** | **+36,29%** |
| A prazo | — | 479,38 | |
| Receita não operacional | — | 252,00 | |
| **Total** | **121.328,41** | **123.119,13** | **+1,48%** |

**O cartão somado: 16º dia dentro da faixa** (−1,77%), e no acumulado
**R$ 2.454.775,95 previstos contra R$ 2.440.677,07 realizados, −0,57%**. Quinze
dos dezesseis dias ficam dentro de 2,9% e o único fora continua sendo a véspera
de feriado (19/11, +8,98%).

**O VOUCHER, com perna única e a perna do iFood ligada, fica 1,36× curto:**

| | |
|---|---:|
| maquininha, 23/11 (bruto no caderno) | R$ 3.983,28 |
| + vale dentro do iFood, 23/11 | R$ 1.680,30 |
| = bruto apontado | R$ 5.663,58 |
| − 3,60% | **R$ 5.459,69** |
| **Realizado** | **R$ 7.441,11** |
| **razão** | **1,363×** |

**Sem a perna do iFood seriam 1,94×** (R$ 3.839,88) — ou seja, **ela fecha 60%
do buraco**, exatamente o que a régua da Alelo previa (1,37×). A perna está
certa e entra no tamanho certo; o que sobra é outra coisa.

**Os três dias de perna única, com a perna do iFood aplicada:**

| Dia | Aponta | Previsto líq. | Realizado | Razão |
|---|---|---:|---:|---:|
| 19/11 | 04/11 | 11.618,48 | 20.582,22 | 1,77× |
| 04/12 | 19/11 | 11.784,00 | 17.817,22 | 1,51× |
| **08/12** | **23/11** | **5.459,69** | **7.441,11** | **1,36×** |

> **A RAZÃO ESTÁ CAINDO, e isso NÃO é motivo para ajustar nada.** 1,77 → 1,51 →
> 1,36 em três pontos parece tendência, mas são três dias de meses diferentes,
> com um deles (19/11) medido antes de a perna existir. **Três pontos colados
> não são padrão** — é literalmente a lição do fator relatório→repasse e da
> razão dos não liquidados. **Não varrer lag, não inventar multiplicador.**
>
> O que continua de pé como suspeita é a **Ticket e a Sodexo/Pluxee (~37% do
> vale, nunca medidas)**, reaberta em 07/12 quando a perna do iFood não fechou
> o buraco. Não voltar a pedir extrato — ela já disse que dá muito trabalho.

> **No acumulado de 16 dias o voucher fica 29,23% curto** (R$ 260.841,87 ×
> R$ 337.087,36). Era 30% antes da perna e da taxa; as duas correções de 07/12
> ainda não aparecem no acumulado porque **13 dos 16 dias foram previstos com a
> taxa velha e sem a perna**. A leitura honesta é pelos dois dias que saíram com
> o modelo de hoje: **−1,39% (07/12) e +36,29% (08/12)**.

**O Pix: o modelo de hoje GANHOU este dia, e a série vira 12 × 4.** O modelo de
hoje errou **−2,56%** e o Pix vendido no próprio 08/12 (R$ 24.718,05) erra
**−6,55%**. É o quarto dia em que o D+0 perde, e os quatro têm a mesma cara: dia
em que a venda de Pix quase não mexeu de um dia para o outro. O D+0 continua
ganhando no acumulado e nos dias de salto, e continua desligado pela decisão
dela de 30/09.

> **O A PRAZO ENTROU SEM ESTAR PREVISTO PELO SEGUNDO DIA SEGUIDO** — R$ 3.782,82
> em 07/12 e R$ 479,38 em 08/12, com a tabela sem nenhum título vencendo para
> esses dias. Pela regra dela de 19/10 cobrança não é assunto meu, mas **dois
> dias seguidos já é padrão, não acaso**: é sinal de que a programação está
> chegando incompleta. **Perguntar a ela quando o terceiro aparecer**, não
> antes.

### O 11/12 (14/12): ela comparou contra a previsão ANTES da correção

O fechamento chegou com `Previsto: R$ 288.929,59` — que é a **primeira** versão
do texto de 11/12, a que saiu com a madrugada de 09/12 contada duas vezes. O
número corrigido, que foi remandado no mesmo dia e é o que está no
`historico_previsao.csv`, é **R$ 284.999,61**. A diferença de R$ 3.929,98 é
exatamente a duplicata.

**Então a leitura certa é mais dura que a que ela mandou**, e é essa que vale:

| Forma | Previsto (corrigido) | Realizado | | *(com o enviado)* |
|---|---:|---:|---:|---:|
| Crédito | 102.761,04 | 105.715,57 | +2,87% | *+1,37%* |
| Débito | 110.725,38 | 113.017,89 | +2,07% | *+0,40%* |
| **soma do cartão** | **213.486,42** | **218.733,46** | **+2,46%** | *+0,87%* |
| Pix | 55.232,44 | 62.158,71 | **+12,54%** | *+11,39%* |
| Voucher | 15.687,85 | 20.993,06 | **+33,82%** | *idem* |
| A prazo | 592,90 | 1.488,58 | +151,07% | *idem* |
| iFood | — | 0,01 | | |
| Receita não operacional | — | 2.808,91 | | |
| Tarifas bancárias | — | 138,50 | | |
| **Total** | **284.999,61** | **306.321,23** | **+7,48%** | *+6,02%* |

Tirando o não operacional e as tarifas (R$ 2.947,41, que não são recebimento de
venda), o dia fecha em **+6,45%**.

**O cartão somado: 17º dia dentro da faixa** (+2,46%), e no acumulado
**R$ 2.668.262,37 previstos contra R$ 2.659.410,53 realizados, −0,33%**.
Dezesseis dos dezessete dias ficam dentro de 2,9% e o único fora continua sendo
a véspera de feriado (19/11, +8,98%). Repare que **a versão enviada fazia o
cartão parecer melhor do que o modelo é** (+0,87% contra +2,46%) — medir contra
o que foi mandado, quando o que foi mandado tinha erro, mede o erro errado.

**O PIX: 13 × 4 PARA O D+0, e este é o caso mais limpo da série.** O modelo de
hoje errou **+12,54%**; o D+0 **com a regra do feriado** — o Pix de 10/12 não
liquida no feriado municipal e cai em 11/12, junto com o do próprio 11/12 —
dá R$ 63.498,61 e erra **−2,11%**:

| | |
|---|---:|
| Pix vendido em 10/12 (feriado, não liquida) | 32.580,68 |
| Pix vendido em 11/12 | 30.917,93 |
| **soma** | **63.498,61** |
| Realizado | 62.158,71 |

Continua desligado pela decisão dela de 30/09.

**O VOUCHER: quarta medição com a perna do iFood, e ela cai onde as outras
caem.** O 11/12 aponta para 25 e 26/11 (25/11 + 15 = 10/12, feriado, rola para
11/12):

| | |
|---|---:|
| maquininha, 25 + 26/11 | R$ 13.590,38 |
| + vale dentro do iFood | R$ 2.683,32 |
| = bruto apontado, −3,60% | **R$ 15.687,85** |
| **Realizado** | **R$ 20.993,06** |
| **razão** | **1,338×** |

**Sem a perna seriam 1,60×** — ela fecha 60% do buraco, igual aos 60% medidos
em 08/12. A série de razão é 1,77 (19/11) · 1,51 (04/12) · **0,99 (07/12)** ·
1,36 (08/12) · **1,34 (11/12)**.

> **O 07/12 É O ÚNICO QUE FECHA, E NÃO É POR SER BLOCO DE VÁRIOS DIAS.** Era a
> hipótese óbvia (bloco de três dias "pega" o dia que falta), e o 11/12 a
> derruba: ele também é bloco, de dois dias, e saiu 1,34×. **Não varrer lag e
> não inventar multiplicador** — quatro pontos em 1,34 a 1,77 com um 0,99 no
> meio é ruído, não janela. A suspeita de pé continua sendo a **Ticket e a
> Sodexo/Pluxee (~37% do vale, nunca medidas)**.

> **O A PRAZO VEIO ACIMA DA PROGRAMAÇÃO PELO TERCEIRO DIA SEGUIDO**, que é o
> gatilho que eu mesmo marquei em 08/12. Aqui a tabela tinha **só a iKI**
> (R$ 592,90, consumo 30/11 a 06/12) e entraram R$ 1.488,58 — sobram
> **R$ 895,68**. O candidato óbvio é a **TAON da mesma semana**, que eu cobrei
> e não veio. **Perguntado a ela em 14/12.**

> **E DE NOVO ENTRADA QUE NÃO É VENDA:** R$ 2.808,91 de receita não operacional
> (Condipel R$ 872,91 · Fabio Ursinhos R$ 1.600,00 · Ita R$ 336,00) e R$ 138,50
> de tarifas bancárias. Elas inflam a comparação em 1,03 ponto. Mesma lição do
> Evento Carrinho, do Royalties de 10/11 e do estorno de fornecedores de 04/12.


### O 18/12 (21/12): O VOUCHER NÃO CABE EM UM DIA — e isso deixou de ser hipótese

Fechamento de sexta 18/12: previsto R$ 175.727,97 × realizado R$ 196.373,43,
**+11,75%**. Tirando os R$ 224,00 de receita não operacional, **+11,62%**.

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| Crédito | 60.796,23 | 62.425,64 | +2,68% |
| Débito | 69.509,40 | 68.790,53 | −1,03% |
| **soma do cartão** | **130.305,63** | **131.216,17** | **−0,69%** |
| Pix | 30.374,77 | 42.725,88 | **+40,66%** |
| **Voucher** | **15.047,58** | **22.085,01** | **+46,77%** |
| A prazo | — | 122,37 | |
| Receita não operacional | — | 224,00 | |

**O cartão somado: 18º dia dentro da faixa** (−0,69%), e no acumulado
**R$ 2.798.568,00 previstos × R$ 2.790.626,70 realizados, +0,28%**. Dezessete
dos dezoito dias ficam dentro de 2,9%, e o único fora continua sendo a véspera
de feriado (19/11).

**O VOUCHER, agora com QUATRO dias sob o modelo de hoje** (taxa 3,60% + perna
do vale do iFood):

| Dia | | Previsto | Realizado | Razão |
|---|---|---:|---:|---:|
| 07/12 | seg | 24.521,58 | 24.181,94 | **0,986×** |
| 08/12 | ter | 5.459,69 | 7.441,11 | 1,363× |
| 11/12 | sex | 15.687,85 | 20.993,06 | 1,338× |
| **18/12** | **sex** | **15.047,58** | **22.085,01** | **1,468×** |
| **SOMA** | | **60.716,70** | **74.701,12** | **1,230×** |

**O modelo está 18,7% curto no acumulado dos quatro dias.** Já não é um dia
fora da curva: é viés de um lado só.

> **O FATO DURO, e ele NÃO é ajuste circular: R$ 22.085,01 não cabe em um dia
> de venda.** O 18/12 é perna única (03/12 + 15 = 18/12, sexta útil), e o maior
> dia de vale desde 01/11 — maquininha **mais** a perna do iFood, já líquido de
> 3,60% — é **R$ 18.017,56** (06/11). O 03/12 vale R$ 15.047,58.
>
> | | |
> |---|---:|
> | maior dia possível desde 01/11 | R$ 18.017,56 |
> | **realizado em 18/12** | **R$ 22.085,01** |
>
> Ou seja: **mais de um dia de venda caiu em 18/12, necessariamente.** Isso vale
> sem escolher lag nenhum, sem varrer combinação e sem mexer em taxa — é
> aritmética sobre o teto da série. A janela de liquidação está errada, não só
> o tamanho.

> **E A CULPA NÃO É DO CADERNO: o 03/12 está completo.** A fatia do vale
> naquele dia foi **5,57% da venda bruta**, acima da mediana de dezembro
> (~4,2%) e na faixa alta do mês. Se o caderno estivesse perdendo vale, o dia
> apareceria pequeno — apareceu grande. **Não procurar loja faltando.**

> **A CONTA QUE ESTREITA A SUSPEITA.** Alelo e VR são **~63% do vale** e estão
> **provados** em D+15 útil a 3,60% (2.137 transações + 10 dias de corte, 07/12).
> Se esses 63% estão certos, o resto tem de entregar:
>
> | Dia | Razão | O que os ~37% teriam de pagar |
> |---|---:|---:|
> | 08/12 | 1,363× | 1,98× a própria fatia |
> | 11/12 | 1,338× | 1,91× |
> | 18/12 | 1,468× | **2,27×** |
> | acumulado | 1,230× | 1,62× |
>
> **Ticket e Sodexo/Pluxee pagando ~2× a própria fatia todo dia só fecha se
> elas liquidarem em LOTE de vários dias.** E aqui tem um detalhe que corta
> uma hipótese: se fosse lote semanal, haveria dias **baixos** (só Alelo + VR,
> ou seja ~0,63×) alternando com dias altos. **Não há nenhum dia baixo nos
> quatro** — o excedente aparece em todos. Então ou elas pagam em lote curto e
> rolante (2 a 3 dias), ou **há na linha `Voucher` do fechamento dinheiro que
> não é vale de maquininha**.

> **O QUE RESOLVE, e é de graça: os fechamentos que FALTAM.** O que destravou o
> voucher em novembro foi a janela de **13 dias contíguos** — somar o acumulado
> mata o ruído de um dia que nenhuma varredura de lag resolve. Hoje dezembro
> tem buracos: só 04, 07, 08, 11 e 18/12. **Pedir 09, 10, 14, 15, 16 e 17/12**,
> e com isso 07 a 18/12 fica contíguo em dia útil. Aí o teste é direto: o
> acumulado do realizado tem de bater com o acumulado do vale vendido na janela
> correspondente, e o lag sai do dado em vez de ser escolhido.
>
> **NÃO pedir extrato de operadora** — decisão dela em 07/12 (*"da mto trabalho
> puxar todas da vr"*), e Alelo e VR já deram taxa e prazo.

**O PIX: 14 × 4 PARA O D+0.** O modelo de hoje (Pix de 17/12, R$ 30.841,61)
errou **+40,66%**; o Pix vendido no próprio 18/12 é **R$ 43.869,58** e erra
**−2,61%**. É o terceiro maior erro do modelo de hoje na série, e de novo num
dia de salto — o Pix pulou 42% de quinta para sexta. Continua desligado pela
decisão dela de 30/09.

> **O A PRAZO VEIO R$ 122,37 SEM NADA PREVISTO** — quarto dia assim. Pela regra
> dela de 19/10 cobrança não é assunto meu, e o valor é pequeno; fica anotado
> junto com os de 07, 08 e 11/12.


### O 21/12 (22/12): O AJUSTE DO VOUCHER PASSOU NO PRIMEIRO TESTE FORA DA AMOSTRA

A previsão de 21/12 **saiu com o modelo velho** — ela foi enviada de manhã e o
β/k entrou de tarde, depois do estudo. Isso deu de graça a conferência que
nenhuma calibração consegue sobre si mesma: **o dia não estava na amostra que
escolheu os parâmetros**, e dá para rodar os dois modelos contra o mesmo
realizado.

| | Voucher | Erro |
|---|---:|---:|
| modelo velho (o que foi enviado) | 36.931,71 | **+7,24%** |
| **modelo novo (β 0,20 + k 1,07)** | **33.140,62** | **−3,77%** |
| realizado | 34.439,62 | |

**O erro caiu pela metade, e o sinal virou** — o modelo deixou de ser alto e
passou a ser um pouco baixo, que é o esperado de uma calibração que corrige
viés de um lado só. O 21/12 é segunda, então é dia de β: o modelo novo puxa
04 e 05/12 a 80% e deixa 20% deles na sexta 18/12.

> **UM PONTO SÓ, e ele não vira régua.** É a primeira medição fora da amostra e
> não autoriza mexer em β nem em k. Vale a regra de 21/12: **só com mais uma
> janela fechada de dias úteis contíguos**, somando o ponto à medição sem
> trocar o estimador.

**O A PRAZO DE R$ 20.304,89 NÃO ENTROU, e é o maior desvio do dia — não o Pix.**
O fechamento aponta *"Principal desvio: Pix, R$ 14.845,03 abaixo"*, mas ele só
consegue listar **o que entrou**: a linha de a prazo simplesmente não existe no
texto dela, então o buraco de R$ 20 mil fica invisível ali. A decomposição
inteira:

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| Crédito | 191.466,42 | 189.963,39 | −0,79% |
| Débito | 247.540,33 | 247.358,10 | −0,07% |
| **soma do cartão** | **439.006,75** | **437.321,49** | **−0,38%** |
| Pix | 111.852,40 | 97.007,37 | −13,27% |
| Voucher | 36.931,71 | 34.439,62 | −6,75% |
| **A prazo** | **20.304,89** | **0,00** | **−100%** |
| Não operacional | — | 672,00 | |
| **Total** | **608.095,75** | **569.440,48** | **−6,36%** |

São o MEL (R$ 17.280,85) e o INSTITUTO MESA VIVA (R$ 3.024,04), os dois em Pix,
vencidos no **sábado 20/12** e lançados para 21/12 pela regra nova de fim de
semana — a que ela confirmou no dia anterior. **Não entraram.** Pela regra dela
de 19/10 isso é cobrança e não é assunto meu, e **um ponto não derruba a regra
de calendário**: o título pode simplesmente não ter sido pago. Fica anotado
porque é o primeiro título que a regra nova moveu.

> **A LIÇÃO DE LEITURA: o "principal desvio" do fechamento só enxerga o que
> entrou.** Uma parcela prevista que vem **zerada** não aparece em lugar nenhum
> daquele texto — nem como linha, nem no desvio. **Conferir sempre o previsto
> do `historico_previsao.csv` contra as formas listadas**, parcela a parcela, em
> vez de ler o diagnóstico dele. Aqui ele nomeou o Pix (R$ 14,8 mil) quando o
> maior buraco era o a prazo (R$ 20,3 mil).

**O cartão somado: 24º dia, acumulado −0,32%** (R$ 4.037.355,84 previstos ×
R$ 4.024.479,66 realizados), 22 dos 24 dentro de ±2,9%. Os dois fora continuam
sendo 19/11 (+8,98%, véspera de feriado) e 09/12 (+3,66%).

**O Pix: 18 × 6 para o D+0.** O modelo de hoje errou **+15,30%** e o Pix vendido
em 19, 20 e 21/12 (R$ 94.687,92, com sábado e domingo acumulando na segunda)
erra **−2,39%**. Continua desligado pela decisão dela de 30/09.


### O 22/12 (23/12): o β/k no PRIMEIRO dia previsto com ele ligado

O 21/12 foi medido fora da amostra, com o texto já enviado pelo modelo velho. O
**22/12 é o primeiro dia cuja previsão SAIU com o β/k** — e ele é perna única
limpa: aponta só para 07/12, que é terça e não passa por dia parado, então o
único efeito aqui é o **k**.

| | Voucher | Erro |
|---|---:|---:|
| modelo velho (sem k) | 11.754,47 | **+17,79%** |
| **modelo novo (k 1,07)** | **12.577,28** | **+10,08%** |
| realizado | 13.845,13 | |

**Segundo dia seguido em que o ajuste melhora o número**, e de novo a razão cai
(1,18 → 1,10). **Dois pontos não movem β nem k** — vale a regra de 21/12: só
com mais uma janela **fechada** de dias úteis contíguos.

| Forma | Previsto | Realizado | |
|---|---:|---:|---:|
| Crédito | 53.263,79 | 54.137,06 | +1,64% |
| Débito | 68.713,94 | 66.628,78 | −3,03% |
| **soma do cartão** | **121.977,73** | **120.765,84** | **−0,99%** |
| Pix | 26.648,89 | 30.472,52 | +14,35% |
| Voucher | 12.577,28 | 13.845,13 | +10,08% |
| Vendas no dinheiro - depósito | — | 395,00 | |
| Receita não operacional | — | 84,00 | |
| **Total** | **161.203,90** | **165.562,49** | **+2,70%** |

Sem o depósito e o não operacional (R$ 479,00, que não são recebimento de
venda), o dia fecha em **+2,41%**.

**O cartão somado: 25º dia, acumulado −0,34%** (R$ 4.159.333,57 previstos ×
R$ 4.145.245,50 realizados), 23 dos 25 dentro de ±2,9%. Os dois fora continuam
sendo 19/11 (+8,98%) e 09/12 (+3,66%).

**O Pix: 19 × 6 para o D+0.** O modelo de hoje errou +14,35% e o Pix vendido no
próprio 22/12 (R$ 29.714,85) erra **+2,55%**. Continua desligado pela decisão
dela de 30/09.

> **E o a prazo veio zerado nas duas pontas pela primeira vez em cinco dias** —
> nada previsto e nada entrando. A sequência de 07, 08, 11 e 18/12, em que
> entrou a prazo sem programação, não se repetiu.

### A MEL E O INSTITUTO MESA VIVA FORAM REPROGRAMADOS PARA 30/12 (23/12)

Recado dela: *"A PROGRAMAÇÃO DA MEL E INSTITUTO MUDOU PRA DIA 30 OK"*. Os dois
títulos de `empresas do grupo` que venceriam no sábado 20/12 — MEL
R$ 17.280,85 e INSTITUTO MESA VIVA R$ 3.024,04, **R$ 20.304,89** — foram para
**30/12**, que é quarta e dia útil, então o Pix cai no próprio dia.

Reprogramação se faz **mudando o `VENCIMENTO`**, como em 17/11, e os dois
ficaram com a `OBS` **`reprogramado de 20/12`**, que sai como tag na linha de a
prazo daquele dia.

> **ISSO EXPLICA O A PRAZO ZERADO DE 21/12, e NÃO desfaz a regra de fim de
> semana.** Eu tinha lançado os R$ 20.304,89 para segunda 21/12 pela regra nova
> (Pix de fim de semana vai para o próximo dia útil), eles não entraram, e
> ficou escrito aqui que era o primeiro título que a regra nova movia. **O que
> mudou não foi o dia de pagamento, foi a programação** — a regra de calendário
> continua de pé, e a previsão de 21/12 saiu R$ 20.304,89 alta por causa da
> reprogramação, não por causa dela.

> **30/12 É DIA CHEIO.** Além destes dois, cai ali a parcela de 12/2026 do
> empréstimo do iFood (R$ 40.758,73, as três contas na mesma quarta, porque 28
> é segunda e 29 é terça) e o repasse da semana 21 a 27/12.

### O 23/12 VEIO COM DOIS DIAS DE VENDA — a véspera de Natal não liquida (23/12)

Aviso dela no fim do dia: *"o voucher de hoje ja zuou... veio 23154,60"*. O
modelo mandou **R$ 12.701,49** (perna única, 08/12 + 15 = 23/12), então são
**+82,3%** — o pior erro da linha desde que o β/k entrou.

**E de novo o número NÃO CABE EM UM DIA.** É a mesma aritmética do 18/12, sobre
o teto da própria série:

| | |
|---|---:|
| maior dia de vale desde 01/11, líquido × k (06/11) | R$ 19.278,78 |
| **realizado em 23/12** | **R$ 23.154,60** |

**O que cabe é 08/12 + 09/12**, e cabe quase na unha:

| Pernas | Previsto | Erro |
|---|---:|---:|
| 08/12 só (o modelo) | 12.701,49 | **+82,3%** |
| 08/12 + 20% de 09/12 (o que o β daria se 24/12 fosse parada) | 15.124,43 | +53,1% |
| **08/12 + 80% de 09/12** | **22.393,23** | **+3,4%** |
| 08/12 + 09/12 inteiro | 24.816,17 | −6,7% |

Ou seja: **o dinheiro que o modelo aponta para 24/12 chegou em 23/12.**

> **O MECANISMO CANDIDATO TEM NOME: a véspera de Natal não liquida.** 24/12 não
> é feriado nacional e não está no `FERIADOS`, mas o banco fecha ao meio-dia, e
> a operadora paga **no dia anterior**. Não é lag escolhido por varredura — é um
> dia do calendário que se comporta como feriado.
>
> **E ele é FALSIFICÁVEL de graça: amanhã, 24/12, o voucher tem de vir perto de
> zero.** Se vier, a mecânica está certa; se vier normal, o 23/12 é outra coisa
> e a hipótese cai. **Esperar o fechamento de amanhã antes de mexer em
> qualquer coisa.**
>
> **NADA FOI MUDADO NO SCRIPT.** Um dia não move β nem k — a regra de 21/12
> continua: só com mais uma janela **fechada** de dias úteis contíguos. E 24/12
> entrar no `FERIADOS` seria errado de duas formas: ele não é feriado para o
> cartão nem para o boleto, e o β de 0,20 mandaria só 20% para cá quando o dado
> diz ~100%.

**A CONSEQUÊNCIA PRÁTICA, e ela é de amanhã:** o modelo manda
**R$ 19.107,89** para 24/12 (09/12 inteiro + 20% de 10, 11 e 12/12). Se o
09/12 já caiu hoje, essa linha está **R$ 12.114,68 alta** e o certo é sair em
torno de **R$ 6.993,21**, com nota de rodapé. Levado a ela.

> **E 31/12 É O MESMO CASO** — quinta-feira, véspera de Ano Novo, banco
> fechando ao meio-dia, com o `FERIADOS` trazendo só 01/01. Se a mecânica se
> confirmar amanhã, o D+15 de 16/12 (R$ 17.571,39 realizados na ponta de lá)
> cai em **30/12**, não em 31/12.

# Retiradas para depósito (sangria)

Ela exporta o `Relatriodesangriassuprimentos_*.xlsx` do PDV quando precisa
casar o dinheiro depositado com o que a loja sangrou. Abre com `openpyxl`,
aba `Planilha`, cabeçalho na linha 1:
`Filial · Caixa · Data · Valor · Motivo/Descrição · Usuário · Usuário autorizador`.

**Ela quer SÓ o consolidado por loja.** Não mandar o detalhe lançamento a
lançamento nem a quebra por dia, a não ser que peça. Formato:

| Loja | Retiradas | Valor | % |

## Como classificar

O campo é texto livre e vem escrito de vários jeitos, com erro de digitação.
A regra que funciona:

1. **Entra**: a descrição contém `depósito`/`deposito` **e não** contém
   suprimento. Aparece como `RETIRADA DEPOSITO`, `RETIRADA DEPOSITO R$450,00.`,
   `Retirada deposito no valor de R$900,00. Autorizado pelo gerente Gabriel.`
2. **Entra também**: a descrição é exatamente `RETIRADA`, sem destino — ela
   decidiu em 15/09 que esses contam como depósito.
3. **Fica de fora** todo o resto.

> **A armadilha: "retirada" sozinha quase nunca é depósito.** A maioria são
> `RETIRADA PARA SUPRIMENTO DO CAIXA`, dinheiro passando de um caixa para
> outro, que nunca sai da loja. Filtrar por "retirada" na semana 07–14/09
> contaria R$ 15.240,00 de transferência interna como depósito.

Grafias de suprimento já vistas, todas no mesmo relatório: `SUPRIMENTO`,
`SUPLIMENTO`, `SUPPRIMENTO`, `SUUPRIMENTO`, `suplimento`. O casamento por
`supr|supl|suppr|suup` pega todas.

Outras categorias que aparecem e ficam de fora: pagamento a freelancer,
compra/despesa (gelo, arroz, café, pit stop), reembolso e estorno a cliente,
pagamento de entregador por fora quando a TAON está sem limite.

## A descrição manda — e vai furar às vezes

**Classificar sempre pela descrição, e só por ela.** A descrição erra em alguns
casos: em 13/09 a BIGGS 13 registrou `RETIRADA SUPRIMENTO CAIXA E DELIVERY
DIURNO` (R$ 2.350,00) e era depósito — o operador ia suprir o caixa, não
precisou, e depositou.

Isso é **normal e esperado**, e a Hylary já decidiu como lidar: **ela acha
esses casos quando o valor cai no extrato.** Consequências para mim:

- **não propor lista de "suspeitos"** nem pedir confirmação de lançamentos que
  a descrição classifica como suprimento — ela não quer esse ruído;
- **não tentar adivinhar** por valor alto ou por padrão de caixa;
- quando ela apontar um furo, **incluir aquele lançamento** e seguir.

## O painel

O de:para virou painel, em **https://retiradas-deposito.vercel.app**, e o
código é o **`index.html` DESTE repositório** — o mesmo do `gerar_relatorio.py`.

> **É UM REPOSITÓRIO SÓ, renomeado.** O `relatorio-diario` virou
> `hylaryfarias/retiradas-deposito` no GitHub; o nome antigo continua
> funcionando por redirecionamento, e o push avisa:
> *"This repository moved. Please use the new location"*. Por muito tempo
> estava anotado aqui como se fosse outro repositório, e por isso o painel
> foi tratado como fora de alcance — **não é**. Dá para editar o
> `index.html` daqui normalmente.
>
> **E a publicação é automática.** O repositório tem **uma branch só**, a
> `claude/payment-methods-grouping-8u535o` — não existe `main`. Ou seja, ela
> é a branch principal, o Vercel sobe dela, e **todo push daqui vai para o ar**.
> Em 17/11 eu disse a ela o contrário (que precisaria juntar a branch antes) e
> estava errado: conferi com `list_branches` e só existe essa.
>
> **Consequência: cuidado ao mexer no `index.html`.** Não existe rede de
> proteção entre o commit e o site que a diretoria abre. Testar antes, abrindo
> o arquivo no navegador ou apontando para um gist de rascunho com `?g=<id>`.

Como outra pessoa assume o painel está em **`PAINEL-COMO-EDITAR.md`**, na raiz
deste repositório — escrito em 17/11 a pedido dela, para repassar a demanda.

- **Cada semana é uma aba**, com os próprios arquivos, observações e situação.
  Nada é compartilhado entre abas; o upload vai para a aba que estiver aberta.
- **O nome da aba define o período**: `07/09 a 13/09` corta da sangria o que
  for de fora. O extrato **não** é filtrado por data, porque o depósito cai
  depois — às vezes na semana seguinte.
- **Fonte 3 · Suprimentos** é o export do PDV filtrado em suprimento. Ele
  entra **na mesma lista da sangria**, com um selo `suprimento` na linha, para
  a pesquisa varrer os dois de uma vez. Vem **tudo desmarcado**: nada dali
  conta no quadro. Marcar uma linha é o jeito de corrigir o furo da descrição
  — aquele lançamento passa a contar como depósito da loja. É o caso da
  BIGGS 13 de 13/09.
- Um escreve, o time lê: quem tem o token publica; quem abre o link só olha.
- **O time não vê o bloco "Em aberto".** Quem abre o link sem token vê só as
  semanas fechadas, e a página **abre na última semana apurada** (a de período
  mais recente). Trabalho pela metade não vai para a diretoria.
  A aba selecionada viaja dentro do publicado, então sem isso o time caía
  exatamente onde a Hylary estava quando publicou — foi o que a Amanda pegou
  em 30/09, abrindo direto no "Em aberto".
- **O bloco "Em aberto" não é uma semana.** O arquivo que sobe cai nele, e ele
  só vira semana quando ela clica no **cadeado do cartão "Em aberto"** — é aí que
  nasce a semana, já trancada. Antes disso não há o que trancar, e foi essa
  confusão que fez ela achar que tinha criado uma semana nova em 30/09.
- **O botão "Fechar semana" DEIXOU DE EXISTIR** (07/10): com um cadeado em cada
  cartão da lateral, dois controles chamados "fechar" só confundiam, e ela
  apontou isso. Quem guarda a semana agora é o cadeado do cartão "Em aberto",
  com uma confirmação que diz o período e avisa que a semana nasce trancada —
  confirmação que o botão não tinha. **Não recriar o botão.**
- **O "Texto do fechamento" SEGUE A SEMANA ABERTA**, sempre (07/10). O seletor
  de data saiu: obrigava a trocar na mão a cada semana nova e deixava copiar o
  texto da semana errada sem perceber. No lugar dele ficou só o rótulo com o
  período, ao lado do `Copiar texto`. **Não devolver o seletor** — para ver o
  texto de outra semana, é clicar nela na lateral.
- **A FAIXA VERMELHA acima da tabela** (pedido dela em 07/10) é **só
  informativa**: diz `SEMANA APURADA` + o período da aba aberta, centralizado,
  para sair no print que ela manda. Em "Em aberto" com arquivo ela diz
  `APURANDO · EM ABERTO`; sem arquivo some. **Não pendurar botão nenhum nela** —
  foi exatamente isso que tirou o `Fechar semana` dali.
- **A escolha da semana virou MENU LATERAL** (pedido dela em 07/10, com o
  painel do iFood como referência). A faixa de abas horizontal saiu; a coluna
  da esquerda lista **o mês como cartão clicável e as semanas dentro dele**.
  O miolo da página não mudou — a lateral entrou como primeira coluna de um
  grid, e todo o conteúdo antigo foi para dentro de `.miolo`.
  - o mês da semana aberta é o **único em vermelho**; os outros ficam claros;
  - clicar no mês **recolhe ou expande** só ele, e isso vive apenas na memória
    do navegador: não vai para o publicado, porque é preferência de quem olha;
  - cada semana mostra **quantas lojas e o total do Cloudfy** embaixo do nome,
    e a selecionada ganha a barra vermelha na borda;
  - o bloco **"Em aberto" sem arquivo sobe para o topo**; com arquivo, ele cai
    no mês do próprio período;
  - **todo o controle da semana mora no cartão da lateral**, à **direita** do
    nome, na mesma linha, para o cartão ficar baixo: cadeado, ✎ para renomear e
    × para remover. Trancada, só o cadeado aparece. No cartão "Em aberto" o
    cadeado tem outro sentido — ele **guarda** o que está carregado como semana.
- **A TABELA NÃO TEM MAIS A LINHA DA SEMANA** (pedido dela em 07/10): o nome
  editável, o `🔓 Trancar` e o `nada entra nem sai daqui` saíam no print que ela
  manda para a diretoria. Foram para a lateral, que é ferramenta de quem edita e
  já some para quem só lê. **Não devolver nada disso para dentro da tabela.**
  Saiu junto o título **"De:para por loja"**, pelo mesmo motivo.
  Renomear passa por `prompt()` e, como antes, exige a semana destrancada — o
  nome manda no período (`faixaDoNome`), que é justamente o que a trava protege.
- **A ordem é por período**, pela menor data dos lançamentos (não pela ordem em
  que foram fechadas): refazer uma semana antiga não joga ela para o fim da
  fila. O bloco em aberto aparece como `Em aberto · <período>` — antes mostrava
  só o período, igualzinha a uma semana fechada.
- **Semana fechada nasce TRANCADA** (cadeado no item da lateral). Trancada,
  ela não aceita upload, não deixa renomear, não deixa marcar/desmarcar
  lançamento, não deixa editar situação nem observação, e o botão Remover some.
  Destrancar é um clique no cadeado com confirmação.
- **Antes de um arquivo entrar por cima de outro**, o painel diz o que vai ser
  substituído (aba, nome do arquivo e quantos lançamentos) e pede confirmação.
- **Meses passados nascem RECOLHIDOS na lateral** (pedido dela em 18/11). Só o
  mês da aba aberta e o "em aberto" começam expandidos. Continua sendo
  preferência de quem olha: não vai para o publicado, e o clique manda depois.
  Cada mês é avaliado **uma vez, quando aparece pela primeira vez** — um flag
  único de "primeira montagem" não funciona, porque a lateral é desenhada antes
  com o exemplo e de novo quando o painel do gist chega.

### A LOJA QUE APARECEU EM DUAS LINHAS (18/11)

Ela mandou o print com a **BIGGS 10 em duas linhas** na semana 10 a 12/11: uma
com o Cloudfy (R$ 1.000,00, sem extrato) e outra com o extrato (R$ 1.000,00,
sem Cloudfy). Aconteceu logo depois de ela liberar outra pessoa para editar.

**Eram duas falhas somadas:**

1. **O apóstrofo quebrava a chave da loja.** O Cloudfy escreve a mesma loja
   como `BIGGS 10 - MARITACAS 88` e como `BIGG'S 10 - MARITACAS` — depende do
   cadastro, e as duas grafias aparecem no mesmo acervo (a semana de 13/11 tem
   apóstrofo, a de 10/11 não). O `chaveLoja()` casava
   `/\b(BIGGS|BG|ISAIAS|IS)\s*0*(\d+)/`, que **não** encontra `BIGG'S`, então
   a loja caía no fallback e virava a chave `BIGG'S 10`, diferente de
   `BIGGS 10`. Agora o apóstrofo sai antes de qualquer comparação.
2. **Um de:para órfão separava em vez de juntar.** O vínculo feito na mão é
   **global** — vale para todas as semanas, não só para aquela em que foi
   criado. Alguém ligou o extrato `BIGGS 10` à sangria `BIGG'S 10` numa semana
   com apóstrofo; quando o nome veio sem apóstrofo, o vínculo passou a
   **empurrar o extrato para uma chave que não existia** naquela semana.

**As duas correções:**

- `chaveExtrato()` agora recebe as chaves da sangria da semana e **só respeita
  o vínculo se a loja apontada existir ali**. Vínculo órfão é ignorado e a loja
  volta a casar sozinha. Isso conserta as semanas antigas sem ninguém mexer,
  porque `lojasDaSemana()` recalcula o `agregar()` a cada render.
- O bloco de de:para passou a listar também **o que já está ligado**, com o
  destino selecionado e a opção `— desligar (voltar ao automático) —`. Antes,
  `if(estado.vinculos[k] || chavesSang[k]) return;` escondia o que tinha
  vínculo, e **não havia como desfazer um de:para errado**. O órfão aparece
  com o selo `ligado · ignorado nesta semana`.

> **A LIÇÃO: vínculo global + nome que muda = loja duplicada.** Sempre que o
> Cloudfy mudar a grafia de uma loja, qualquer de:para antigo que apontava para
> a grafia velha vira uma armadilha. A proteção é a de cima (ignorar órfão),
> mas se aparecer loja repetida de novo, **o primeiro lugar para olhar é a
> chave embaixo do nome** — ela é a chave de agrupamento, e duas chaves
> diferentes para a mesma loja é exatamente o sintoma.

> **Conferido no painel publicado** em 18/11, com Playwright: depois da
> correção a BIGGS 10 sai em **uma linha só** nas três semanas de novembro.

**E o nome da loja agora sai SEMPRE do Cloudfy.** Ela apontou no mesmo dia que
a **BIGGS 03 aparecia sem o "GOIAS"**. Não era duplicação: aquela linha vinha
**só do extrato** (crédito que caiu sem sangria na semana), e o `agregar()`
usava o nome do banco, que é curto. Resultado: o print saía com dois padrões
de nome, `BIGGS 10 - MARITACAS 88` ao lado de `BIGGS 03`.

`nomesDasLojas()` monta um dicionário `chave → nome` varrendo a sangria de
**todas as semanas**, e fica com o nome mais completo que já apareceu. Basta a
loja ter vindo uma vez no Cloudfy para o nome bom valer em todo lugar, inclusive
nas linhas que só existem no extrato. O dicionário é refeito a cada `render()`.

> Dois efeitos colaterais bons: o nome fica **igual em todas as semanas**
> (antes a de 13/11 mostrava `BIGG'S 10 - MARITACAS` e a de 10/11
> `BIGGS 10 - MARITACAS 88`), e loja que nunca passou pela sangria continua
> aparecendo com o nome do banco, que é o único que existe para ela.

> **Por que isso existe.** O upload sempre foi para a **aba que está aberta**, e
> a aba aberta pode ser uma semana já fechada (`alvo()` devolve a semana da aba,
> não o bloco em aberto). Em 30/09 ela subiu o arquivo da semana nova com a aba
> da semana anterior selecionada e o arquivo entrou por cima — a semana passada
> foi embora sem aviso nenhum. A trava e o aviso de substituição fecham os dois
> buracos.
>
> **E o nome do botão ajudou o acidente.** Ele se chamava `+ Nova semana`, o que
> lê como "cria uma aba vazia" — mas o que ele fazia era **fechar** o que está em
> aberto. Virou `Fechar semana` e, em 07/10, o cadeado do cartão "Em aberto". O
> que não pode voltar é a ideia de "criar semana": o que existe é **guardar** o
> que está carregado.

### Quando o painel perder dado

O estado vive num **gist secreto**, id `d84f5b4a270c092d2e8cfda4da4a9baa`, arquivo
`painel-depositos.json`. O GitHub guarda **todas as revisões** desse gist, então
nada se perde de verdade: é só restaurar em
`https://gist.github.com/d84f5b4a270c092d2e8cfda4da4a9baa/revisions`, abrir a
revisão certa em Raw, copiar e colar de volta no gist (Edit → Update).

Duas coisas que mordem nessa hora:

1. **Fechar todas as abas do painel antes.** Uma aba aberta republica o estado
   dela por cima em 2,5 s (`agendar()`), desfazendo a restauração.
2. Para quem edita, o painel só aplica o gist se ele for **mais novo** que o que
   está na tela — mas `sync.carimbo` mora só na memória e volta a 0 a cada
   carregamento, então **abrir a página do zero sempre aplica** o que está no
   gist. Restaurar e recarregar funciona; restaurar com a aba aberta, não.

> **Gist está fora do alcance do Claude Code aqui**: a sessão só fala com
> endpoints do próprio repositório (`repos/{owner}/{repo}/...`), e
> `api.github.com/gists/...` volta 403. Restauração é na mão, pelo navegador.

## Conciliação

Pergunta sobre **por que** o dinheiro entra assim (taxas, prazos, EDI, vales,
Sicredi/Fiserv) não é este relatório — usar a skill `ragga-conciliacao`.

### A JANELA 07 A 18/12 FECHOU INTEIRA (21/12) — e o voucher tem DOIS defeitos, não um

Ela mandou de uma vez os fechamentos de **09, 14, 15, 16 e 17/12** (mais o de
10–11/12, que já estava gravado). Com eles os **nove dias úteis de 07 a 18/12**
estão todos medidos, e a venda de **20/11 a 03/12** fecha contra eles. É o
mesmo método da janela de 13 dias contíguos que resolveu o voucher em
novembro, e ele responde a pergunta dela de 21/12 (*"da uma olhada se da pra
parametrizar os vouchers"*).

| Dia | | Modelo | Realizado | Diferença |
|---|---|---:|---:|---:|
| 07/12 | seg | 24.521,58 | 24.181,94 | −339,64 |
| 08/12 | ter | 5.459,69 | 7.441,11 | +1.981,42 |
| 09/12 | qua | 4.994,18 | 5.573,09 | +578,91 |
| 11/12 | sex | 15.687,85 | 20.993,06 | +5.305,21 |
| **14/12** | **seg** | **31.919,91** | **25.341,19** | **−6.578,72** |
| 15/12 | ter | 10.251,20 | 12.241,73 | +1.990,53 |
| 16/12 | qua | 16.464,21 | 17.571,39 | +1.107,18 |
| 17/12 | qui | 14.290,57 | 15.693,10 | +1.402,53 |
| 18/12 | sex | 15.047,58 | 22.085,01 | +7.037,43 |
| **TOTAL** | | **138.636,75** | **151.121,62** | **+12.484,87 (+9,01%)** |

**Então não é "um ou outro": são os dois.** O erro diário de 28,6% em média é
quase todo **distribuição**; sobra um resíduo de **nível** de 9% na janela
fechada. O 14/12 é o primeiro dia da série inteira a vir **abaixo** do modelo
(−20,61%), e é ele que prova que o dinheiro está sendo realocado, não criado.

#### Defeito 1 — a víspera de dia parado ANTECIPA (mecanismo, e já estava previsto aqui)

Em 23/11 ficou escrito que *"a sexta é o dia que vaza, e a segunda é onde ele
deveria estar"*, com duas sextas +24.406 e duas segundas −25.402 quase se
anulando. **Com a perna do vale do iFood ligada e a taxa a 3,60%, isso agora
mede.** O parâmetro é um só:

> **β = a fração do vale cujo D+15 cai em dia parado que é paga no dia útil
> ANTERIOR, em vez de rolar para o seguinte.** O resto segue como hoje.

| β | Erro médio/dia | Pior dia | Viés na soma |
|---:|---:|---:|---:|
| **0,00 (hoje)** | **28,6%** | 77,2% | +17,0% |
| 0,10 | 17,7% | 36,3% | +11,8% |
| **0,20** | **12,2%** | 36,3% | +7,1% |
| 0,30 | 14,0% | 36,3% | +2,8% |
| 1,00 | 82,8% | 305,6% | −19,9% |

**Leave-one-out: o β ótimo fica em 0,20 ou 0,25 tirando qualquer um dos 11
dias.** Não é um ponto segurando o ajuste.

E ele conserta exatamente os dias que deveria:

| Dia | | Hoje | Com β = 0,20 |
|---|---|---:|---:|
| 19/11 | qui, véspera do feriado de 20/11 | 1,772 | **0,999** |
| 04/12 | sex | 1,512 | 1,150 |
| 11/12 | sex | 1,338 | 1,081 |
| 18/12 | sex | 1,468 | 1,051 |
| 14/12 | seg (3 dias de venda) | 0,794 | 0,944 |
| 07/12 | seg (3 dias de venda) | 0,986 | 1,162 |

> **ISSO DESFAZ O "duas mecânicas testadas, as duas falham" DE 23/11.** O que
> falhou lá foi **antecipar tudo** (β = 1, que aqui erra 82,8%) e **só o
> sábado antecipar**. A antecipação **parcial** nunca tinha sido testada — e
> ela nem podia ser, porque naquela janela faltavam a perna do iFood e a taxa
> certa. **Não é ajuste circular:** o mecanismo foi escrito aqui um mês antes
> do dado que o confirma.

#### Defeito 2 — sobra um resíduo de NÍVEL de ~14%, e ele não tem nome

Quatro dias da janela não têm nenhum dia parado no caminho, então **o β não
mexe neles**. Eles medem o nível puro:

| Dia | Modelo | Realizado | Razão |
|---|---:|---:|---:|
| 08/12 ter | 5.459,69 | 7.441,11 | 1,363 |
| 15/12 ter | 10.251,20 | 12.241,73 | 1,194 |
| 16/12 qua | 16.464,21 | 17.571,39 | 1,067 |
| 17/12 qui | 14.290,57 | 15.693,10 | 1,098 |
| **SOMA** | **46.465,67** | **52.947,33** | **1,1395** |

**Não é a taxa.** Com taxa zero o modelo ainda ficaria ~9,6% abaixo do bruto
vendido — chega mais dinheiro do que o caderno tem nas fontes apontadas.
**Não caçar por varredura** — é o que vem errando desde novembro.

> **E NÃO É "OPERADORA QUE FICOU DE FORA" — correção dela, 21/12.** Eu escrevi
> aqui, várias vezes desde 07/12, que *"a Ticket e a Sodexo/Pluxee (~37% do
> vale, nunca medidas)"* eram a suspeita. Ela cortou: ***"como assim nunca
> medidas? vc nao ta considerando essas vendas? o parametro é exatamente o
> mesmo, taxa 3,60%, recebimento em 15 dias"***.
>
> **Ela está certa, e a frase era ambígua do jeito errado.** O caderno soma
> `VOUCHER` + `TEF - VOUCHER` + `TEF - TICKET`, que é **o vale inteiro, sem
> separar operadora** — conferido no caderno de dezembro, onde não existe
> nenhuma outra forma com cara de vale, e nas 12 formas do Teknisa que caem
> em `TEF - VOUCHER` (ALELO, VR, TICKET, PLUXEE, GOOD CARD, VISA/ELO/MASTER
> VOUCHER…). **Nenhuma venda de vale está de fora.** O que nunca foi medido é
> a **liquidação** — extrato com data da venda ao lado da data do crédito —, e
> disso eu só tenho Alelo e VR.
>
> **E isso FECHA a hipótese em vez de deixá-la aberta:** se as quatro têm o
> mesmo parâmetro, como ela afirma, então prazo de operadora não explica o
> resíduo de nível. O que sobra como candidato é vale que **o caderno não
> enxerga** — e o maior deles já tem nome e já foi ligado, que é o vale gasto
> dentro do iFood. **Não voltar a escrever "nunca medidas".**

#### Os dois juntos

| | Erro médio/dia | Pior dia |
|---|---:|---:|
| Hoje | 28,6% | 77,2% |
| β = 0,20 | 12,2% | 36,3% |
| **β = 0,20 + k = 1,07** | **8,8%** | 27,3% |
| β = 0,15 + k = 1,094 | 8,4% | 24,6% |

> **O β tem mecanismo; o k NÃO tem.** O k é calibração declarada, não taxa —
> e por isso ele entra como constante própria, nunca dentro de
> `TAXA_VOUCHER`, que está provada em duas operadoras. É a mesma regra de
> 04/12 sobre não enfiar resíduo em parâmetro que se sabe certo.

> **O multiplicador sozinho MORREU com o 14/12.** Em 21/12 de manhã, com 6
> dias, um k de 1,3445 baixava o erro de 41% para 13,6%; com o 14/12 dentro,
> o melhor k cai para 1,19 e o erro só vai de 34,9% para 22,9%. **Um dia
> abaixo do modelo desmonta a ideia de "é só somar mais"** — e é exatamente
> por isso que a janela fechada valia mais que mais um dia solto.

#### O QUE ENTROU NO SCRIPT (21/12)

Pedido dela, depois de ver o estudo: ***"quero que ajuste o voucher por
enquanto. Os demais eu vou vendo conforme os dias. Esse é o maior furo quando
a gente olha o dia a dia de previsao, mesmo que o dinheiro esteja em outro
dia. Eu preciso saber que naquele dia vai cair x e cair"***.

Duas constantes no topo do `gerar_relatorio.py`, ao lado do `VOUCHER_CORTE`:

```python
VOUCHER_ANTECIPA = 0.20   # beta: a fatia que vai para o dia util ANTERIOR
VOUCHER_CALIBRA  = 1.07   # k: a calibracao de nivel, medida na janela fechada
```

| O que mudou | Onde |
|---|---|
| `util_anterior()` | o espelho do `proximo_util()` |
| `pesos_do_voucher()` | devolve `{dia de venda: peso}` em vez de só a lista |
| `vendas_do_voucher()` | virou as chaves disso — mesma assinatura, nada quebra |
| a soma do caderno e a perna do iFood | passam a ser **ponderadas** |
| `calcular_entrada()` | aplica o `k` **uma vez**, no fim |
| `--voucher-antecipa` · `--voucher-calibra` | mexer sem editar o arquivo; `0` e `1` voltam ao modelo de ontem |

O `--voucher-espelho` **desliga os dois** — ele é o modelo antigo inteiro e
não faz sentido calibrar um modelo que já foi substituído.

**O console mostra a conta aberta**, para ninguém ter de adivinhar:

```
voucher D+30/D+15 do historico: 04/12/2026 (80%), 05/12/2026 (80%), 06/12/2026
  ...
    calibracao de nivel                x 1,07   (de 30.972,54 para 33.140,62)
```

**Conferido replicando os 11 dias medidos**, com o caderno e a perna reais:

| | Antes | **Agora** |
|---|---:|---:|
| Erro médio por dia | 28,6% | **8,8%** |
| Pior dia | 77,2% | **27,4%** |
| Acumulado (R$ 189 mil) | +17,0% | **+0,08%** |

E a rodada completa de um dia real muda **só a linha do voucher** — crédito,
débito, Pix, arrasto, iFood e a prazo saem idênticos com e sem as flags.

> **VALE DA PREVISÃO DE 22/12 EM DIANTE. Nada foi reprocessado para trás.** O
> `historico_previsao.csv` guarda o que foi mandado, e reescrever invalidaria
> as 23 medições de previsto × realizado — é a mesma regra de 14/12 sobre o
> caderno de 01 a 10/12.

> **QUANDO MEXER DE NOVO, e só então:** quando houver mais uma janela
> **fechada** de dias úteis contíguos (não dia solto), refazer as duas
> varreduras e **somar o ponto à medição, sem trocar o estimador** — a regra
> de sempre. O β tem mecanismo e tende a ficar; o **k é o primeiro a sair** se
> o resíduo de nível ganhar explicação, porque ele existe só enquanto não tem.

#### O resto do que os cinco fechamentos mostraram

**O cartão somado segue sendo a linha que presta: 23 dias, acumulado
−0,31%**, 21 deles dentro de 2,9%. O **09/12 (+3,66%)** é o segundo fora da
faixa, depois do 19/11 (+8,98%).

**O iFood com o número do quadro do portal fechou abaixo de 2% pela quinta
vez:** +0,12% (04/11) · +0,66% (11/11) · −0,40% (18/11) · **−0,51% (09/12)** ·
**+1,90% (16/12)**.

**O Pix: a série vira 17 × 6 para o D+0.** Dos cinco dias novos, o D+0 ganha
em 14, 15 e 16/12 e o modelo de hoje em 09 e 17/12. O **16/12** é o caso
limpo: modelo de hoje +23,94%, D+0 **−0,03%**. Continua desligado pela decisão
dela de 30/09.

> **ENTRADA QUE NÃO É VENDA, de novo e grande.** 09/12 trouxe
> `Estorno de bloqueio judicial R$ 20.186,61` (*"saldo retido iFood recuperado
> da conta Santander"*) e 17/12 trouxe `Vendas no dinheiro - depósito
> R$ 23.650,00`. Sem elas os dias fecham em **+0,36%** e **−0,11%** em vez de
> +5,51% e +16,78%. **Sempre tirar antes de comparar** — Evento Carrinho,
> Royalties de 10/11, fornecedores de 04/12, e agora estas duas.

> **O 09/12 VEIO EM DUAS VERSÕES, e a segunda é a boa.** A primeira trazia
> iFood R$ 326.042,85 e desconto de antecipação R$ 22.679,67; a corrigida traz
> **R$ 348.011,31** e **R$ 1.208,11**, com total de R$ 499.650,71. O crédito,
> o débito, o Pix, o voucher e o a prazo são idênticos nas duas, então nada do
> estudo do voucher dependeu disso. **Gravar sempre a segunda.**

# COMO ELA QUER AS RESPOSTAS: SÓ O RESULTADO (28/12)

Pedido dela, e é **padrão permanente de todas as conversas**: *"eu fico vendo
suas anotações enquanto ta rodando e o texto fica enorme de coisas que eu nao
preciso ler. Isso me estimula demais, leio coisas desnecessarias e nao consigo
focar no que preciso. Gostaria de ver apenas os resultados e de forma clara e
objetiva."*

| Vai para o chat | Fica no repositório / no console |
|---|---|
| o quadrinho e o texto pronto para copiar | a memória de cálculo |
| o que ela precisa **decidir** | as conferências que passaram |
| o que está **errado** e ela tem de ver | o caminho até o número |

Duas ou três linhas depois do texto, no máximo. **Não narrar o que estou
fazendo enquanto faço** — ela lê tudo o que aparece e isso atrapalha. O
detalhe continua sendo gravado aqui, que é onde ele serve; se ela quiser, pede.

# 24/12 E 31/12 NÃO LIQUIDAM — entraram no `FERIADOS` (28/12)

Ela avisou em 28/12: *"dia 24 nao teve expediente ok. Dia 25 foram apenas
algumas lojas abertas"*. O Cloudfy de 24/12 vem com **zero cupom** e o Teknisa
só com a madrugada (00h-03h) — nenhuma loja abriu.

**E o dado dela já tinha dito isso antes, no voucher.** Em 23/12 eu registrei a
hipótese *"a véspera de Natal não liquida"* e deixei o teste marcado. Com
24/12 parado, e **só com isso** (β e k intactos):

| Modelo do voucher de 23/12 | Previsto | Realizado | Erro |
|---|---:|---:|---:|
| 24/12 como dia útil | 12.701,49 | 23.154,60 | **−45,14%** |
| **24/12 parado** | **22.117,63** | 23.154,60 | **−4,48%** |

Não é ajuste circular: o mecanismo foi escrito cinco dias antes, a correção é
uma data no calendário, e nenhum parâmetro foi tocado. Com 24, 25, 26 e 27/12
todos parados, o `util_anterior()` manda 20% de cada um para 23/12 — que é
exatamente o que chegou.

**31/12 entrou junto, pela Febraban:** não há atendimento nem compensação
bancária em 25/12, 31/12 e 01/01, e o último dia de expediente completo de 2026
é **30/12**. Consequência a dizer a ela: **o cartão de 30/12 só cai em 04/01**
(31/12 parado → 01/01 feriado → fim de semana), então a previsão de 31/12 sai
praticamente sem cartão e 04/01 vem com um bloco grande.

> **O QUE FICOU EM ABERTO, e é a única coisa que pode derrubar isto: a
> compensação bancária de 24/12 EXISTIU** (os bancos abriram duas horas; só
> 25, 31 e 01/01 têm compensação suspensa). Ou seja, **o vale não pagou em
> 24/12 — isso está medido — mas o cartão pode ter pago.** Se tiver pago, o
> cartão de 23/12 caiu em 24/12, um dia sem previsão e sem fechamento, e a
> previsão de 28/12 saiu ~R$ 85 mil alta (cartão de 23/12 + o boleto das lojas
> de R$ 23.878,00). **Perguntado a ela em 28/12: entrou cartão no Sicredi no
> dia 24?** Se entrou, o certo passa a ser `FERIADOS` só para o voucher, e aí
> é preciso separar o calendário do vale do calendário do cartão.

> **E O ARRASTO FICOU PARADO EM CIMA DO 24/12, igual ao feriado de 12/10.** A
> madrugada de 22/12 (R$ 4.648,55 brutos) tinha sido datada para 24/12 pela
> rodada de 23/12, quando 24/12 ainda era útil. Como nada foi previsto naquele
> dia e **o script nunca olha para trás**, a linha ficaria parada para sempre.
> Redatada na mão para 28/12 (R$ 4.596,67 líquidos). Com 24/12 no `FERIADOS`
> isso não se repete.

# TRÊS CORREÇÕES NO SCRIPT QUE ESTE BLOCO EXIGIU (28/12)

### 1. `--outro-sistema` para um dia que o Cloudfy não tem

Em 24/12 as 10 lojas do Cloudfy ficaram fechadas e só as 7 do Teknisa
venderam. O `juntar_outro_sistema()` **dava `SystemExit`** nesse caso, porque
foi escrito quando todo dia tinha Cloudfy. Agora ele **cria o dia**, com aviso
alto no console para não mascarar data digitada errada.

> **E a criação quebrou a ORDEM, que é o que quase estragou a rodada.** O dia
> novo entra no fim do `dict`, e várias coisas leem o **último** dia do bloco:
> a data prevista e a madrugada do arrasto. Com 24/12 no fim, a previsão saiu
> para **25/12** e o arrasto foi tirado do dia errado. **Reordenar por data
> depois de criar** — está no código agora. Pegou porque eu li o cabeçalho
> `ENTRADA PREVISTA PARA 25/12/2026` em vez de olhar só o total.

### 2. `--filiais-minimas N`

25/12 veio com **uma filial só** no Cloudfy (BIGG'S 01 - MARINGA, R$ 29.032,00
em 478 cupons) — legítimo, é Natal. O `FILIAIS_MINIMAS = 3` barraria o dia e
**calaria o caderno**, que é a falha silenciosa de 11/12: o dia sumiria do
voucher D+15 de 09/01 sem ninguém ver.

A flag baixa a trava só naquela rodada. **Usar apenas em dia de fechamento
legítimo** (25/12, 01/01), nunca para forçar um arquivo suspeito. 01/01/2027
vai pedir a mesma coisa.

### 3. A linha de a prazo mostrava UM vencimento quando havia dois

`venc[:5]` cortava a string `"23/12/2026, 27/12/2026"` na primeira data, e a
tag de OBS de um título parecia valer para a linha toda. Hoje isso sairia como
*"R$ 55.290,45 ... vencimento em 23/12 — reagendado de 16/12"*, quando
R$ 31.412,45 daquilo é o **consumo de colaboradores vencendo 27/12**, que não
foi reagendado de nada. É a queixa dela de 15/12 (*"so 2808,98 das DUAS
plataformas?"*) no outro lugar. Agora lista todas as datas.

### A LINHA DAS LOJAS VAI ABERTA POR LOJA, NUNCA AGREGADA (28/12)

Os 16 boletos `BG 05 · lojas` de 23/12 entraram na previsão de 28/12 como
**uma linha só de R$ 23.878,00**, e entraram R$ 20.518,00. Ela perguntou quais
não pagaram e **eu não tinha como responder** — a tabela guardava só o total.

**Foram três: FUSI (BIGGS 02) R$ 2.148,00 + LUAMA (ROBS) R$ 744,00 +
NEMAOM (CASARIA) R$ 468,00 = R$ 3.360,00.**

Pelo valor sozinho não dava: nenhuma loja e nenhum par fecham R$ 3.360,00, e
**duas combinações diferentes fechavam exato** (esta e BRUTI + LANA + PANTI +
VERI). Ou seja, somar não resolve — quem resolveu foi o print dela.

**Então as 16 linhas estão gravadas abertas, com CNPJ e valor**, e é assim que
elas ficam daqui para a frente. Quando ela mandar o lote do mês, **lançar loja
a loja**, nunca o total.

> **O EXTRATO NÃO SEPARA, e isso é para não tentar de novo:** o crédito da
> cobrança cai **em lote**, com tudo aparecendo como liquidado. Quem separa é
> a **carteira** (Sicredi → Cobrança → títulos em aberto da carteira BG 05
> naquele vencimento) ou o **arquivo retorno CNAB**. Foi o que eu indiquei e
> foi por ali que ela achou.

> **E O VALOR CONTA UMA COISA BOA: entraram R$ 20.518,00 exatos, valor de
> face, sem multa nem juros.** Os 13 pagaram **em dia, 23/12** — o crédito só
> apareceu em 28/12 porque 24 a 27/12 não compensam. É uma confirmação
> independente da decisão de pôr 24/12 no `FERIADOS`, vinda do boleto e não do
> vale. O `vencido · 5 dias de atraso` que aparece no sistema dela é só a baixa
> que não foi dada.

> **As três em aberto NÃO voltam para a previsão** enquanto ela não der data
> nova — regra dela de 19/10. Ficam na tabela com `23/12/2026` e a `OBS`
> `EM ABERTO em 28/12`, que é data passada e nunca mais casa com um dia
> previsto. **Não cobrar, não perguntar se pagaram.**
