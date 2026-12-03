import unittest
from datetime import datetime, timedelta
from decimal import Decimal

from comum.excecoes import (
    EstadoInvalidoError,
    NaoEncontradoError,
    ValidacaoError,
)
from xepa_solidaria.models import (
    CentralDeColeta,
    CozinhaComunitaria,
    Feirante,
    Hortifruti,
    Preparado,
    StatusReserva,
    Voluntario,
)

AGORA = datetime(2026, 1, 10, 12, 0)


class TestXepaSolidaria(unittest.TestCase):
    def setUp(self) -> None:
        self.central = CentralDeColeta()
        self.feirante = Feirante("Rosa", "1", "Centro", "12")
        self.cozinha = CozinhaComunitaria("Panela", "2", "Centro", 50)
        self.voluntario = Voluntario(
            "Lia", "3", "Centro", "bike", Decimal("15")
        )
        for usuario in (self.feirante, self.cozinha, self.voluntario):
            self.central.cadastrar(usuario)
        self.lote = self.central.registrar_lote(
            self.feirante, Hortifruti("Banana", True), Decimal("30"), AGORA
        )

    def reservar(self, peso: str):
        return self.central.reservar(
            self.cozinha, self.lote.codigo, Decimal(peso), AGORA
        )

    def test_entrega_atualiza_os_totais(self) -> None:
        reserva = self.reservar("10")
        self.central.atribuir_voluntario(
            reserva.codigo, self.voluntario, AGORA
        )
        self.central.confirmar_entrega(reserva.codigo)
        self.assertIs(reserva.status, StatusReserva.ENTREGUE)
        self.assertEqual(self.feirante.total_doado_kg, Decimal("10"))
        self.assertEqual(self.cozinha.total_recebido_kg, Decimal("10"))
        self.assertEqual(self.voluntario.entregas, 1)
        self.assertEqual(self.central.total_entregue_kg(), Decimal("10"))
        with self.assertRaises(EstadoInvalidoError):
            self.central.cancelar_reserva(reserva.codigo)

    def test_peso_nunca_fica_negativo(self) -> None:
        self.reservar("25")
        with self.assertRaises(ValidacaoError):
            self.reservar("6")
        self.assertEqual(self.lote.peso_disponivel_kg, Decimal("5"))
        self.assertEqual(len(self.central.reservas), 1)

    def test_pesos_invalidos(self) -> None:
        for peso in ("0", "-1", "NaN", "Infinity"):
            with self.subTest(peso=peso), self.assertRaises(ValidacaoError):
                self.reservar(peso)

    def test_cancelamento_devolve_o_peso_uma_vez(self) -> None:
        reserva = self.reservar("10")
        self.central.cancelar_reserva(reserva.codigo)
        self.assertEqual(self.lote.peso_disponivel_kg, Decimal("30"))
        with self.assertRaises(EstadoInvalidoError):
            self.central.cancelar_reserva(reserva.codigo)
        self.assertEqual(self.lote.peso_disponivel_kg, Decimal("30"))

    def test_capacidade_do_voluntario(self) -> None:
        reserva = self.reservar("16")
        with self.assertRaises(ValidacaoError):
            self.central.atribuir_voluntario(
                reserva.codigo, self.voluntario, AGORA
            )
        self.assertIs(reserva.status, StatusReserva.PENDENTE)

    def test_nao_entrega_sem_voluntario(self) -> None:
        reserva = self.reservar("5")
        with self.assertRaises(EstadoInvalidoError):
            self.central.confirmar_entrega(reserva.codigo)

    def test_lote_vencido(self) -> None:
        depois = AGORA + timedelta(hours=24)
        self.assertEqual(self.central.lotes_disponiveis(depois), [])
        with self.assertRaises(EstadoInvalidoError):
            self.central.reservar(
                self.cozinha, self.lote.codigo, Decimal("1"), depois
            )

    def test_validade_e_ordem_de_urgencia(self) -> None:
        caldo = self.central.registrar_lote(
            self.feirante, Preparado("Caldo", False), Decimal("2"), AGORA
        )
        self.assertEqual(caldo.vence_em, AGORA + timedelta(hours=4))
        self.assertEqual(
            self.central.lotes_disponiveis(AGORA), [caldo, self.lote]
        )

    def test_exige_cadastro(self) -> None:
        estranho = CozinhaComunitaria("Outra", "9", "Centro", 10)
        with self.assertRaises(NaoEncontradoError):
            self.central.reservar(
                estranho, self.lote.codigo, Decimal("1"), AGORA
            )
        with self.assertRaises(ValidacaoError):
            self.central.cadastrar(self.cozinha)


if __name__ == "__main__":
    unittest.main()
