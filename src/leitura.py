"""Leitura e validação do arquivo de entrada.

Formato:
    linha 1:              nProc,quantum,tTroca
    linhas 2..nProc+1:    ID,Tch,Prio,Tcpu
    linhas seguintes:     ignoradas (podem conter só legendas)

Espaços em volta dos valores e linhas em branco são tolerados.
"""

from pathlib import Path

from .modelos import Entrada, Processo


class ErroEntrada(Exception):
    """Erro de formato ou de valor no arquivo de entrada."""


def ler_arquivo(caminho: str | Path) -> Entrada:
    """Lê o arquivo do disco e devolve a Entrada validada."""
    dados = Path(caminho).read_bytes()
    try:
        texto = dados.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = dados.decode("latin-1")  # arquivos salvos no Windows
    return ler_texto(texto)


def ler_texto(texto: str) -> Entrada:
    """Interpreta o conteúdo do arquivo de entrada."""
    # Guarda o número da linha original para mensagens de erro claras.
    linhas = [(n, l.strip()) for n, l in enumerate(texto.splitlines(), start=1) if l.strip()]
    if not linhas:
        raise ErroEntrada("arquivo vazio")

    n_linha, conteudo = linhas[0]
    n_proc, quantum, t_troca = _inteiros(conteudo, 3, n_linha, "nProc,quantum,tTroca")
    _exigir(n_proc >= 1, n_linha, "nProc deve ser >= 1")
    _exigir(quantum >= 1, n_linha, "quantum deve ser >= 1")
    _exigir(t_troca >= 0, n_linha, "tTroca deve ser >= 0")

    linhas_proc = linhas[1:1 + n_proc]  # o que vier depois é legenda: ignorado
    processos = [_ler_processo(conteudo, n) for n, conteudo in linhas_proc]
    if len(processos) < n_proc:
        raise ErroEntrada(
            f"nProc = {n_proc}, mas o arquivo tem só {len(processos)} linha(s) de processo")
    _verificar_ids_unicos(processos)
    return Entrada(n_proc, quantum, t_troca, processos)


def _ler_processo(conteudo: str, n_linha: int) -> Processo:
    pid, tch, prio, tcpu = _inteiros(conteudo, 4, n_linha, "ID,Tch,Prio,Tcpu")
    _exigir(tch >= 0, n_linha, f"Tch do processo {pid} deve ser >= 0")
    _exigir(tcpu >= 1, n_linha, f"Tcpu do processo {pid} deve ser >= 1")
    return Processo(pid, tch, prio, tcpu)


def _inteiros(conteudo: str, quantidade: int, n_linha: int, formato: str) -> list[int]:
    """Separa a linha por vírgulas e converte cada campo para int."""
    campos = [c.strip() for c in conteudo.split(",")]
    if len(campos) != quantidade:
        raise ErroEntrada(
            f"linha {n_linha}: esperado '{formato}' ({quantidade} valores), "
            f"encontrado '{conteudo}'")
    try:
        return [int(c) for c in campos]
    except ValueError:
        raise ErroEntrada(
            f"linha {n_linha}: todos os valores devem ser inteiros, encontrado '{conteudo}'"
        ) from None


def _exigir(condicao: bool, n_linha: int, mensagem: str) -> None:
    if not condicao:
        raise ErroEntrada(f"linha {n_linha}: {mensagem}")


def _verificar_ids_unicos(processos: list[Processo]) -> None:
    vistos = set()
    for p in processos:
        if p.id in vistos:
            raise ErroEntrada(f"ID de processo repetido: {p.id}")
        vistos.add(p.id)
