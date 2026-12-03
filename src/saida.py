"""Formatação do relatório de saída (texto)."""

from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

from .metricas import Metricas
from .modelos import ESCALONADOR, OCIOSO, Entrada, Resultado

SEGMENTOS_POR_LINHA_GANTT = 8


def formatar_decimal(valor: Fraction, casas: int) -> str:
    """Arredonda (meio para cima) e usa vírgula decimal: Fraction(682, 5) -> '136,40'."""
    exato = Decimal(valor.numerator) / Decimal(valor.denominator)
    arredondado = exato.quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)
    return str(arredondado).replace(".", ",")


def formatar_percentual(valor: Fraction) -> str:
    return formatar_decimal(valor * 100, 2) + "%"


def _tabela(cabecalho: list[str], linhas: list[list[object]]) -> list[str]:
    """Tabela com colunas alinhadas à direita, separadas por ' | '."""
    larguras = [len(c) for c in cabecalho]
    for linha in linhas:
        larguras = [max(lg, len(str(v))) for lg, v in zip(larguras, linha)]

    def montar(valores):
        return " | ".join(str(v).rjust(lg) for v, lg in zip(valores, larguras))

    separador = "-+-".join("-" * lg for lg in larguras)
    return [" " + montar(cabecalho), "-" + separador] + [" " + montar(l) for l in linhas]


def _cabecalho(nome_entrada: str, entrada: Entrada) -> list[str]:
    linhas = [
        "=" * 60,
        "APS 05 - SIMULAÇÃO DE ESCALONAMENTO DE PROCESSOS",
        "=" * 60,
        f"Arquivo de entrada: {nome_entrada}",
        f"nProc = {entrada.n_proc} | quantum = {entrada.quantum} ms | tTroca = {entrada.t_troca} ms",
        "",
        "Processos de entrada:",
    ]
    procs = sorted(entrada.processos, key=lambda p: p.id)
    linhas += _tabela(["ID", "Tch", "Prio", "Tcpu"], [[p.id, p.tch, p.prio, p.tcpu] for p in procs])
    return linhas


def _secao(res: Resultado, m: Metricas) -> list[str]:
    linhas = [f"=== {res.algoritmo} ===", "", "Tempos por processo (ms):"]
    procs = sorted(res.processos, key=lambda p: p.id)
    linhas += _tabela(
        ["ID", "Tch", "Prio", "Tcpu", "Tfim", "Retorno", "Espera"],
        [[p.id, p.tch, p.prio, p.tcpu, res.tfim[p.id], m.retorno[p.id], m.espera[p.id]]
         for p in procs],
    )
    linhas += [
        "",
        f"Tempo médio de retorno: {formatar_decimal(m.retorno_medio, 2)} ms",
        f"Tempo médio de espera: {formatar_decimal(m.espera_media, 2)} ms",
        f"Número de chaveamentos de processos: {m.n_trocas}",
        f"Tempo total gasto em chaveamentos: {m.tempo_trocas} ms "
        f"({m.n_trocas} x {res.t_troca} ms)",
        f"Overhead de chaveamento: {m.tempo_trocas} / {m.tempo_total} = "
        f"{formatar_decimal(m.overhead, 4)} ({formatar_percentual(m.overhead)})",
        f"Tempo total para executar todos os processos: {m.tempo_total} ms",
        "",
        "Linha do tempo de ocupação da CPU:",
    ]
    largura = len(str(m.tempo_total))
    linhas += [f"[{ini:>{largura}} - {fim:>{largura}}) {rot}" for ini, fim, rot in m.intervalos]
    linhas += ["", "Diagrama de Gantt (Esc = Escalonador, --- = Ocioso):"]
    linhas += _gantt(m.intervalos)
    return linhas


def _gantt(intervalos: list[tuple[int, int, str]]) -> list[str]:
    """Gantt compacto (não proporcional): uma barra de rótulos e, embaixo, os instantes.

        | P1 | Esc | P2 |
        0    20    21   36
    """
    abrev = {ESCALONADOR: "Esc", OCIOSO: "---"}
    linhas = []
    for i in range(0, len(intervalos), SEGMENTOS_POR_LINHA_GANTT):
        grupo = intervalos[i:i + SEGMENTOS_POR_LINHA_GANTT]
        barra, escala = "", ""
        for ini, _, rot in grupo:
            texto = abrev.get(rot, rot)
            largura = max(len(texto), len(str(ini))) + 2
            barra += "| " + texto.ljust(largura - 1)
            escala += str(ini).ljust(largura + 1)
        if i > 0:
            linhas.append("")
        linhas += [barra + "|", escala + str(grupo[-1][1])]
    return linhas


def _vencedor(valor_rr: Fraction, valor_prio: Fraction) -> str:
    if valor_rr == valor_prio:
        return "Empate"
    return "Round Robin" if valor_rr < valor_prio else "Prioridade"


def _comparativo(rr: Metricas, pr: Metricas) -> list[str]:
    linhas = ["=== COMPARATIVO: ROUND ROBIN x PRIORIDADE ===", ""]
    dados = [
        ("Métrica", "Round Robin", "Prioridade"),
        None,  # separador
        ("Tempo médio de retorno (ms)",
         formatar_decimal(rr.retorno_medio, 2), formatar_decimal(pr.retorno_medio, 2)),
        ("Tempo médio de espera (ms)",
         formatar_decimal(rr.espera_media, 2), formatar_decimal(pr.espera_media, 2)),
        ("Número de chaveamentos", rr.n_trocas, pr.n_trocas),
        ("Tempo total em chaveamentos (ms)", rr.tempo_trocas, pr.tempo_trocas),
        ("Overhead de chaveamento", formatar_percentual(rr.overhead), formatar_percentual(pr.overhead)),
        ("Tempo total (ms)", rr.tempo_total, pr.tempo_total),
    ]
    for linha in dados:
        if linha is None:
            linhas.append("-" * 33 + "+" + "-" * 14 + "+" + "-" * 13)
        else:
            nome, a, b = linha
            linhas.append(f"{nome:<32} | {str(a):>12} | {str(b):>12}")
    linhas += [
        "",
        f"Menor tempo médio de retorno: {_vencedor(rr.retorno_medio, pr.retorno_medio)}",
        f"Menor overhead de chaveamento: {_vencedor(rr.overhead, pr.overhead)}",
    ]
    return linhas


def gerar_relatorio(nome_entrada: str, entrada: Entrada,
                    res_rr: Resultado, m_rr: Metricas,
                    res_prio: Resultado, m_prio: Metricas) -> str:
    """Monta o relatório completo como uma única string."""
    linhas = _cabecalho(nome_entrada, entrada)
    linhas += [""] + _secao(res_rr, m_rr)
    linhas += [""] + _secao(res_prio, m_prio)
    linhas += [""] + _comparativo(m_rr, m_prio)
    return "\n".join(linhas) + "\n"
