import unittest
from datetime import datetime, timedelta

from comum.excecoes import (
    EstadoInvalidoError,
    NaoEncontradoError,
    ValidacaoError,
)
from olho_dagua.models import (
    CentralDeAtendimento,
    EquipeManutencao,
    EsgotoAberto,
    FaltaDeAgua,
    StatusOcorrencia,
    Vazamento,
)

AGORA = datetime(2026, 1, 10, 12, 0)


class TestOlhoDagua(unittest.TestCase):
    def setUp(self) -> None:
        self.central = CentralDeAtendimento()
        self.morador = self.central.cadastrar_morador("Nina", "1")
        self.equipe = EquipeManutencao("Norte", "Paulo")
        self.central.adicionar_equipe(self.equipe)
        self.dados = (self.morador, "Problema", "Rua A", "1", "B", "", AGORA)
        self.vazamento = Vazamento(*self.dados, 1)
        self.protocolo = self.central.registrar(self.vazamento)

    def test_protocolo_e_consulta(self) -> None:
        self.assertEqual(self.protocolo, "OD-0001")
        self.assertIs(self.central.consultar(" od-0001 "), self.vazamento)
        with self.assertRaises(NaoEncontradoError):
            self.central.consultar("OD-9999")
        with self.assertRaises(EstadoInvalidoError):
            self.central.registrar(self.vazamento)

    def test_fluxo_de_status_e_historico(self) -> None:
        with self.assertRaises(EstadoInvalidoError):
            self.central.resolver(self.protocolo, "ok", AGORA)
        self.central.iniciar_atendimento(self.protocolo, self.equipe, AGORA)
        self.central.resolver(self.protocolo, "ok", AGORA)
        self.assertEqual(
            [a.status for a in self.vazamento.historico],
            list(StatusOcorrencia),
        )
        self.assertEqual(self.central.fila_por_prioridade(), [])
        with self.assertRaises(EstadoInvalidoError):
            self.central.iniciar_atendimento(
                self.protocolo, self.equipe, AGORA
            )

    def test_solucao_em_branco_nao_muda_o_status(self) -> None:
        self.central.iniciar_atendimento(self.protocolo, self.equipe, AGORA)
        with self.assertRaises(ValidacaoError):
            self.central.resolver(self.protocolo, "  ", AGORA)
        self.assertIs(self.vazamento.status, StatusOcorrencia.EM_ATENDIMENTO)

    def test_prioridade_e_prazo_por_tipo(self) -> None:
        casos = [
            (Vazamento(*self.dados, 3), 90, 12),
            (EsgotoAberto(*self.dados, False), 70, 48),
            (EsgotoAberto(*self.dados, True), 90, 24),
            (FaltaDeAgua(*self.dados, 10), 50, 24),
            (FaltaDeAgua(*self.dados, 500), 100, 12),
        ]
        for ocorrencia, prioridade, prazo in casos:
            with self.subTest(tipo=ocorrencia.tipo, prioridade=prioridade):
                self.assertEqual(
                    ocorrencia.calcular_prioridade(), prioridade
                )
                self.assertEqual(
                    ocorrencia.prazo_atendimento_horas(), prazo
                )

    def test_fila_ordenada(self) -> None:
        urgente = FaltaDeAgua(*self.dados, 80)
        self.central.registrar(urgente)
        self.assertEqual(
            self.central.fila_por_prioridade(), [urgente, self.vazamento]
        )

    def test_atraso(self) -> None:
        limite = AGORA + timedelta(hours=72)
        self.assertEqual(self.central.atrasadas(limite), [])
        self.assertEqual(
            self.central.atrasadas(limite + timedelta(minutes=1)),
            [self.vazamento],
        )

    def test_dados_invalidos(self) -> None:
        with self.assertRaises(ValidacaoError):
            Vazamento(*self.dados, 4)
        with self.assertRaises(ValidacaoError):
            FaltaDeAgua(*self.dados, 0)
        with self.assertRaises(NaoEncontradoError):
            self.central.iniciar_atendimento(
                self.protocolo, EquipeManutencao("X", "Y"), AGORA
            )


if __name__ == "__main__":
    unittest.main()
