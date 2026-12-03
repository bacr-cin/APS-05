# APS 05 — Algoritmos de Escalonamento de Processos

Simulador de dois escalonadores **preemptivos**, **Round Robin** e **Prioridade**, para a disciplina
de Arquitetura de Computadores e SO (UFPE/CIn). O programa lê um `.txt` com os processos, simula a
CPU milissegundo a milissegundo e grava um relatório `.txt` com as métricas e a linha do tempo de
cada algoritmo.

Usa só Python 3 e a biblioteca padrão. Não precisa instalar nada.

---

## Sumário

### Seções deste README

1. [Como executar](#como-executar)
2. [Formato da entrada](#formato-da-entrada)
3. [Formato da saída](#formato-da-saída)
4. [Convenções adotadas](#convenções-adotadas)
5. [Estrutura do código](#estrutura-do-código)
6. [Descrição do código](#descrição-do-código) (o que cada arquivo e cada bloco faz)
7. [Testes](#testes-tarefa-de-teste-do-enunciado)
8. [Roteiro de apresentação](#roteiro-de-apresentação--5-min)

### Onde está cada coisa no código

| O quê | Arquivo | Linhas |
|---|---|---|
| **Programa principal** | | |
| Ponto de entrada: lê, simula os dois algoritmos e gera o relatório (`executar`) | `escalonador.py` | 23–30 |
| Tratamento da linha de comando, erros e gravação do arquivo (`main`) | `escalonador.py` | 37–57 |
| Nome padrão do arquivo de saída (`saidas/Saida_<Nome>.txt`) | `escalonador.py` | 20, 33–34 |

| **Estruturas de dados** | | |
| Rótulos `Escalonador` e `Ocioso` | `src/modelos.py` | 5–7 |
| Dataclass `Processo` (ID, Tch, Prio, Tcpu) | `src/modelos.py` | 10–22 |
| Dataclass `Entrada` (nProc, quantum, tTroca, processos) | `src/modelos.py` | 25–32 |
| Dataclass `Resultado` (Tfim, linha do tempo, nº de trocas) | `src/modelos.py` | 35–44 |
| Chegadas de um instante em ordem de ID (convenção 2) | `src/modelos.py` | 47–49 |

| **Leitura da entrada** | | |
| Leitura do arquivo (UTF-8 ou Latin-1) | `src/leitura.py` | 20–27 |
| Interpretação: 1ª linha, linhas de processo, legendas ignoradas | `src/leitura.py` | 30–49 |
| Validação de cada linha de processo | `src/leitura.py` | 52–56 |
| Conversão de "a,b,c" em inteiros com mensagem de erro | `src/leitura.py` | 59–71 |
| Verificação de IDs repetidos | `src/leitura.py` | 79–84 |

| **Algoritmo Round Robin** | | |
| Definição do algoritmo do Round Robin (função completa) | `src/round_robin.py` | 17–69 |
| Estado da simulação (fila FIFO, processo atual, quantum, troca) | `src/round_robin.py` | 18–24 |
| Chegadas entram no fim da fila | `src/round_robin.py` | 27 |
| Término do processo (troca só se houver fila) | `src/round_robin.py` | 29–35 |
| Quantum expirou: vai para o fim da fila e há troca | `src/round_robin.py` | 36–42 |
| Quantum expirou com fila vazia: continua sem troca | `src/round_robin.py` | 43–45 |
| Fim da troca: escolhe o 1º da fila | `src/round_robin.py` | 47–50 |
| CPU livre (t=0 ou ociosa): entra direto, sem troca | `src/round_robin.py` | 52–54 |
| Fim da simulação (sem troca final) | `src/round_robin.py` | 56–57 |
| Execução de 1 ms e registro na linha do tempo | `src/round_robin.py` | 59–69 |

| **Algoritmo por Prioridade** | | |
| Critério de escolha `(Prio, ID)` | `src/prioridade.py` | 17–19 |
| Retira o pronto mais prioritário | `src/prioridade.py` | 22–25 |
| Definição do algoritmo por Prioridade (função completa) | `src/prioridade.py` | 28–74 |
| Estado da simulação | `src/prioridade.py` | 29–34 |
| Término do processo (troca só se houver prontos) | `src/prioridade.py` | 39–45 |
| Preempção por prioridade **estritamente** maior | `src/prioridade.py` | 46–51 |
| Fim da troca: escolhe o de menor `(Prio, ID)` | `src/prioridade.py` | 53–56 |
| CPU livre: entra direto, sem troca | `src/prioridade.py` | 58–60 |
| Execução de 1 ms e registro na linha do tempo | `src/prioridade.py` | 65–74 |

| **Métricas** | | |
| Dataclass `Metricas` | `src/metricas.py` | 19–29 |
| Tempo de retorno e de espera por processo | `src/metricas.py` | 33–34 |
| Tempo total e tempo gasto em trocas | `src/metricas.py` | 36–37 |
| Médias e overhead (frações exatas) | `src/metricas.py` | 41–46 |
| Agrupamento da linha do tempo em intervalos `[ini, fim)` | `src/metricas.py` | 51–60 |

| **Relatório de saída** | | |
| Arredondamento e vírgula decimal | `src/saida.py` | 12–20 |
| Montagem de tabelas alinhadas | `src/saida.py` | 23–33 |
| Cabeçalho (parâmetros e processos de entrada) | `src/saida.py` | 36–48 |
| Seção de um algoritmo (tabela, métricas, linha do tempo) | `src/saida.py` | 51–76 |
| Diagrama de Gantt ASCII | `src/saida.py` | 79–98 |
| Quadro comparativo RR × Prioridade | `src/saida.py` | 101–132 |
| Relatório completo | `src/saida.py` | 135–143 |

| **Testes** | | |
| Testes da leitura da entrada | `testes/test_escalonador.py` | 39–75 |
| Testes das convenções comuns aos dois algoritmos | `testes/test_escalonador.py` | 81–124 |
| Testes do Round Robin | `testes/test_escalonador.py` | 130–152 |
| Testes da Prioridade | `testes/test_escalonador.py` | 158–172 |
| Testes das métricas e valores de conferência | `testes/test_escalonador.py` | 178–200 |
| Comparação com as saídas da execução manual | `testes/test_escalonador.py` | 206–228 |
| Execução manual do Teste1 e do Teste2 | `testes/rastreio_manual_Teste1.md`, `testes/rastreio_manual_Teste2.md` | — |

> Os números de linha valem para a versão atual do código. Se o código for alterado, atualize esta tabela.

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

## Descrição do código

Fluxo geral: `escalonador.py` chama `leitura.py` para obter os processos, roda `round_robin.py`
e `prioridade.py`, passa cada `Resultado` para `metricas.py` e entrega tudo a `saida.py`, que
monta o texto do relatório.

```
arquivo .txt ──► leitura.py ──► Entrada ──┬──► round_robin.py ──► Resultado ──► metricas.py ──┐
                                          └──► prioridade.py  ──► Resultado ──► metricas.py ──┤
                                                                                              ▼
                                               saidas/Saida_X.txt ◄── escalonador.py ◄── saida.py
```

### `escalonador.py` — programa principal (CLI)

Liga as peças e cuida da interação com o usuário. Não tem regra de escalonamento.

| Linhas | Bloco | O que faz |
|---|---|---|
| 1–9 | Docstring | Explica o uso: `python3 escalonador.py <entrada> [saida]`. |
| 11–18 | Imports | Importa a leitura, os dois simuladores, as métricas e o gerador do relatório. |
| 20 | `PASTA_SAIDAS` | Caminho da pasta `saidas/`, calculado a partir do local do script, para funcionar de qualquer diretório. |
| 23–30 | `executar()` | Lê a entrada, roda o RR e a Prioridade sobre os mesmos processos, calcula as métricas de cada um e devolve o relatório como texto. É o "coração" do programa em 4 passos. |
| 33–34 | `caminho_saida_padrao()` | Monta `saidas/Saida_<NomeDaEntrada>.txt` quando o usuário não informa o arquivo de saída. |
| 38–40 | `main()`: argumentos | Se o número de argumentos estiver errado, mostra a forma de uso e sai com código 2. |
| 42–43 | `main()`: caminhos | Define o arquivo de entrada e o de saída (informado ou padrão). |
| 44–51 | `main()`: execução | Chama `executar()`. Se o arquivo não existe ou tem erro de formato, mostra uma mensagem clara e sai com código 1. |
| 53–57 | `main()`: gravação | Cria a pasta de saída se precisar, grava o relatório, imprime no terminal e informa onde foi gravado. |
| 60–61 | `if __name__ == "__main__"` | Roda `main()` só quando o arquivo é executado diretamente; nos testes ele é importado sem rodar. |

### `src/__init__.py`

Marca a pasta `src/` como pacote Python, o que permite `from src.leitura import ...`. Contém só
uma docstring.

### `src/modelos.py` — estruturas de dados

Define os "objetos" que circulam entre os módulos. Não tem lógica de simulação.

| Linhas | Bloco | O que faz |
|---|---|---|
| 5–7 | Constantes `ESCALONADOR` e `OCIOSO` | Rótulos usados na linha do tempo quando a CPU está em troca de contexto ou parada. Ficam num só lugar para os dois algoritmos e a saída usarem o mesmo texto. |
| 10–22 | `Processo` | Dataclass imutável (`frozen=True`) com `id`, `tch`, `prio` e `tcpu`. A propriedade `rotulo` devolve `"P<ID>"` para a linha do tempo. Imutável porque o tempo restante de cada processo fica no simulador, não no processo. |
| 25–32 | `Entrada` | Agrupa o que foi lido do arquivo: `n_proc`, `quantum`, `t_troca` e a lista de processos. |
| 35–44 | `Resultado` | O que cada simulação devolve: título do algoritmo, processos, `t_troca`, `tfim` (ID → instante de término), `linha_do_tempo` (um rótulo por ms) e `n_trocas`. As métricas são calculadas a partir disso. |
| 47–49 | `chegadas_no_instante()` | Devolve os processos com `Tch == t` ordenados por ID. Implementa a convenção 2 (chegadas simultâneas em ordem de ID) e é usada pelos dois algoritmos. |

### `src/leitura.py` — leitura e validação da entrada

Transforma o `.txt` em um objeto `Entrada` ou levanta `ErroEntrada` com uma mensagem que indica
a linha do problema.

| Linhas | Bloco | O que faz |
|---|---|---|
| 1–9 | Docstring | Descreve o formato esperado do arquivo. |
| 16–17 | `ErroEntrada` | Exceção própria para erros de entrada, capturada em `escalonador.py` para mostrar a mensagem sem *traceback*. |
| 20–27 | `ler_arquivo()` | Lê os bytes do arquivo e decodifica como UTF-8 (aceitando BOM). Se falhar, usa Latin-1, comum em arquivos salvos no Windows. Depois chama `ler_texto()`. |
| 32–35 | `ler_texto()`: limpeza | Remove espaços das pontas, descarta linhas em branco e guarda o número original de cada linha para as mensagens de erro. Arquivo vazio gera erro. |
| 37–41 | `ler_texto()`: 1ª linha | Lê `nProc,quantum,tTroca` e valida: `nProc ≥ 1`, `quantum ≥ 1`, `tTroca ≥ 0`. |
| 43–47 | `ler_texto()`: processos | Pega só as `nProc` linhas seguintes (o resto é legenda e é ignorado), converte cada uma em `Processo` e verifica se havia linhas suficientes. |
| 48–49 | `ler_texto()`: final | Confere IDs repetidos e devolve a `Entrada`. |
| 52–56 | `_ler_processo()` | Converte uma linha `ID,Tch,Prio,Tcpu` e valida `Tch ≥ 0` e `Tcpu ≥ 1`. |
| 59–71 | `_inteiros()` | Separa a linha por vírgulas, tira os espaços, confere a quantidade de campos e converte para `int`. Qualquer falha vira `ErroEntrada` com o número da linha. |
| 74–76 | `_exigir()` | Atalho: se a condição for falsa, levanta `ErroEntrada` com o número da linha. |
| 79–84 | `_verificar_ids_unicos()` | Percorre os processos guardando os IDs já vistos; um ID repetido gera erro. |

### `src/round_robin.py` — algoritmo Round Robin

Simula o RR preemptivo milissegundo a milissegundo. Cada volta do laço é um instante `t`: primeiro
são tomadas as decisões, depois é executado o ms `[t, t+1)`.

| Linhas | Bloco | O que faz |
|---|---|---|
| 1–10 | Docstring | Resume as 5 etapas de cada instante, na ordem em que o código as executa. |
| 17 | Assinatura | `simular_round_robin(processos, quantum, t_troca)` devolve um `Resultado`. |
| 18–24 | Estado inicial | `res` acumula a saída; `restante` guarda quanto de CPU falta a cada processo; `fila` é a fila de prontos FIFO (`deque`); `atual` é quem está na CPU; `quantum_restante` conta a fatia; `em_troca`/`troca_restante` controlam a troca de contexto; `t` é o relógio. |
| 26 | Laço principal | `while True`: um instante por volta; termina com `return` quando todos acabam. |
| 27 | Chegadas | Quem chega em `t` entra no fim da fila, em ordem de ID, **antes** de qualquer decisão (convenção 2). |
| 29–35 | Término | Se o processo atual zerou o tempo restante, registra `Tfim = t` e libera a CPU. Só começa uma troca (e conta +1) se houver alguém na fila (convenção 3). |
| 36–42 | Fim do quantum com fila | O processo volta para o **fim** da fila, já depois das chegadas de `t` (linha 27), e começa uma troca. |
| 43–45 | Fim do quantum sem fila | Ninguém esperando: o processo continua com o quantum reiniciado, **sem troca**. |
| 47–50 | Fim da troca | Quando a troca chega a 0 ms, o 1º da fila assume a CPU com quantum cheio. A escolha é feita aqui, no fim da troca, então considera quem chegou durante ela (convenção 4). Com `tTroca = 0` a troca começa e termina no mesmo instante. |
| 52–54 | CPU livre | Se não há processo nem troca e a fila não está vazia (t=0 ou após ociosidade), o 1º entra **direto, sem troca**. |
| 56–57 | Fim da simulação | Se todos terminaram, devolve o resultado. Como isso é verificado antes de executar o ms, não há troca depois do último processo. |
| 59–69 | Executa 1 ms | Grava o rótulo do instante na linha do tempo: `Escalonador` (desconta da troca), `P<ID>` (desconta do restante e do quantum) ou `Ocioso`. Avança o relógio. |

### `src/prioridade.py` — algoritmo por Prioridade

Mesmo esqueleto do RR. Mudam a estrutura dos prontos (lista, escolhendo sempre o mínimo), o
critério de escolha e o motivo da preempção.

| Linhas | Bloco | O que faz |
|---|---|---|
| 1–12 | Docstring | Resume as regras: menor número = maior prioridade, empate por ID, preempção só por prioridade estritamente maior. |
| 17–19 | `_chave()` | Critério de ordenação `(Prio, ID)`: compara primeiro a prioridade e, no empate, o ID. |
| 22–25 | `_retirar_mais_prioritario()` | Encontra o pronto de menor `(Prio, ID)`, remove-o da lista e o devolve. |
| 28 | Assinatura | `simular_prioridade(processos, t_troca)` devolve um `Resultado` (não usa quantum). |
| 29–34 | Estado inicial | Igual ao RR, mas `prontos` é uma lista simples (a ordem de entrada não importa, a escolha é pelo mínimo) e não há quantum. |
| 36–37 | Laço e chegadas | Um instante por volta; as chegadas de `t` entram nos prontos antes das decisões. |
| 39–45 | Término | Registra `Tfim`, libera a CPU e começa uma troca só se houver prontos. |
| 46–51 | Preempção | Se o melhor pronto tem prioridade **estritamente** menor (número menor) que a do atual, o atual volta aos prontos com o tempo restante e começa uma troca. Usar `<` e não `<=` garante que prioridade igual não preempta. |
| 53–56 | Fim da troca | Escolhe o pronto de menor `(Prio, ID)`, incluindo os que chegaram durante a troca. |
| 58–60 | CPU livre | Sem processo nem troca: o melhor pronto entra direto, sem troca. |
| 62–63 | Fim da simulação | Todos terminaram: devolve o resultado (sem troca final). |
| 65–74 | Executa 1 ms | Grava `Escalonador`, `P<ID>` ou `Ocioso` e avança o relógio. |

### `src/metricas.py` — cálculo das métricas

Recebe um `Resultado` e calcula tudo o que o relatório mostra. As médias e o overhead ficam como
`Fraction` (fração exata) para não acumular erro de ponto flutuante; o arredondamento só acontece
na impressão.

| Linhas | Bloco | O que faz |
|---|---|---|
| 1–11 | Docstring | Lista as fórmulas usadas. |
| 19–29 | `Metricas` | Dataclass com retorno e espera por processo, médias, nº de trocas, tempo em trocas, tempo total, overhead e os intervalos da linha do tempo. |
| 33–34 | Retorno e espera | `retorno = Tfim − Tch` e `espera = retorno − Tcpu` para cada processo. |
| 35–37 | Totais | `tempo_total` é o tamanho da linha do tempo (1 rótulo por ms desde t=0, ou seja, o instante em que o último termina); `tempo_trocas = n_trocas × tTroca`. |
| 38–48 | Monta o resultado | Calcula as médias (`soma / n`), o overhead (`tempo_trocas / tempo_total`) e agrupa a linha do tempo. |
| 51–60 | `agrupar_intervalos()` | Percorre os rótulos ms a ms. Se o rótulo é igual ao do intervalo anterior, estende o fim; senão, abre um intervalo novo. Ex.: `P1,P1,Esc` → `[0,2) P1`, `[2,3) Esc`. |

### `src/saida.py` — formatação do relatório

Só transforma números em texto. Não calcula métricas nem simula nada.

| Linhas | Bloco | O que faz |
|---|---|---|
| 9 | `SEGMENTOS_POR_LINHA_GANTT` | Quantos intervalos cabem em cada linha do Gantt antes de quebrar (8). |
| 12–16 | `formatar_decimal()` | Converte a fração exata em `Decimal`, arredonda "meio para cima" no número de casas pedido e troca o ponto por vírgula (`136,40`). |
| 19–20 | `formatar_percentual()` | Multiplica por 100 e formata com 2 casas e `%` (`4,47%`). |
| 23–33 | `_tabela()` | Calcula a largura de cada coluna (o maior entre o cabeçalho e os valores), alinha tudo à direita, separa com ` \| ` e gera a linha `----+-----` abaixo do cabeçalho. |
| 36–48 | `_cabecalho()` | Topo do relatório: título, nome da entrada, `nProc`/`quantum`/`tTroca` e a tabela dos processos de entrada, ordenada por ID. |
| 52–58 | `_secao()`: tabela | Título do algoritmo e tabela `ID \| Tch \| Prio \| Tcpu \| Tfim \| Retorno \| Espera`. |
| 59–71 | `_secao()`: métricas | Linhas de tempo médio de retorno e espera, nº de chaveamentos, tempo em trocas, overhead (fração e %) e tempo total. |
| 72–73 | `_secao()`: linha do tempo | Um intervalo por linha, `[ini - fim) Rótulo`, com os números alinhados pela largura do tempo total. |
| 74–75 | `_secao()`: Gantt | Adiciona a legenda e o diagrama. |
| 79–98 | `_gantt()` | Divide os intervalos em grupos de 8. Para cada intervalo, escreve o rótulo abreviado (`Esc`, `---`) na barra e o instante inicial na escala de baixo, com a mesma largura para ficarem alinhados. A escala termina com o instante final do último intervalo do grupo. |
| 101–104 | `_vencedor()` | Diz qual algoritmo tem o menor valor de uma métrica, ou "Empate". |
| 107–132 | `_comparativo()` | Monta o quadro RR × Prioridade (retorno, espera, trocas, tempo em trocas, overhead, tempo total) e as linhas de menor retorno médio e menor overhead. |
| 135–143 | `gerar_relatorio()` | Junta cabeçalho, seção do RR, seção da Prioridade e comparativo num único texto. |

### `testes/test_escalonador.py` — testes automáticos

| Linhas | Bloco | O que faz |
|---|---|---|
| 15–23 | Preparação | Descobre a pasta raiz do projeto, coloca-a no `sys.path` e importa os módulos. |
| 25–33 | Atalhos | `E`/`O` (rótulos), `P(...)` (cria processo) e `intervalos(res)` (linha do tempo agrupada), para deixar os testes curtos. |
| 39–75 | `TestLeitura` | Exemplo do enunciado com legendas; espaços e linhas em branco; linhas extras ignoradas; 11 entradas inválidas com a mensagem esperada. |
| 81–124 | `TestConvencoesComuns` | Para os dois algoritmos: sem troca em t=0, desempate por ID, sem troca no final, CPU ociosa, escolha no fim da troca (chegada durante e no instante final) e `tTroca = 0`. |
| 130–152 | `TestRoundRobin` | Término antes do quantum, quantum com fila vazia, processo preemptado depois das chegadas do mesmo instante e quantum reiniciado após a troca. |
| 158–172 | `TestPrioridade` | Preempção por prioridade maior, prioridade igual sem preempção e empate decidido por ID. |
| 178–200 | `TestMetricas` | Agrupamento de intervalos, fórmulas de retorno/espera/overhead e os valores de conferência do enunciado. |
| 206–228 | `TestSaidaContraEsperado` | Compara o relatório gerado com `testes/esperado/Saida_Teste1.txt` e `Saida_Teste2.txt` (ignorando espaços) e confere que a CLI grava o arquivo. |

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
