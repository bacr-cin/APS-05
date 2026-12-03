# Rastreio manual — Teste1 (exemplo do enunciado)

Entrada (`entradas/Teste1.txt`): `nProc = 5`, `quantum = 20 ms`, `tTroca = 1 ms`

| ID | Tch | Prio | Tcpu |
|---:|----:|-----:|-----:|
| 1  | 0   | 1    | 50   |
| 2  | 1   | 0    | 15   |
| 3  | 3   | 2    | 10   |
| 4  | 5   | 0    | 100  |
| 5  | 6   | 3    | 60   |

Convenções usadas (as mesmas do README): tempo discreto em ms; chegadas do instante t
entram na fila antes de qualquer decisão; troca (`Escalonador`, 1 ms) só quando um processo
sai da CPU **e** há alguém pronto; o próximo processo é escolhido no **fim** da troca.

Notação: `P4(80)` = processo 4 com 80 ms restantes. "Fila" = fila de prontos **depois** do evento.

---

## 1. Round Robin (quantum = 20 ms)

| t   | Chegadas | Evento / decisão | Fila de prontos (após) | CPU a partir de t | Quantum restante |
|----:|----------|------------------|------------------------|-------------------|-----------------:|
| 0   | P1 | CPU ociosa → P1 entra **sem troca** | — | P1(50) | 20 |
| 1   | P2 | P2 vai para o fim da fila | P2 | P1(49) | 19 |
| 3   | P3 | | P2, P3 | P1(47) | 17 |
| 5   | P4 | | P2, P3, P4 | P1(45) | 15 |
| 6   | P5 | | P2, P3, P4, P5 | P1(44) | 14 |
| 20  | — | quantum de P1 expira (resta 30); fila não vazia → P1 vai para o fim; **troca #1** | P2, P3, P4, P5, P1 | Escalonador [20,21) | — |
| 21  | — | fim da troca → P2 | P3, P4, P5, P1 | P2(15) | 20 |
| 36  | — | P2 **termina** (Tfim=36); fila não vazia → **troca #2** | P3, P4, P5, P1 | Escalonador [36,37) | — |
| 37  | — | → P3 | P4, P5, P1 | P3(10) | 20 |
| 47  | — | P3 **termina** antes do quantum (Tfim=47) → **troca #3** | P4, P5, P1 | Escalonador [47,48) | — |
| 48  | — | → P4 | P5, P1 | P4(100) | 20 |
| 68  | — | quantum de P4 expira (resta 80) → fim da fila; **troca #4** | P5, P1, P4 | Escalonador [68,69) | — |
| 69  | — | → P5 | P1, P4 | P5(60) | 20 |
| 89  | — | quantum de P5 expira (resta 40); **troca #5** | P1, P4, P5 | Escalonador [89,90) | — |
| 90  | — | → P1 | P4, P5 | P1(30) | 20 |
| 110 | — | quantum de P1 expira (resta 10); **troca #6** | P4, P5, P1 | Escalonador [110,111) | — |
| 111 | — | → P4 | P5, P1 | P4(80) | 20 |
| 131 | — | quantum de P4 expira (resta 60); **troca #7** | P5, P1, P4 | Escalonador [131,132) | — |
| 132 | — | → P5 | P1, P4 | P5(40) | 20 |
| 152 | — | quantum de P5 expira (resta 20); **troca #8** | P1, P4, P5 | Escalonador [152,153) | — |
| 153 | — | → P1 | P4, P5 | P1(10) | 20 |
| 163 | — | P1 **termina** (Tfim=163); **troca #9** | P4, P5 | Escalonador [163,164) | — |
| 164 | — | → P4 | P5 | P4(60) | 20 |
| 184 | — | quantum de P4 expira (resta 40); **troca #10** | P5, P4 | Escalonador [184,185) | — |
| 185 | — | → P5 | P4 | P5(20) | 20 |
| 205 | — | P5 **termina** (Tfim=205); **troca #11** | P4 | Escalonador [205,206) | — |
| 206 | — | → P4 | — | P4(40) | 20 |
| 226 | — | quantum de P4 expira (resta 20), **fila vazia** → P4 continua **sem troca**, quantum reiniciado | — | P4(20) | 20 |
| 246 | — | P4 **termina** (Tfim=246); é o último → sem troca; fim da simulação | — | — | — |

### Linha do tempo

```
[0-20) P1   [20-21) Esc  [21-36) P2   [36-37) Esc  [37-47) P3   [47-48) Esc
[48-68) P4  [68-69) Esc  [69-89) P5   [89-90) Esc  [90-110) P1  [110-111) Esc
[111-131) P4 [131-132) Esc [132-152) P5 [152-153) Esc [153-163) P1 [163-164) Esc
[164-184) P4 [184-185) Esc [185-205) P5 [205-206) Esc [206-246) P4
```

### Gantt

```
| P1 | Esc | P2 | Esc | P3 | Esc | P4 | Esc |
0    20    21   36    37   47    48   68    69

| P5 | Esc | P1 | Esc | P4  | Esc | P5  | Esc |
69   89    90   110   111   131   132   152   153

| P1  | Esc | P4  | Esc | P5  | Esc | P4  |
153   163   164   184   185   205   206   246
```

