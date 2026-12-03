# Rastreio manual — Teste2 (casos de borda)

Entrada (`entradas/Teste2.txt`): `nProc = 5`, `quantum = 3 ms`, `tTroca = 2 ms`

Ordem no arquivo: P2, P1, P3, P4, P5 (P2 e P1 chegam juntos em t=0, **fora de ordem de ID** no arquivo).

| ID | Tch | Prio | Tcpu |
|---:|----:|-----:|-----:|
| 1  | 0   | 3    | 2    |
| 2  | 0   | 2    | 5    |
| 3  | 3   | 1    | 3    |
| 4  | 6   | 1    | 2    |
| 5  | 30  | 2    | 5    |

### O que cada situação de borda exercita

| Situação | Onde acontece |
|---|---|
| Chegadas simultâneas com IDs fora de ordem no arquivo | t=0: P2 e P1. No RR entra P1 primeiro (menor ID), apesar de P2 vir antes no arquivo |
| Processo termina antes do quantum | RR, t=2: P1 usa 2 de 3 ms e já sai; a troca começa na hora |
| Quantum expira com fila vazia | RR, t=33: P5 está sozinho e continua **sem troca** |
| Preempção por prioridade numa chegada | Prioridade, t=3: P3 (prio 1) chega e tira P2 (prio 2) |
| Chegada com a mesma prioridade (não preempta) | Prioridade, t=6: P4 (prio 1) chega com P3 (prio 1) rodando |
| CPU ociosa | Ambos, [20,30): ninguém pronto até P5 chegar; P5 entra **sem troca** |
| Chegada durante uma troca de contexto | RR, t=3: P3 chega durante a troca [2,4) e já está na fila quando a troca acaba |

Notação: `P2(5)` = processo 2 com 5 ms restantes. "Fila" = prontos **depois** do evento.

---

## 1. Round Robin (quantum = 3 ms, tTroca = 2 ms)

| t  | Chegadas | Evento / decisão | Fila (após) | CPU a partir de t | Quantum restante |
|---:|----------|------------------|-------------|-------------------|-----------------:|
| 0  | P1, P2 (ordem de ID) | CPU ociosa → P1 entra **sem troca** | P2 | P1(2) | 3 |
| 2  | — | P1 **termina** antes do quantum (Tfim=2); fila não vazia → **troca #1** | P2 | Escalonador [2,4) | — |
| 3  | P3 | chega **durante a troca** → fim da fila | P2, P3 | Escalonador | — |
| 4  | — | fim da troca → P2 | P3 | P2(5) | 3 |
| 6  | P4 | | P3, P4 | P2(3) | 1 |
| 7  | — | quantum de P2 expira (resta 2) → fim da fila; **troca #2** | P3, P4, P2 | Escalonador [7,9) | — |
| 9  | — | → P3 | P4, P2 | P3(3) | 3 |
| 12 | — | P3 **termina** (Tfim=12; terminar tem prioridade sobre "quantum expirou"); **troca #3** | P4, P2 | Escalonador [12,14) | — |
| 14 | — | → P4 | P2 | P4(2) | 3 |
| 16 | — | P4 **termina** (Tfim=16); **troca #4** | P2 | Escalonador [16,18) | — |
| 18 | — | → P2 | — | P2(2) | 3 |
| 20 | — | P2 **termina** (Tfim=20); fila vazia → **sem troca**, CPU ociosa | — | Ocioso [20,30) | — |
| 30 | P5 | CPU ociosa → P5 entra **sem troca** | — | P5(5) | 3 |
| 33 | — | quantum expira (resta 2), **fila vazia** → continua **sem troca**, quantum reiniciado | — | P5(2) | 3 |
| 35 | — | P5 **termina** (Tfim=35); último → fim | — | — | — |

### Linha do tempo

```
[0-2) P1  [2-4) Esc  [4-7) P2  [7-9) Esc  [9-12) P3  [12-14) Esc
[14-16) P4  [16-18) Esc  [18-20) P2  [20-30) Ocioso  [30-35) P5
```

### Gantt

```
| P1 | Esc | P2 | Esc | P3 | Esc | P4 | Esc |
0    2     4    7     9    12    14   16    18

| P2 | --- | P5 |
18   20    30   35
```

### Métricas

