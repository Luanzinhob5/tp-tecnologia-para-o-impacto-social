"""Classes do Empresta+, conforme diagramas/empresta_mais.drawio."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum

from comum.excecoes import (
    EstadoInvalidoError,
    NaoEncontradoError,
    ValidacaoError,
    validar_positivo,
    validar_texto,
)


class StatusEquipamento(Enum):
    EM_HIGIENIZACAO = "em higienização"
    DISPONIVEL = "disponível"
    EMPRESTADO = "emprestado"


@dataclass(frozen=True)
class Doador:
    nome: str
    telefone: str


@dataclass(frozen=True)
class Beneficiario:
    nome: str
    telefone: str
    bairro: str


@dataclass(frozen=True)
class Higienizacao:
    """Registro de uma limpeza feita antes de liberar o equipamento."""

    data: date
    responsavel: str
    protocolo: str


class Equipamento(ABC):
    """Equipamento doado. As subclasses definem prazo e higienização."""

    def __init__(self, descricao: str, doador: Doador) -> None:
        self._codigo: int | None = None
        self._descricao = validar_texto(descricao, "Descrição")
        self._doador = doador
        # Toda doação precisa ser higienizada antes do primeiro empréstimo.
        self._status = StatusEquipamento.EM_HIGIENIZACAO
        self._higienizacoes: list[Higienizacao] = []

    @property
    def codigo(self) -> int | None:
        return self._codigo

    @property
    def descricao(self) -> str:
        return self._descricao

    @property
    def doador(self) -> Doador:
        return self._doador

    @property
    def status(self) -> StatusEquipamento:
        return self._status

    @property
    def higienizacoes(self) -> tuple[Higienizacao, ...]:
        return tuple(self._higienizacoes)

    @property
    @abstractmethod
    def tipo(self) -> str:
        """Nome do tipo de equipamento."""

    @abstractmethod
    def prazo_maximo_dias(self) -> int:
        """Maior prazo de empréstimo permitido."""

    @abstractmethod
    def protocolo_higienizacao(self) -> str:
        """Procedimento de limpeza exigido."""

    @abstractmethod
    def detalhes(self) -> str:
        """Característica específica do equipamento."""

    def registrar_codigo(self, codigo: int) -> None:
        if self._codigo is not None:
            raise EstadoInvalidoError("Este equipamento já foi recebido.")
        self._codigo = validar_positivo(codigo, "Código")

    def emprestar(self) -> None:
        self._exigir_status(StatusEquipamento.DISPONIVEL)
        self._status = StatusEquipamento.EMPRESTADO

    def devolver(self) -> None:
        self._exigir_status(StatusEquipamento.EMPRESTADO)
        self._status = StatusEquipamento.EM_HIGIENIZACAO

    def liberar(self, responsavel: str, data: date) -> Higienizacao:
        """Registra a higienização e torna o equipamento disponível."""
        self._exigir_status(StatusEquipamento.EM_HIGIENIZACAO)
        registro = Higienizacao(
            data,
            validar_texto(responsavel, "Responsável"),
            self.protocolo_higienizacao(),
        )
        self._higienizacoes.append(registro)
        self._status = StatusEquipamento.DISPONIVEL
        return registro

    def _exigir_status(self, esperado: StatusEquipamento) -> None:
        if self._status is not esperado:
            raise EstadoInvalidoError(
                f"Equipamento está {self._status.value}; "
                f"a operação exige que esteja {esperado.value}."
            )


class CadeiraDeRodas(Equipamento):
    def __init__(
        self, descricao: str, doador: Doador, largura_assento_cm: int
    ) -> None:
        super().__init__(descricao, doador)
        self._largura_assento_cm = validar_positivo(
            largura_assento_cm, "Largura do assento"
        )

    @property
    def tipo(self) -> str:
        return "Cadeira de rodas"

    def prazo_maximo_dias(self) -> int:
        return 90

    def protocolo_higienizacao(self) -> str:
        return "Lavar assento e encosto, desinfetar aros e testar freios"

    def detalhes(self) -> str:
        return f"assento de {self._largura_assento_cm} cm"


class Muleta(Equipamento):
    def __init__(
        self, descricao: str, doador: Doador, altura_maxima_cm: int
    ) -> None:
        super().__init__(descricao, doador)
        self._altura_maxima_cm = validar_positivo(
            altura_maxima_cm, "Altura máxima"
        )

    @property
    def tipo(self) -> str:
        return "Muleta"

    def prazo_maximo_dias(self) -> int:
        return 45

    def protocolo_higienizacao(self) -> str:
        return "Desinfetar apoios com álcool 70% e conferir ponteiras"

    def detalhes(self) -> str:
        return f"regulável até {self._altura_maxima_cm} cm"


class CamaHospitalar(Equipamento):
    def __init__(
        self, descricao: str, doador: Doador, motorizada: bool
    ) -> None:
        super().__init__(descricao, doador)
        self._motorizada = motorizada

    @property
    def tipo(self) -> str:
        return "Cama hospitalar"

    def prazo_maximo_dias(self) -> int:
        return 180

    def protocolo_higienizacao(self) -> str:
        passos = "Desinfetar estrutura e grades e trocar a capa do colchão"
        if self._motorizada:
            passos += ", testando a parte elétrica"
        return passos

    def detalhes(self) -> str:
        return "motorizada" if self._motorizada else "manual"


class Emprestimo:
    """Liga um equipamento a um beneficiário por um período."""

    def __init__(
        self,
        equipamento: Equipamento,
        beneficiario: Beneficiario,
        data_inicio: date,
        dias: int,
    ) -> None:
        validar_positivo(dias, "Prazo em dias")
        if dias > equipamento.prazo_maximo_dias():
            raise ValidacaoError(
                f"{equipamento.tipo} pode ser emprestado por no máximo "
                f"{equipamento.prazo_maximo_dias()} dias."
            )
        self._equipamento = equipamento
        self._beneficiario = beneficiario
        self._data_inicio = data_inicio
        self._data_prevista = data_inicio + timedelta(days=dias)
        self._data_devolucao: date | None = None

    @property
    def equipamento(self) -> Equipamento:
        return self._equipamento

    @property
    def beneficiario(self) -> Beneficiario:
        return self._beneficiario

    @property
    def data_prevista(self) -> date:
        return self._data_prevista

    @property
    def ativo(self) -> bool:
        return self._data_devolucao is None

    def dias_de_atraso(self, hoje: date) -> int:
        referencia = self._data_devolucao or hoje
        return max((referencia - self._data_prevista).days, 0)

    def registrar_devolucao(self, data: date) -> None:
        if not self.ativo:
            raise EstadoInvalidoError("Este empréstimo já foi encerrado.")
        if data < self._data_inicio:
            raise ValidacaoError("Devolução anterior ao empréstimo.")
        self._data_devolucao = data


class BancoComunitario:
    """Reúne os cadastros e coordena os empréstimos."""

    def __init__(self, nome: str) -> None:
        self._nome = validar_texto(nome, "Nome do banco")
        self._doadores: list[Doador] = []
        self._beneficiarios: list[Beneficiario] = []
        self._equipamentos: dict[int, Equipamento] = {}
        self._emprestimos: list[Emprestimo] = []

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def doadores(self) -> tuple[Doador, ...]:
        return tuple(self._doadores)

    @property
    def beneficiarios(self) -> tuple[Beneficiario, ...]:
        return tuple(self._beneficiarios)

    @property
    def equipamentos(self) -> tuple[Equipamento, ...]:
        return tuple(self._equipamentos.values())

    @property
    def emprestimos_ativos(self) -> tuple[Emprestimo, ...]:
        return tuple(e for e in self._emprestimos if e.ativo)

    def cadastrar_doador(self, nome: str, telefone: str) -> Doador:
        doador = Doador(
            validar_texto(nome, "Nome"), validar_texto(telefone, "Telefone")
        )
        self._doadores.append(doador)
        return doador

    def cadastrar_beneficiario(
        self, nome: str, telefone: str, bairro: str
    ) -> Beneficiario:
        beneficiario = Beneficiario(
            validar_texto(nome, "Nome"),
            validar_texto(telefone, "Telefone"),
            validar_texto(bairro, "Bairro"),
        )
        self._beneficiarios.append(beneficiario)
        return beneficiario

    def receber_doacao(self, equipamento: Equipamento) -> int:
        """Inclui o equipamento no acervo e devolve o código gerado."""
        codigo = len(self._equipamentos) + 1
        equipamento.registrar_codigo(codigo)
        self._equipamentos[codigo] = equipamento
        return codigo

    def buscar_equipamento(self, codigo: int) -> Equipamento:
        if codigo not in self._equipamentos:
            raise NaoEncontradoError(f"Não há equipamento de código {codigo}.")
        return self._equipamentos[codigo]

    def higienizar(
        self, codigo: int, responsavel: str, data: date
    ) -> Higienizacao:
        return self.buscar_equipamento(codigo).liberar(responsavel, data)

    def emprestar(
        self,
        codigo: int,
        beneficiario: Beneficiario,
        data: date,
        dias: int,
    ) -> Emprestimo:
        equipamento = self.buscar_equipamento(codigo)
        if any(
            e.beneficiario == beneficiario
            and e.equipamento.tipo == equipamento.tipo
            for e in self.emprestimos_ativos
        ):
            raise EstadoInvalidoError(
                f"{beneficiario.nome} já está com um item do tipo "
                f"{equipamento.tipo}."
            )
        # O empréstimo valida o prazo antes de o status ser alterado.
        emprestimo = Emprestimo(equipamento, beneficiario, data, dias)
        equipamento.emprestar()
        self._emprestimos.append(emprestimo)
        return emprestimo

    def devolver(self, codigo: int, data: date) -> Emprestimo:
        equipamento = self.buscar_equipamento(codigo)
        for emprestimo in self.emprestimos_ativos:
            if emprestimo.equipamento is equipamento:
                emprestimo.registrar_devolucao(data)
                equipamento.devolver()
                return emprestimo
        raise EstadoInvalidoError("Este equipamento não está emprestado.")

    def listar_disponiveis(self) -> list[Equipamento]:
        return [
            e
            for e in self._equipamentos.values()
            if e.status is StatusEquipamento.DISPONIVEL
        ]

    def listar_atrasados(self, hoje: date) -> list[Emprestimo]:
        return [e for e in self.emprestimos_ativos if e.dias_de_atraso(hoje)]
