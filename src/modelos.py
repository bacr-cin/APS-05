"""Estruturas de dados usadas em todo o simulador."""

from dataclasses import dataclass, field

# Rótulos da linha do tempo para os instantes em que a CPU não executa um processo.
ESCALONADOR = "Escalonador"  # troca de contexto em andamento
OCIOSO = "Ocioso"            # nenhum processo pronto


@dataclass(frozen=True)
class Processo:
    """Um processo lido do arquivo de entrada (valores inteiros, em ms)."""

    id: int
    tch: int    # tempo de chegada/criação
    prio: int   # prioridade (menor número = maior prioridade)
    tcpu: int   # tempo total de CPU necessário

    @property
    def rotulo(self) -> str:
        """Nome do processo na linha do tempo, ex.: 'P3'."""
        return f"P{self.id}"


@dataclass
class Entrada:
    """Conteúdo do arquivo de entrada já validado."""

    n_proc: int
    quantum: int
    t_troca: int
    processos: list[Processo]


@dataclass
class Resultado:
    """O que uma simulação produz; as métricas são calculadas depois (metricas.py)."""

    algoritmo: str                     # título da seção no relatório
    processos: list[Processo]
    t_troca: int
    tfim: dict[int, int] = field(default_factory=dict)          # ID -> instante de término
    linha_do_tempo: list[str] = field(default_factory=list)     # um rótulo por ms
    n_trocas: int = 0


def chegadas_no_instante(processos: list[Processo], t: int) -> list[Processo]:
    """Processos com Tch == t, em ordem crescente de ID (convenção 2)."""
    return sorted((p for p in processos if p.tch == t), key=lambda p: p.id)
