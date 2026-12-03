"""Cálculo das métricas a partir do Resultado de uma simulação.

    Tempo de retorno = Tfim - Tch
    Tempo de espera  = Tempo de retorno - Tcpu
                       (tempo pronto sem executar, inclusive o perdido em trocas)
    Tempo total      = instante em que o último processo termina
    Overhead         = (nTrocas x tTroca) / Tempo total

As médias e o overhead são guardados como frações exatas (Fraction) para que o
arredondamento só aconteça na hora de imprimir.
"""

from dataclasses import dataclass
from fractions import Fraction

from .modelos import Resultado


@dataclass
class Metricas:
    retorno: dict[int, int]          # ID -> tempo de retorno
    espera: dict[int, int]           # ID -> tempo de espera
    retorno_medio: Fraction
    espera_media: Fraction
    n_trocas: int
    tempo_trocas: int
    tempo_total: int
    overhead: Fraction
    intervalos: list[tuple[int, int, str]]  # (início, fim, rótulo), fim exclusivo


def calcular_metricas(res: Resultado) -> Metricas:
    retorno = {p.id: res.tfim[p.id] - p.tch for p in res.processos}
    espera = {p.id: retorno[p.id] - p.tcpu for p in res.processos}
    n = len(res.processos)
    tempo_total = len(res.linha_do_tempo)  # a simulação começa em 0
    tempo_trocas = res.n_trocas * res.t_troca
    return Metricas(
        retorno=retorno,
        espera=espera,
        retorno_medio=Fraction(sum(retorno.values()), n),
        espera_media=Fraction(sum(espera.values()), n),
        n_trocas=res.n_trocas,
        tempo_trocas=tempo_trocas,
        tempo_total=tempo_total,
        overhead=Fraction(tempo_trocas, tempo_total),
        intervalos=agrupar_intervalos(res.linha_do_tempo),
    )


def agrupar_intervalos(linha_do_tempo: list[str]) -> list[tuple[int, int, str]]:
    """Junta instantes consecutivos com o mesmo rótulo: ['P1','P1','Esc'] -> [(0,2,'P1'),(2,3,'Esc')]."""
    intervalos = []
    for t, rotulo in enumerate(linha_do_tempo):
        if intervalos and intervalos[-1][2] == rotulo:
            ini, _, _ = intervalos[-1]
            intervalos[-1] = (ini, t + 1, rotulo)
        else:
            intervalos.append((t, t + 1, rotulo))
    return intervalos
