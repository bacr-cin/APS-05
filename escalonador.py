#!/usr/bin/env python3
"""APS 05 - Simulador de escalonamento de processos (Round Robin e Prioridade).

Uso:
    python3 escalonador.py <arquivo_entrada> [arquivo_saida]

Sem arquivo_saida, grava em saidas/Saida_<NomeDaEntrada>.txt.
O relatório também é impresso no terminal.
"""

import sys
from pathlib import Path

from src.leitura import ErroEntrada, ler_arquivo
from src.metricas import calcular_metricas
from src.prioridade import simular_prioridade
from src.round_robin import simular_round_robin
from src.saida import gerar_relatorio

PASTA_SAIDAS = Path(__file__).resolve().parent / "saidas"


def executar(caminho_entrada: Path) -> str:
    """Lê a entrada, roda os dois escalonadores e devolve o relatório."""
    entrada = ler_arquivo(caminho_entrada)
    res_rr = simular_round_robin(entrada.processos, entrada.quantum, entrada.t_troca)
    res_prio = simular_prioridade(entrada.processos, entrada.t_troca)
    return gerar_relatorio(caminho_entrada.name, entrada,
                           res_rr, calcular_metricas(res_rr),
                           res_prio, calcular_metricas(res_prio))


def caminho_saida_padrao(caminho_entrada: Path) -> Path:
    return PASTA_SAIDAS / f"Saida_{caminho_entrada.stem}.txt"


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print("Uso: python3 escalonador.py <arquivo_entrada> [arquivo_saida]", file=sys.stderr)
        return 2

    entrada = Path(argv[1])
    saida = Path(argv[2]) if len(argv) == 3 else caminho_saida_padrao(entrada)
    try:
        relatorio = executar(entrada)
    except FileNotFoundError:
        print(f"Erro: arquivo de entrada não encontrado: {entrada}", file=sys.stderr)
        return 1
    except ErroEntrada as erro:
        print(f"Erro no arquivo de entrada '{entrada}': {erro}", file=sys.stderr)
        return 1

    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(relatorio, encoding="utf-8")
    print(relatorio, end="")
    print(f"\n[Relatório gravado em: {saida}]")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
