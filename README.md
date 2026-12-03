# APS 05 — Algoritmos de Escalonamento de Processos

Simulador de dois escalonadores **preemptivos**, **Round Robin** e **Prioridade**, para a disciplina
de Arquitetura de Computadores e SO (UFPE/CIn). O programa lê um `.txt` com os processos, simula a
CPU milissegundo a milissegundo e grava um relatório `.txt` com as métricas e a linha do tempo de
cada algoritmo.

Usa só Python 3 e a biblioteca padrão. Não precisa instalar nada.

---

## Como executar

```bash
python3 escalonador.py <arquivo_entrada> [arquivo_saida]

# exemplos
python3 escalonador.py entradas/EntradaProcessos.txt      # -> saidas/Saida_EntradaProcessos.txt
python3 escalonador.py entradas/Teste2.txt minha_saida.txt
```

Sem `arquivo_saida`, o relatório vai para `saidas/Saida_<NomeDaEntrada>.txt`. Ele também é
impresso no terminal. Com entrada inválida, o programa mostra uma mensagem com o número da linha
e o problema, e termina com código 1.

Testes:

```bash
python3 -m unittest discover testes -v
```

---

## Formato da entrada

```
5,20,1          <- nProc,quantum,tTroca
1,0,1,50        <- ID,Tch,Prio,Tcpu   (nProc linhas)
2,1,0,15
...
(linhas seguintes: ignoradas — podem ter legendas)
```

- Todos os valores são inteiros (ms). `nProc ≥ 1`, `quantum ≥ 1`, `tTroca ≥ 0`, `Tch ≥ 0`, `Tcpu ≥ 1`, IDs únicos.
- Espaços em volta dos valores e linhas em branco são tolerados. Arquivos em UTF-8 ou Latin-1.

## Formato da saída

1. Cabeçalho: nome da entrada, `nProc`, `quantum`, `tTroca` e a tabela dos processos.
2. Uma seção para cada algoritmo (`=== ROUND ROBIN (quantum = X ms) ===`, `=== PRIORIDADE (preemptivo) ===`) com:
   - tabela `ID | Tch | Prio | Tcpu | Tfim | Retorno | Espera`;
   - tempo médio de retorno e de espera;
   - número de chaveamentos, tempo total em chaveamentos e overhead (fração e %);
   - tempo total para executar todos os processos;
   - linha do tempo, um intervalo por linha: `[ini - fim) P<ID> | Escalonador | Ocioso`;
   - diagrama de Gantt ASCII compacto (não proporcional).
3. Quadro comparativo RR × Prioridade.

---

## Convenções adotadas

O enunciado deixa alguns detalhes em aberto. As regras abaixo estão implementadas e
comentadas no código (`src/round_robin.py`, `src/prioridade.py`, `src/metricas.py`).

| # | Convenção | Justificativa |
|---|---|---|
| 1 | Tempo discreto em ms, valores inteiros; a simulação avança 1 ms por vez. | Simples de explicar e de rastrear à mão; dá a linha do tempo exata. |
| 2 | Em cada instante t, as chegadas (`Tch == t`) entram nos prontos **antes** de qualquer decisão; chegadas simultâneas entram em ordem crescente de ID. | O enunciado pede desempate por ID. Um processo que chega em t já pode ser escolhido em t. |
| 3 | A troca de contexto (`tTroca` ms, rótulo `Escalonador`) só acontece quando um processo **sai** da CPU (término ou preempção) **e** há alguém pronto para entrar. Não há troca em t=0, depois de CPU ociosa nem depois do último processo. | Troca de contexto = salvar um processo e carregar outro. Sem processo para salvar, ou sem processo para carregar, não há o que trocar. |
| 4 | O processo que assume a CPU é escolhido no **fim** da troca, incluindo os que chegaram durante a troca (e no instante exato em que ela termina). | O escalonador decide com a informação mais recente; a troca é o tempo do próprio escalonador. |
| 5 | **RR:** fila FIFO; processo novo vai para o fim. Quando o quantum expira: com fila, o processo vai para o **fim** (depois das chegadas do mesmo instante) e há troca; com fila vazia, continua **sem troca**, com quantum reiniciado. Se terminar antes do quantum, a troca é imediata. | Comportamento clássico do RR. O enunciado pede a troca imediata no término. Trocar um processo por ele mesmo seria overhead sem sentido. |
| 6 | **Prioridade:** escolhe o pronto de menor `(Prio, ID)`. A cada instante, se houver pronto com prioridade **estritamente** maior (número menor), o atual é preemptado (volta aos prontos com o tempo restante). Prioridade igual **não** preempta. | Preemptar por empate só gastaria trocas sem ganho de prioridade (evita "ping-pong"). |
| 7 | `Retorno = Tfim − Tch`; `Espera = Retorno − Tcpu` (todo o tempo pronto sem executar, inclusive o perdido em trocas); `Tempo total` = instante em que o último processo termina; `Overhead = nTrocas × tTroca / Tempo total` (4 casas e %). Médias com 2 casas (arredondamento meio-para-cima). | Definições do enunciado. As métricas são calculadas com frações exatas e só arredondadas na impressão. |

---

## Estrutura do código

```
escalonador.py            ponto de entrada (CLI): lê, simula os dois, gera e grava o relatório
src/
  leitura.py              parser da entrada + validação (ErroEntrada com nº da linha)
  modelos.py              dataclasses Processo, Entrada, Resultado; rótulos; chegadas_no_instante()
  round_robin.py          simular_round_robin(processos, quantum, t_troca) -> Resultado
  prioridade.py           simular_prioridade(processos, t_troca) -> Resultado
  metricas.py             calcular_metricas(Resultado) -> Metricas; agrupar_intervalos()
  saida.py                gerar_relatorio(...) -> str (tabelas, linha do tempo, Gantt, comparativo)
entradas/                 EntradaProcessos.txt (enunciado), Teste1.txt, Teste2.txt
testes/
  rastreio_manual_*.md    execução manual instante a instante
  esperado/Saida_*.txt    saídas esperadas escritas à mão a partir dos rastreios
  test_escalonador.py     24 testes (unittest)
saidas/                   saídas geradas pelo programa
```

