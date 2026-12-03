"""Simulação do escalonador por Prioridade preemptivo.

Menor número de Prio = maior prioridade; empate decidido pelo menor ID.
A simulação anda 1 ms por vez. Em cada instante t, ANTES de executar o ms [t, t+1):
  1. as chegadas de t entram no conjunto de prontos;
  2. se o processo na CPU acabou, registra o término; se há prontos, começa uma troca;
  3. senão, se algum pronto tem Prio ESTRITAMENTE menor que a do processo na CPU,
     este é preemptado (volta aos prontos com o tempo restante) e começa uma troca.
     Prioridade igual NÃO preempta;
  4. se a troca acabou, o pronto de menor (Prio, ID) assume a CPU (escolha no FIM da troca);
  5. se a CPU está livre (sem troca) e há prontos, o melhor entra direto, SEM troca.
"""

from .modelos import ESCALONADOR, OCIOSO, Processo, Resultado, chegadas_no_instante


def _chave(p: Processo) -> tuple[int, int]:
    """Ordem de escolha: menor prioridade numérica, depois menor ID."""
    return (p.prio, p.id)


def _retirar_mais_prioritario(prontos: list[Processo]) -> Processo:
    escolhido = min(prontos, key=_chave)
    prontos.remove(escolhido)
    return escolhido


def simular_prioridade(processos: list[Processo], t_troca: int) -> Resultado:
    res = Resultado("PRIORIDADE (preemptivo)", processos, t_troca)
    restante = {p.id: p.tcpu for p in processos}
    prontos: list[Processo] = []
    atual: Processo | None = None
    em_troca, troca_restante = False, 0
    t = 0

    while True:
        prontos.extend(chegadas_no_instante(processos, t))

        if atual is not None and restante[atual.id] == 0:
            # Término: a troca só acontece se houver alguém para entrar.
            res.tfim[atual.id] = t
            atual = None
            if prontos:
                em_troca, troca_restante = True, t_troca
                res.n_trocas += 1
        elif atual is not None and prontos and min(prontos, key=_chave).prio < atual.prio:
            # Preempção: chegou alguém com prioridade estritamente maior.
            prontos.append(atual)
            atual = None
            em_troca, troca_restante = True, t_troca
            res.n_trocas += 1

        if em_troca and troca_restante == 0:
            # Fim da troca: escolhe agora, já contando quem chegou durante ela.
            em_troca = False
            atual = _retirar_mais_prioritario(prontos)

        if atual is None and not em_troca and prontos:
            # CPU estava ociosa (ou é t=0): entra direto, sem troca.
            atual = _retirar_mais_prioritario(prontos)

        if len(res.tfim) == len(processos):
            return res  # último processo terminou: fim (sem troca final)

        # Executa o ms [t, t+1).
        if em_troca:
            res.linha_do_tempo.append(ESCALONADOR)
            troca_restante -= 1
        elif atual is not None:
            res.linha_do_tempo.append(atual.rotulo)
            restante[atual.id] -= 1
        else:
            res.linha_do_tempo.append(OCIOSO)
        t += 1
