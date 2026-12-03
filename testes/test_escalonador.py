"""Testes do simulador (somente biblioteca padrão).

Rodar a partir da pasta do projeto:
    python3 -m unittest discover testes -v
"""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from fractions import Fraction
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import escalonador  # noqa: E402
from src.leitura import ErroEntrada, ler_arquivo, ler_texto  # noqa: E402
from src.metricas import agrupar_intervalos, calcular_metricas  # noqa: E402
from src.modelos import ESCALONADOR, OCIOSO, Processo  # noqa: E402
from src.prioridade import simular_prioridade  # noqa: E402
from src.round_robin import simular_round_robin  # noqa: E402

E, O = ESCALONADOR, OCIOSO


def P(pid, tch, prio, tcpu):
    return Processo(pid, tch, prio, tcpu)


def intervalos(res):
    return agrupar_intervalos(res.linha_do_tempo)


# ---------------------------------------------------------------------------
# Leitura da entrada
# ---------------------------------------------------------------------------
class TestLeitura(unittest.TestCase):

    def test_exemplo_do_enunciado_com_legendas(self):
        entrada = ler_arquivo(RAIZ / "entradas" / "EntradaProcessos.txt")
        self.assertEqual((entrada.n_proc, entrada.quantum, entrada.t_troca), (5, 20, 1))
        self.assertEqual(entrada.processos[0], P(1, 0, 1, 50))
        self.assertEqual(entrada.processos[-1], P(5, 6, 3, 60))
        self.assertEqual(len(entrada.processos), 5)  # legendas ignoradas

    def test_tolera_espacos_e_linhas_em_branco(self):
        entrada = ler_texto("\n  2 , 4 , 0 \n\n 7, 1 ,2,3 \n\n8,0,1,1\nlegenda qualquer\n")
        self.assertEqual(entrada.t_troca, 0)
        self.assertEqual(entrada.processos, [P(7, 1, 2, 3), P(8, 0, 1, 1)])

    def test_linhas_apos_nproc_sao_ignoradas_mesmo_parecendo_dados(self):
        entrada = ler_texto("1,2,1\n1,0,0,5\nID,Tch,Prio,Tcpu\n9,9,9,9\n")
        self.assertEqual(entrada.processos, [P(1, 0, 0, 5)])

    def test_erros(self):
        casos = {
            "": "vazio",
            "5,20\n": "nProc,quantum,tTroca",
            "2,20,1\n1,0,1,50\n": "só 1 linha",
            "1,20,1\n1,0,1\n": "ID,Tch,Prio,Tcpu",
            "1,20,1\n1,0,a,5\n": "inteiros",
            "2,20,1\n1,0,1,5\n1,2,1,5\n": "repetido",
            "1,0,1\n1,0,1,5\n": "quantum",
            "1,2,-1\n1,0,1,5\n": "tTroca",
            "1,2,1\n1,0,1,0\n": "Tcpu",
            "1,2,1\n1,-1,1,3\n": "Tch",
            "0,2,1\n": "nProc",
        }
        for texto, trecho in casos.items():
            with self.subTest(texto=texto):
                with self.assertRaises(ErroEntrada) as ctx:
                    ler_texto(texto)
                self.assertIn(trecho, str(ctx.exception))


