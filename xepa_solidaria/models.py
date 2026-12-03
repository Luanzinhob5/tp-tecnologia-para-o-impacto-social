"""Classes da Xepa Solidária, conforme diagramas/xepa_solidaria.drawio."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum

from comum.excecoes import (
    EstadoInvalidoError,
    NaoEncontradoError,
    ValidacaoError,
    validar_positivo,
    validar_texto,
)


class StatusReserva(Enum):
    PENDENTE = "aguardando voluntário"
    EM_TRANSPORTE = "em transporte"
    ENTREGUE = "entregue"
    CANCELADA = "cancelada"


def _validar_peso(peso_kg: Decimal) -> Decimal:
    if (
        not isinstance(peso_kg, Decimal)
        or not peso_kg.is_finite()
        or peso_kg <= 0
    ):
        raise ValidacaoError("O peso deve ser um número maior que zero.")
    return peso_kg


class Alimento(ABC):
    """Alimento doado. Cada tipo tem validade e cuidados próprios."""

    def __init__(self, nome: str) -> None:
        self._nome = validar_texto(nome, "Nome do alimento")

    @property
    def nome(self) -> str:
        return self._nome

    @abstractmethod
    def horas_ate_vencer(self) -> int:
        """Tempo em que o alimento ainda pode ser aproveitado."""

    @abstractmethod
    def orientacao(self) -> str:
        """Cuidado necessário no transporte."""


class Hortifruti(Alimento):
    def __init__(self, nome: str, maduro: bool) -> None:
        super().__init__(nome)
        self._maduro = maduro

    @property
    def maduro(self) -> bool:
        return self._maduro

    def horas_ate_vencer(self) -> int:
        return 24 if self._maduro else 72

    def orientacao(self) -> str:
        if self._maduro:
            return "Consumir logo e não empilhar caixas"
        return "Manter à sombra, em local ventilado"


class Preparado(Alimento):
    def __init__(self, nome: str, refrigerado: bool) -> None:
        super().__init__(nome)
        self._refrigerado = refrigerado

    @property
    def refrigerado(self) -> bool:
        return self._refrigerado

    def horas_ate_vencer(self) -> int:
        return 12 if self._refrigerado else 4

    def orientacao(self) -> str:
        if self._refrigerado:
            return "Transportar em caixa térmica"
        return "Servir imediatamente"


class Usuario(ABC):
    """Participante da rede."""

    def __init__(self, nome: str, telefone: str, bairro: str) -> None:
        self._nome = validar_texto(nome, "Nome")
        self._telefone = validar_texto(telefone, "Telefone")
        self._bairro = validar_texto(bairro, "Bairro")

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def telefone(self) -> str:
        return self._telefone

    @property
    def bairro(self) -> str:
        return self._bairro

    @abstractmethod
    def resumo_painel(self) -> str:
        """Linha do painel de impacto, diferente para cada perfil."""


class Feirante(Usuario):
    def __init__(
        self, nome: str, telefone: str, bairro: str, banca: str
    ) -> None:
        super().__init__(nome, telefone, bairro)
        self._banca = validar_texto(banca, "Banca")
        self._total_doado_kg = Decimal("0")

    @property
    def banca(self) -> str:
        return self._banca

    @property
    def total_doado_kg(self) -> Decimal:
        return self._total_doado_kg

    def somar_doacao(self, peso_kg: Decimal) -> None:
        self._total_doado_kg += _validar_peso(peso_kg)

    def resumo_painel(self) -> str:
        return (
            f"Feirante {self.nome} ({self._banca}): "
            f"{self._total_doado_kg} kg doados"
        )


class CozinhaComunitaria(Usuario):
    def __init__(
        self,
        nome: str,
        telefone: str,
        bairro: str,
        refeicoes_por_dia: int,
    ) -> None:
        super().__init__(nome, telefone, bairro)
        self._refeicoes_por_dia = validar_positivo(
            refeicoes_por_dia, "Refeições por dia"
        )
        self._total_recebido_kg = Decimal("0")

    @property
    def refeicoes_por_dia(self) -> int:
        return self._refeicoes_por_dia

    @property
    def total_recebido_kg(self) -> Decimal:
        return self._total_recebido_kg

    def somar_recebimento(self, peso_kg: Decimal) -> None:
        self._total_recebido_kg += _validar_peso(peso_kg)

    def resumo_painel(self) -> str:
        return (
            f"Cozinha {self.nome} ({self._refeicoes_por_dia} refeições/dia): "
            f"{self._total_recebido_kg} kg recebidos"
        )


class Voluntario(Usuario):
    def __init__(
        self,
        nome: str,
        telefone: str,
        bairro: str,
        veiculo: str,
        capacidade_kg: Decimal,
    ) -> None:
        super().__init__(nome, telefone, bairro)
        self._veiculo = validar_texto(veiculo, "Veículo")
        self._capacidade_kg = _validar_peso(capacidade_kg)
        self._entregas = 0

    @property
    def veiculo(self) -> str:
        return self._veiculo

    @property
    def capacidade_kg(self) -> Decimal:
        return self._capacidade_kg

    @property
    def entregas(self) -> int:
        return self._entregas

    def consegue_levar(self, peso_kg: Decimal) -> bool:
        return peso_kg <= self._capacidade_kg

    def somar_entrega(self) -> None:
        self._entregas += 1

    def resumo_painel(self) -> str:
        return (
            f"Voluntário {self.nome} ({self._veiculo}, até "
            f"{self._capacidade_kg} kg): {self._entregas} entrega(s)"
        )


class Lote:
    """Excedente registrado por um feirante."""

    def __init__(
        self,
        codigo: int,
        feirante: Feirante,
        alimento: Alimento,
        peso_kg: Decimal,
        registrado_em: datetime,
    ) -> None:
        self._codigo = validar_positivo(codigo, "Código")
        self._feirante = feirante
        self._alimento = alimento
        self._peso_total_kg = _validar_peso(peso_kg)
        self._peso_disponivel_kg = peso_kg
        self._registrado_em = registrado_em

    @property
    def codigo(self) -> int:
        return self._codigo

    @property
    def feirante(self) -> Feirante:
        return self._feirante

    @property
    def alimento(self) -> Alimento:
        return self._alimento

    @property
    def peso_total_kg(self) -> Decimal:
        return self._peso_total_kg

    @property
    def peso_disponivel_kg(self) -> Decimal:
        return self._peso_disponivel_kg

    @property
    def registrado_em(self) -> datetime:
        return self._registrado_em

    @property
    def vence_em(self) -> datetime:
        # Polimorfismo: o prazo depende da subclasse do alimento.
        horas = self._alimento.horas_ate_vencer()
        return self._registrado_em + timedelta(hours=horas)

    def esta_vencido(self, agora: datetime) -> bool:
        return agora >= self.vence_em

    def retirar(self, peso_kg: Decimal, agora: datetime) -> None:
        _validar_peso(peso_kg)
        if self.esta_vencido(agora):
            raise EstadoInvalidoError("Este lote já venceu.")
        if peso_kg > self._peso_disponivel_kg:
            raise ValidacaoError(
                f"Há apenas {self._peso_disponivel_kg} kg disponíveis."
            )
        self._peso_disponivel_kg -= peso_kg

    def estornar(self, peso_kg: Decimal) -> None:
        """Devolve ao lote o peso de uma reserva cancelada."""
        _validar_peso(peso_kg)
        if self._peso_disponivel_kg + peso_kg > self._peso_total_kg:
            raise ValidacaoError("Estorno maior que o peso retirado.")
        self._peso_disponivel_kg += peso_kg


class Reserva:
    """Pedido de uma cozinha sobre parte de um lote."""

    def __init__(
        self,
        codigo: int,
        lote: Lote,
        cozinha: CozinhaComunitaria,
        peso_kg: Decimal,
    ) -> None:
        self._codigo = validar_positivo(codigo, "Código")
        self._lote = lote
        self._cozinha = cozinha
        self._peso_kg = _validar_peso(peso_kg)
        self._voluntario: Voluntario | None = None
        self._status = StatusReserva.PENDENTE

    @property
    def codigo(self) -> int:
        return self._codigo

    @property
    def lote(self) -> Lote:
        return self._lote

    @property
    def cozinha(self) -> CozinhaComunitaria:
        return self._cozinha

    @property
    def peso_kg(self) -> Decimal:
        return self._peso_kg

    @property
    def voluntario(self) -> Voluntario | None:
        return self._voluntario

    @property
    def status(self) -> StatusReserva:
        return self._status

    def atribuir_voluntario(
        self, voluntario: Voluntario, agora: datetime
    ) -> None:
        self._exigir_status(StatusReserva.PENDENTE)
        if self._lote.esta_vencido(agora):
            raise EstadoInvalidoError("O lote venceu; cancele a reserva.")
        if not voluntario.consegue_levar(self._peso_kg):
            raise ValidacaoError(
                f"{voluntario.nome} transporta até "
                f"{voluntario.capacidade_kg} kg."
            )
        self._voluntario = voluntario
        self._status = StatusReserva.EM_TRANSPORTE

    def confirmar_entrega(self) -> None:
        self._exigir_status(StatusReserva.EM_TRANSPORTE)
        self._status = StatusReserva.ENTREGUE
        self._lote.feirante.somar_doacao(self._peso_kg)
        self._cozinha.somar_recebimento(self._peso_kg)
        self._voluntario.somar_entrega()

    def cancelar(self) -> None:
        self._exigir_status(
            StatusReserva.PENDENTE, StatusReserva.EM_TRANSPORTE
        )
        self._lote.estornar(self._peso_kg)
        self._status = StatusReserva.CANCELADA

    def _exigir_status(self, *aceitos: StatusReserva) -> None:
        if self._status not in aceitos:
            raise EstadoInvalidoError(
                f"Operação não permitida: reserva {self._status.value}."
            )


class CentralDeColeta:
    """Ponto de encontro entre feirantes, cozinhas e voluntários."""

    def __init__(self) -> None:
        self._usuarios: list[Usuario] = []
        self._lotes: dict[int, Lote] = {}
        self._reservas: dict[int, Reserva] = {}

    @property
    def usuarios(self) -> tuple[Usuario, ...]:
        return tuple(self._usuarios)

    @property
    def lotes(self) -> tuple[Lote, ...]:
        return tuple(self._lotes.values())

    @property
    def reservas(self) -> tuple[Reserva, ...]:
        return tuple(self._reservas.values())

    def cadastrar(self, usuario: Usuario) -> None:
        if usuario in self._usuarios:
            raise ValidacaoError(f"{usuario.nome} já está cadastrado.")
        self._usuarios.append(usuario)

    def registrar_lote(
        self,
        feirante: Feirante,
        alimento: Alimento,
        peso_kg: Decimal,
        agora: datetime,
    ) -> Lote:
        self._exigir_cadastro(feirante)
        lote = Lote(len(self._lotes) + 1, feirante, alimento, peso_kg, agora)
        self._lotes[lote.codigo] = lote
        return lote

    def buscar_lote(self, codigo: int) -> Lote:
        if codigo not in self._lotes:
            raise NaoEncontradoError(f"Não há lote de código {codigo}.")
        return self._lotes[codigo]

    def buscar_reserva(self, codigo: int) -> Reserva:
        if codigo not in self._reservas:
            raise NaoEncontradoError(f"Não há reserva de código {codigo}.")
        return self._reservas[codigo]

    def lotes_disponiveis(self, agora: datetime) -> list[Lote]:
        """Lotes aproveitáveis, do mais urgente para o menos urgente."""
        disponiveis = [
            lote
            for lote in self._lotes.values()
            if lote.peso_disponivel_kg > 0 and not lote.esta_vencido(agora)
        ]
        return sorted(disponiveis, key=lambda lote: lote.vence_em)

    def reservar(
        self,
        cozinha: CozinhaComunitaria,
        codigo_lote: int,
        peso_kg: Decimal,
        agora: datetime,
    ) -> Reserva:
        self._exigir_cadastro(cozinha)
        lote = self.buscar_lote(codigo_lote)
        lote.retirar(peso_kg, agora)
        reserva = Reserva(len(self._reservas) + 1, lote, cozinha, peso_kg)
        self._reservas[reserva.codigo] = reserva
        return reserva

    def atribuir_voluntario(
        self,
        codigo_reserva: int,
        voluntario: Voluntario,
        agora: datetime,
    ) -> None:
        self._exigir_cadastro(voluntario)
        self.buscar_reserva(codigo_reserva).atribuir_voluntario(
            voluntario, agora
        )

    def confirmar_entrega(self, codigo_reserva: int) -> None:
        self.buscar_reserva(codigo_reserva).confirmar_entrega()

    def cancelar_reserva(self, codigo_reserva: int) -> None:
        self.buscar_reserva(codigo_reserva).cancelar()

    def total_entregue_kg(self) -> Decimal:
        return sum(
            (
                r.peso_kg
                for r in self._reservas.values()
                if r.status is StatusReserva.ENTREGUE
            ),
            Decimal("0"),
        )

    def _exigir_cadastro(self, usuario: Usuario) -> None:
        if usuario not in self._usuarios:
            raise NaoEncontradoError(f"{usuario.nome} não está cadastrado.")