**Como cada simulador funciona:** um laço `while` onde cada volta é um instante `t`. Antes de
executar o ms `[t, t+1)`, ele: (1) admite as chegadas; (2) trata término **ou**
preempção (fim de quantum no RR, prioridade maior na Prioridade), começando uma troca se há
alguém pronto; (3) se a troca acabou, escolhe o próximo; (4) se a CPU está livre, alguém entra
direto. Depois executa 1 ms e grava o rótulo (`P<ID>`, `Escalonador` ou `Ocioso`). A lista de
rótulos *é* a linha do tempo; `agrupar_intervalos` junta os ms consecutivos iguais.

---

## Testes (tarefa de teste do enunciado)

| Arquivo | O que exercita |
|---|---|
| `Teste1.txt` | O exemplo do enunciado (5 processos, quantum 20, tTroca 1). |
| `Teste2.txt` | Casos de borda (quantum 3, tTroca 2): chegadas simultâneas com IDs fora de ordem no arquivo, término antes do quantum, quantum expirando com fila vazia, preempção numa chegada, chegada com prioridade igual (não preempta), CPU ociosa e chegada durante uma troca. |

As saídas esperadas (`testes/esperado/`) foram montadas à mão a partir dos rastreios em
`testes/rastreio_manual_*.md`, **sem** usar o programa. O teste `TestSaidaContraEsperado` compara
o relatório gerado com elas, ignorando diferenças só de espaço. Os outros testes cobrem o parser e
cada convenção em cenários mínimos.

---

## Roteiro de apresentação (≈ 5 min)

1. **(30 s) O problema.** Mostrar `entradas/EntradaProcessos.txt`: primeira linha
   `nProc,quantum,tTroca`, depois um processo por linha; as legendas no final são ignoradas.
2. **(30 s) Rodar ao vivo.** `python3 escalonador.py entradas/EntradaProcessos.txt` e mostrar que
   `saidas/Saida_EntradaProcessos.txt` foi criado.
3. **(1 min 30) Código do RR** (`src/round_robin.py`). Percorrer o laço: chegadas → término /
   fim de quantum → fim da troca → CPU livre → executa 1 ms. Destacar as duas linhas com `if fila:`,
   que são as que impedem troca sem necessidade.
4. **(1 min) Código da Prioridade** (`src/prioridade.py`). Mesmo esqueleto; a diferença é a
   condição de preempção `min(prontos).prio < atual.prio` (estritamente menor) e a escolha por `(Prio, ID)`.
5. **(1 min) Ler o resultado.** Linha do tempo do RR: `[0-20) P1`, `[20-21) Escalonador`… e
   `[206-246) P4` (quantum expirou em 226 com fila vazia, então não houve troca). Na Prioridade:
   `[0-1) P1` e a preempção em t=1 pela chegada de P2. Mostrar o quadro comparativo.
6. **(30 s) Testes.** `python3 -m unittest discover testes -v` e abrir um rastreio manual.

### Perguntas prováveis

- **Por que não há troca em t=0?** Troca de contexto é salvar o estado de quem sai e carregar o de
  quem entra. Em t=0 (e depois de CPU ociosa) não há ninguém saindo, então o processo é carregado
  direto. Pela mesma lógica, não há troca depois do último processo: não há ninguém para entrar.
- **O que acontece quando o quantum expira com a fila vazia?** O processo continua na CPU com um
  quantum novo e **sem troca** (no exemplo: P4 em t=226). Trocar o processo por ele mesmo
  gastaria `tTroca` sem nenhum benefício.
- **Por que prioridade igual não preempta?** Preempção serve para dar a CPU a quem é *mais*
  importante. Com prioridade igual não há ganho, só o custo de uma troca, e dois processos de mesma
  prioridade ficariam se alternando. Ex.: em t=5, P4 (prio 0) chega com P2 (prio 0) rodando e espera.
- **Como o overhead é calculado?** `nTrocas × tTroca / tempo total`. RR: 11 × 1 / 246 = 0,0447
  (4,47%). Prioridade: 5 × 1 / 240 = 0,0208 (2,08%).
- **Como a espera é calculada?** `Retorno − Tcpu`: todo o tempo que o processo existiu sem estar
  na CPU, inclusive o tempo perdido nas trocas.
- **RR × Prioridade no exemplo:**

  | Métrica | RR (q=20) | Prioridade |
  |---|---:|---:|
  | Retorno médio | **136,40** | 141,40 |
  | Espera média | **89,40** | 94,40 |
  | Chaveamentos | 11 | **5** |
  | Overhead | 4,47% | **2,08%** |
  | Tempo total | 246 | **240** |

  O RR tem retorno médio menor porque reparte a CPU: P3 (10 ms) termina em 47 no RR, mas em 179 na
  Prioridade, porque espera P4 (100 ms, prio 0) e P1. Em troca, o RR faz mais que o dobro de
  chaveamentos, então gasta mais overhead e termina tudo 6 ms depois (11 − 5 trocas de 1 ms). A
  Prioridade privilegia os processos importantes (P2 e P4 têm espera de 1 e 13 ms), mas pode deixar
  os de baixa prioridade esperando muito (P5 espera 174 ms): é o risco de *starvation*.