### Métricas

| ID | Tch | Tcpu | Tfim | Retorno = Tfim − Tch | Espera = Retorno − Tcpu |
|---:|----:|-----:|-----:|---------------------:|------------------------:|
| 1 | 0 | 50  | 163 | 163 | 113 |
| 2 | 1 | 15  | 36  | 35  | 20  |
| 3 | 3 | 10  | 47  | 44  | 34  |
| 4 | 5 | 100 | 246 | 241 | 141 |
| 5 | 6 | 60  | 205 | 199 | 139 |
| **Soma** | | | | **682** | **447** |

- Tempo médio de retorno = 682 / 5 = **136,40 ms**
- Tempo médio de espera = 447 / 5 = **89,40 ms**
- Chaveamentos = **11** (t = 20, 36, 47, 68, 89, 110, 131, 152, 163, 184, 205)
- Tempo em chaveamentos = 11 × 1 = **11 ms**
- Tempo total = **246 ms**
- Overhead = 11 / 246 = 0,04471… ≈ **0,0447 (4,47%)**

Conferência: 246 = 235 ms de CPU útil (50+15+10+100+60) + 11 ms de trocas + 0 ms ocioso ✔

---

## 2. Prioridade preemptiva (menor número = maior prioridade)

Prontos listados em ordem de (Prio, ID). Preempção só se a prioridade do pronto for **estritamente**
menor que a do processo em execução.

| t   | Chegadas | Evento / decisão | Prontos (após) | CPU a partir de t |
|----:|----------|------------------|----------------|-------------------|
| 0   | P1(p1) | CPU ociosa → P1 entra **sem troca** | — | P1(50) |
| 1   | P2(p0) | 0 < 1 → **preempção** de P1 (resta 49); **troca #1** | P2(p0), P1(p1) | Escalonador [1,2) |
| 2   | — | fim da troca → menor (Prio, ID) = P2 | P1(p1) | P2(15) |
| 3   | P3(p2) | 2 > 0 → não preempta | P1(p1), P3(p2) | P2(14) |
| 5   | P4(p0) | prioridade **igual** a P2 (0) → **não** preempta | P4(p0), P1(p1), P3(p2) | P2(12) |
| 6   | P5(p3) | não preempta | P4, P1, P3, P5 | P2(11) |
| 17  | — | P2 **termina** (Tfim=17); **troca #2** | P4, P1, P3, P5 | Escalonador [17,18) |
| 18  | — | → P4 (p0) | P1, P3, P5 | P4(100) |
| 118 | — | P4 **termina** (Tfim=118); **troca #3** | P1, P3, P5 | Escalonador [118,119) |
| 119 | — | → P1 (p1) | P3, P5 | P1(49) |
| 168 | — | P1 **termina** (Tfim=168); **troca #4** | P3, P5 | Escalonador [168,169) |
| 169 | — | → P3 (p2) | P5 | P3(10) |
| 179 | — | P3 **termina** (Tfim=179); **troca #5** | P5 | Escalonador [179,180) |
| 180 | — | → P5 (p3) | — | P5(60) |
| 240 | — | P5 **termina** (Tfim=240); último → sem troca; fim | — | — |

### Linha do tempo

```
[0-1) P1  [1-2) Esc  [2-17) P2  [17-18) Esc  [18-118) P4  [118-119) Esc
[119-168) P1  [168-169) Esc  [169-179) P3  [179-180) Esc  [180-240) P5
```

### Gantt

```
| P1 | Esc | P2 | Esc | P4 | Esc | P1  | Esc |
0    1     2    17    18   118   119   168   169

| P3  | Esc | P5  |
169   179   180   240
```

### Métricas

| ID | Tch | Tcpu | Tfim | Retorno | Espera |
|---:|----:|-----:|-----:|--------:|-------:|
| 1 | 0 | 50  | 168 | 168 | 118 |
| 2 | 1 | 15  | 17  | 16  | 1   |
| 3 | 3 | 10  | 179 | 176 | 166 |
| 4 | 5 | 100 | 118 | 113 | 13  |
| 5 | 6 | 60  | 240 | 234 | 174 |
| **Soma** | | | | **707** | **472** |

- Tempo médio de retorno = 707 / 5 = **141,40 ms**
- Tempo médio de espera = 472 / 5 = **94,40 ms**
- Chaveamentos = **5** (t = 1, 17, 118, 168, 179)
- Tempo em chaveamentos = 5 × 1 = **5 ms**
- Tempo total = **240 ms**
- Overhead = 5 / 240 = 0,02083… ≈ **0,0208 (2,08%)**

Conferência: 240 = 235 ms de CPU útil + 5 ms de trocas + 0 ms ocioso ✔

---

## 3. Comparação

| Métrica | Round Robin | Prioridade |
|---|---:|---:|
| Tempo médio de retorno | 136,40 | 141,40 |
| Tempo médio de espera | 89,40 | 94,40 |
| Chaveamentos | 11 | 5 |
| Overhead | 4,47% | 2,08% |
| Tempo total | 246 | 240 |

Menor retorno médio: **Round Robin**. Menor overhead: **Prioridade**.