| ID | Tch | Tcpu | Tfim | Retorno | Espera |
|---:|----:|-----:|-----:|--------:|-------:|
| 1 | 0  | 2 | 2  | 2  | 0  |
| 2 | 0  | 5 | 20 | 20 | 15 |
| 3 | 3  | 3 | 12 | 9  | 6  |
| 4 | 6  | 2 | 16 | 10 | 8  |
| 5 | 30 | 5 | 35 | 5  | 0  |
| **Soma** | | | | **46** | **29** |

- Tempo médio de retorno = 46 / 5 = **9,20 ms**
- Tempo médio de espera = 29 / 5 = **5,80 ms**
- Chaveamentos = **4** (t = 2, 7, 12, 16)
- Tempo em chaveamentos = 4 × 2 = **8 ms**
- Tempo total = **35 ms**
- Overhead = 8 / 35 = 0,228571… ≈ **0,2286 (22,86%)**

Conferência: 35 = 17 ms de CPU útil (2+5+3+2+5) + 8 ms de trocas + 10 ms ocioso ✔

---

## 2. Prioridade preemptiva

| t  | Chegadas | Evento / decisão | Prontos (após), ordem (Prio, ID) | CPU a partir de t |
|---:|----------|------------------|----------------------------------|-------------------|
| 0  | P1(p3), P2(p2) | CPU ociosa → menor (Prio, ID) = P2 entra **sem troca** | P1(p3) | P2(5) |
| 3  | P3(p1) | 1 < 2 → **preempção** de P2 (resta 2); **troca #1** | P3(p1), P2(p2), P1(p3) | Escalonador [3,5) |
| 5  | — | fim da troca → P3 | P2, P1 | P3(3) |
| 6  | P4(p1) | prioridade **igual** à de P3 → **não** preempta | P4(p1), P2(p2), P1(p3) | P3(2) |
| 8  | — | P3 **termina** (Tfim=8); **troca #2** | P4, P2, P1 | Escalonador [8,10) |
| 10 | — | → P4 | P2, P1 | P4(2) |
| 12 | — | P4 **termina** (Tfim=12); **troca #3** | P2, P1 | Escalonador [12,14) |
| 14 | — | → P2 | P1 | P2(2) |
| 16 | — | P2 **termina** (Tfim=16); **troca #4** | P1 | Escalonador [16,18) |
| 18 | — | → P1 | — | P1(2) |
| 20 | — | P1 **termina** (Tfim=20); ninguém pronto → **sem troca**, CPU ociosa | — | Ocioso [20,30) |
| 30 | P5(p2) | CPU ociosa → P5 entra **sem troca** | — | P5(5) |
| 35 | — | P5 **termina** (Tfim=35); fim | — | — |

### Linha do tempo

```
[0-3) P2  [3-5) Esc  [5-8) P3  [8-10) Esc  [10-12) P4  [12-14) Esc
[14-16) P2  [16-18) Esc  [18-20) P1  [20-30) Ocioso  [30-35) P5
```

### Gantt

```
| P2 | Esc | P3 | Esc | P4 | Esc | P2 | Esc |
0    3     5    8     10   12    14   16    18

| P1 | --- | P5 |
18   20    30   35
```

### Métricas

| ID | Tch | Tcpu | Tfim | Retorno | Espera |
|---:|----:|-----:|-----:|--------:|-------:|
| 1 | 0  | 2 | 20 | 20 | 18 |
| 2 | 0  | 5 | 16 | 16 | 11 |
| 3 | 3  | 3 | 8  | 5  | 2  |
| 4 | 6  | 2 | 12 | 6  | 4  |
| 5 | 30 | 5 | 35 | 5  | 0  |
| **Soma** | | | | **52** | **35** |

- Tempo médio de retorno = 52 / 5 = **10,40 ms**
- Tempo médio de espera = 35 / 5 = **7,00 ms**
- Chaveamentos = **4** (t = 3, 8, 12, 16)
- Tempo em chaveamentos = 4 × 2 = **8 ms**
- Tempo total = **35 ms**
- Overhead = 8 / 35 ≈ **0,2286 (22,86%)**

Conferência: 35 = 17 (CPU útil) + 8 (trocas) + 10 (ocioso) ✔

---

## 3. Comparação

| Métrica | Round Robin | Prioridade |
|---|---:|---:|
| Tempo médio de retorno | 9,20 | 10,40 |
| Tempo médio de espera | 5,80 | 7,00 |
| Chaveamentos | 4 | 4 |
| Overhead | 22,86% | 22,86% |
| Tempo total | 35 | 35 |

Menor retorno médio: **Round Robin**. Overhead: **empate**.