# ---------------------------------------------------------------------------
# Convenções comuns (valem para os dois algoritmos)
# ---------------------------------------------------------------------------
class TestConvencoesComuns(unittest.TestCase):

    def ambos(self, processos, quantum=10, t_troca=2):
        return (simular_round_robin(processos, quantum, t_troca),
                simular_prioridade(processos, t_troca))

    def test_sem_troca_em_t0(self):
        for res in self.ambos([P(1, 0, 1, 3)]):
            self.assertEqual(res.linha_do_tempo, ["P1"] * 3)
            self.assertEqual(res.n_trocas, 0)

    def test_chegadas_simultaneas_em_ordem_de_id(self):
        # P2 vem antes no arquivo, mas P1 (menor ID) é escalonado primeiro.
        for res in self.ambos([P(2, 0, 1, 2), P(1, 0, 1, 2)]):
            self.assertEqual(intervalos(res)[0], (0, 2, "P1"))

    def test_sem_troca_apos_o_ultimo_processo(self):
        for res in self.ambos([P(1, 0, 1, 2), P(2, 0, 1, 2)]):
            self.assertEqual(intervalos(res), [(0, 2, "P1"), (2, 4, E), (4, 6, "P2")])
            self.assertEqual(res.n_trocas, 1)
            self.assertEqual(len(res.linha_do_tempo), 6)  # termina em P2, sem troca extra

    def test_cpu_ociosa_e_entrada_sem_troca(self):
        for res in self.ambos([P(1, 0, 1, 2), P(2, 5, 1, 2)]):
            self.assertEqual(intervalos(res), [(0, 2, "P1"), (2, 5, O), (5, 7, "P2")])
            self.assertEqual(res.n_trocas, 0)

    def test_escolha_no_fim_da_troca_inclui_chegada_durante_a_troca(self):
        # Troca [2,4); P3 chega em t=3 com prioridade melhor que P2.
        procs = [P(1, 0, 5, 2), P(2, 0, 5, 2), P(3, 3, 1, 2)]
        res = simular_prioridade(procs, t_troca=2)
        self.assertEqual(intervalos(res)[2], (4, 6, "P3"))

    def test_escolha_no_fim_da_troca_inclui_chegada_no_instante_final(self):
        # P3 chega exatamente em t=4, quando a troca [2,4) termina.
        procs = [P(1, 0, 5, 2), P(2, 0, 5, 2), P(3, 4, 1, 2)]
        res = simular_prioridade(procs, t_troca=2)
        self.assertEqual(intervalos(res)[2], (4, 6, "P3"))

    def test_t_troca_zero(self):
        # Trocas são contadas, mas não ocupam tempo.
        for res in self.ambos([P(1, 0, 1, 2), P(2, 0, 1, 2)], t_troca=0):
            self.assertEqual(intervalos(res), [(0, 2, "P1"), (2, 4, "P2")])
            self.assertEqual(res.n_trocas, 1)


# ---------------------------------------------------------------------------
# Round Robin
# ---------------------------------------------------------------------------
class TestRoundRobin(unittest.TestCase):

    def test_termina_antes_do_quantum_troca_imediata(self):
        res = simular_round_robin([P(1, 0, 0, 1), P(2, 0, 0, 3)], quantum=5, t_troca=1)
        self.assertEqual(intervalos(res), [(0, 1, "P1"), (1, 2, E), (2, 5, "P2")])

    def test_quantum_expira_com_fila_vazia_continua_sem_troca(self):
        res = simular_round_robin([P(1, 0, 0, 7)], quantum=2, t_troca=1)
        self.assertEqual(intervalos(res), [(0, 7, "P1")])
        self.assertEqual(res.n_trocas, 0)

    def test_preemptado_vai_para_o_fim_depois_das_chegadas_do_mesmo_instante(self):
        # Em t=2 o quantum de P1 expira e P3 chega: fila = [P2, P3, P1].
        procs = [P(1, 0, 0, 4), P(2, 1, 0, 1), P(3, 2, 0, 1)]
        res = simular_round_robin(procs, quantum=2, t_troca=1)
        rotulos = [r for _, _, r in intervalos(res) if r != E]
        self.assertEqual(rotulos, ["P1", "P2", "P3", "P1"])

    def test_quantum_reiniciado_apos_troca(self):
        # P2 entra após a troca com quantum completo (3 ms), não com o que sobrou de P1.
        procs = [P(1, 0, 0, 4), P(2, 0, 0, 4)]
        res = simular_round_robin(procs, quantum=3, t_troca=1)
        self.assertEqual(intervalos(res)[:3], [(0, 3, "P1"), (3, 4, E), (4, 7, "P2")])


