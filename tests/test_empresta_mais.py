import unittest
from datetime import date, timedelta

from comum.excecoes import (
    EstadoInvalidoError,
    NaoEncontradoError,
    ValidacaoError,
)
from empresta_mais.models import (
    BancoComunitario,
    CadeiraDeRodas,
    CamaHospitalar,
    Muleta,
    StatusEquipamento,
)

HOJE = date(2026, 1, 10)


class TestEmprestaMais(unittest.TestCase):
    def setUp(self) -> None:
        self.banco = BancoComunitario("Teste")
        self.doador = self.banco.cadastrar_doador("Ana", "1")
        self.pessoa = self.banco.cadastrar_beneficiario("Bia", "2", "Centro")
        self.codigo = self.banco.receber_doacao(
            Muleta("Muleta", self.doador, 120)
        )

    def liberar(self, codigo: int) -> None:
        self.banco.higienizar(codigo, "Voluntário", HOJE)

    def test_ciclo_completo_volta_para_higienizacao(self) -> None:
        self.liberar(self.codigo)
        self.banco.emprestar(self.codigo, self.pessoa, HOJE, 10)
        self.banco.devolver(self.codigo, HOJE)
        item = self.banco.buscar_equipamento(self.codigo)
        self.assertIs(item.status, StatusEquipamento.EM_HIGIENIZACAO)
        self.assertEqual(len(item.higienizacoes), 1)
        self.assertEqual(self.banco.emprestimos_ativos, ())

    def test_nao_empresta_sem_higienizar(self) -> None:
        with self.assertRaises(EstadoInvalidoError):
            self.banco.emprestar(self.codigo, self.pessoa, HOJE, 10)
        self.assertEqual(self.banco.emprestimos_ativos, ())

    def test_prazo_maximo_depende_do_tipo(self) -> None:
        itens = [
            CadeiraDeRodas("c", self.doador, 40),
            Muleta("m", self.doador, 120),
            CamaHospitalar("h", self.doador, False),
        ]
        self.assertEqual(
            [i.prazo_maximo_dias() for i in itens], [90, 45, 180]
        )

    def test_prazo_excedido_mantem_item_disponivel(self) -> None:
        self.liberar(self.codigo)
        with self.assertRaises(ValidacaoError):
            self.banco.emprestar(self.codigo, self.pessoa, HOJE, 46)
        self.assertEqual(len(self.banco.listar_disponiveis()), 1)

    def test_um_item_por_tipo_por_beneficiario(self) -> None:
        outro = self.banco.receber_doacao(Muleta("Outra", self.doador, 110))
        self.liberar(self.codigo)
        self.liberar(outro)
        self.banco.emprestar(self.codigo, self.pessoa, HOJE, 10)
        with self.assertRaises(EstadoInvalidoError):
            self.banco.emprestar(outro, self.pessoa, HOJE, 10)

    def test_atraso(self) -> None:
        self.liberar(self.codigo)
        self.banco.emprestar(self.codigo, self.pessoa, HOJE, 10)
        no_prazo = HOJE + timedelta(days=10)
        self.assertEqual(self.banco.listar_atrasados(no_prazo), [])
        depois = HOJE + timedelta(days=13)
        self.assertEqual(
            self.banco.listar_atrasados(depois)[0].dias_de_atraso(depois), 3
        )

    def test_devolucao_invalida(self) -> None:
        with self.assertRaises(EstadoInvalidoError):
            self.banco.devolver(self.codigo, HOJE)
        with self.assertRaises(NaoEncontradoError):
            self.banco.devolver(99, HOJE)

    def test_mesma_doacao_nao_entra_duas_vezes(self) -> None:
        item = self.banco.buscar_equipamento(self.codigo)
        with self.assertRaises(EstadoInvalidoError):
            self.banco.receber_doacao(item)
        self.assertEqual(len(self.banco.equipamentos), 1)


if __name__ == "__main__":
    unittest.main()
