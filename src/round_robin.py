"""Simulação do escalonador Round Robin preemptivo.

A simulação anda 1 ms por vez. Em cada instante t, ANTES de executar o ms [t, t+1):
  1. as chegadas de t entram no fim da fila, em ordem de ID;
  2. se o processo na CPU acabou, registra o término; se há fila, começa uma troca;
  3. se o quantum acabou: com fila, o processo vai para o FIM da fila (depois das
     chegadas de t) e começa uma troca; sem fila, ele continua com quantum novo;
  4. se a troca acabou, o 1º da fila assume a CPU (escolha feita no FIM da troca);
  5. se a CPU está livre (sem troca) e há fila, o 1º entra direto, SEM troca.
"""

from collections import deque

from .modelos import ESCALONADOR, OCIOSO, Processo, Resultado, chegadas_no_instante


def simular_round_robin(processos: list[Processo], quantum: int, t_troca: int) -> Resultado:
    res = Resultado(f"ROUND ROBIN (quantum = {quantum} ms)", processos, t_troca)
    restante = {p.id: p.tcpu for p in processos}  # tempo de CPU que falta
    fila: deque[Processo] = deque()                # fila de prontos (FIFO)
    atual: Processo | None = None                  # processo na CPU
    quantum_restante = 0
    em_troca, troca_restante = False, 0
    t = 0

    while True:
        fila.extend(chegadas_no_instante(processos, t))

        if atual is not None and restante[atual.id] == 0:
            # Término: a troca só acontece se houver alguém para entrar.
            res.tfim[atual.id] = t
            atual = None
            if fila:
                em_troca, troca_restante = True, t_troca
                res.n_trocas += 1
        elif atual is not None and quantum_restante == 0:
            if fila:
                # Preempção por fim de quantum: vai para o fim da fila.
                fila.append(atual)
                atual = None
                em_troca, troca_restante = True, t_troca
                res.n_trocas += 1
            else:
                # Ninguém esperando: continua sem troca, com quantum reiniciado.
                quantum_restante = quantum

        if em_troca and troca_restante == 0:
            # Fim da troca: escolhe agora, já contando quem chegou durante ela.
            em_troca = False
            atual, quantum_restante = fila.popleft(), quantum

        if atual is None and not em_troca and fila:
            # CPU estava ociosa (ou é t=0): entra direto, sem troca.
            atual, quantum_restante = fila.popleft(), quantum

        if len(res.tfim) == len(processos):
            return res  # último processo terminou: fim (sem troca final)

        # Executa o ms [t, t+1).
        if em_troca:
            res.linha_do_tempo.append(ESCALONADOR)
            troca_restante -= 1
        elif atual is not None:
            res.linha_do_tempo.append(atual.rotulo)
            restante[atual.id] -= 1
            quantum_restante -= 1
        else:
            res.linha_do_tempo.append(OCIOSO)
        t += 1