# ---------------------------------------------------------------------------
# Prioridade
# ---------------------------------------------------------------------------
class TestPrioridade(unittest.TestCase):

    def test_preempcao_por_prioridade_estritamente_maior(self):
        res = simular_prioridade([P(1, 0, 2, 5), P(2, 2, 1, 1)], t_troca=1)
        self.assertEqual(intervalos(res),
                         [(0, 2, "P1"), (2, 3, E), (3, 4, "P2"), (4, 5, E), (5, 8, "P1")])
        self.assertEqual(res.n_trocas, 2)

    def test_prioridade_igual_nao_preempta(self):
        res = simular_prioridade([P(1, 0, 1, 5), P(2, 2, 1, 1)], t_troca=1)
        self.assertEqual(intervalos(res), [(0, 5, "P1"), (5, 6, E), (6, 7, "P2")])

    def test_empate_de_prioridade_resolvido_por_id(self):
        res = simular_prioridade([P(3, 0, 0, 1), P(9, 1, 1, 1), P(4, 1, 1, 1)], t_troca=1)
        self.assertEqual([r for _, _, r in intervalos(res) if r != E], ["P3", "P4", "P9"])


# ---------------------------------------------------------------------------
# Métricas
# ---------------------------------------------------------------------------
class TestMetricas(unittest.TestCase):

    def test_agrupar_intervalos(self):
        self.assertEqual(agrupar_intervalos(["P1", "P1", E, O, O, "P1"]),
                         [(0, 2, "P1"), (2, 3, E), (3, 5, O), (5, 6, "P1")])

    def test_retorno_espera_e_overhead(self):
        res = simular_round_robin([P(1, 0, 0, 2), P(2, 1, 0, 2)], quantum=5, t_troca=1)
        m = calcular_metricas(res)  # P1 [0,2), Esc [2,3), P2 [3,5)
        self.assertEqual(m.retorno, {1: 2, 2: 4})
        self.assertEqual(m.espera, {1: 0, 2: 2})
        self.assertEqual(m.retorno_medio, Fraction(3))
        self.assertEqual(m.tempo_total, 5)
        self.assertEqual(m.overhead, Fraction(1, 5))

    def test_valores_de_conferencia_do_enunciado(self):
        entrada = ler_arquivo(RAIZ / "entradas" / "EntradaProcessos.txt")
        rr = calcular_metricas(simular_round_robin(entrada.processos, 20, 1))
        pr = calcular_metricas(simular_prioridade(entrada.processos, 1))
        self.assertEqual((rr.retorno_medio, rr.espera_media), (Fraction("136.4"), Fraction("89.4")))
        self.assertEqual((rr.n_trocas, rr.tempo_total), (11, 246))
        self.assertEqual((pr.retorno_medio, pr.espera_media), (Fraction("141.4"), Fraction("94.4")))
        self.assertEqual((pr.n_trocas, pr.tempo_total), (5, 240))


# ---------------------------------------------------------------------------
# Saída completa x execução manual (testes/esperado/)
# ---------------------------------------------------------------------------
class TestSaidaContraEsperado(unittest.TestCase):

    def comparar(self, nome):
        gerado = escalonador.executar(RAIZ / "entradas" / f"{nome}.txt")
        esperado = (RAIZ / "testes" / "esperado" / f"Saida_{nome}.txt").read_text(encoding="utf-8")
        # Ignora diferenças só de espaços em branco: compara linha a linha as palavras.
        normalizar = lambda txt: [l.split() for l in txt.splitlines() if l.strip()]  # noqa: E731
        self.assertEqual(normalizar(gerado), normalizar(esperado))

    def test_teste1(self):
        self.comparar("Teste1")

    def test_teste2(self):
        self.comparar("Teste2")

    def test_cli_grava_arquivo_de_saida(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta) / "saida.txt"
            with redirect_stdout(io.StringIO()):
                codigo = escalonador.main(["escalonador.py",
                                           str(RAIZ / "entradas" / "Teste1.txt"), str(destino)])
            self.assertEqual(codigo, 0)
            self.assertIn("=== PRIORIDADE (preemptivo) ===", destino.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
