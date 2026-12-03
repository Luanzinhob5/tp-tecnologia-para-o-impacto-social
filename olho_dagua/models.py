"""Classes do Olho d'Água, conforme diagramas/olho_dagua.drawio."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

from comum.excecoes import (
    EstadoInvalidoError,
    NaoEncontradoError,
    ValidacaoError,
    validar_positivo,
    validar_texto,
)


class StatusOcorrencia(Enum):
    ABERTA = "aberta"
    EM_ATENDIMENTO = "em atendimento"
    RESOLVIDA = "resolvida"


@dataclass(frozen=True)
class Morador:
    nome: str
    telefone: str


@dataclass(frozen=True)
class EquipeManutencao:
    nome: str
    responsavel: str


@dataclass(frozen=True)
class Localizacao:
    rua: str
    numero: str
    bairro: str
    referencia: str


@dataclass(frozen=True)
class Atualizacao:
    """Uma linha do histórico de uma ocorrência."""

    status: StatusOcorrencia
    descricao: str
    registrada_em: datetime


class Ocorrencia(ABC):
    """Problema relatado. Cada tipo calcula prioridade e prazo."""

    def __init__(
        self,
        morador: Morador,
        descricao: str,
        rua: str,
        numero: str,
        bairro: str,
        referencia: str,
        aberta_em: datetime,
    ) -> None:
        self._protocolo: str | None = None
        self._morador = morador
        self._descricao = validar_texto(descricao, "Descrição")
        # Composição: a localização e o histórico nascem com a ocorrência.
        self._localizacao = Localizacao(
            validar_texto(rua, "Rua"),
            validar_texto(numero, "Número"),
            validar_texto(bairro, "Bairro"),
            referencia.strip(),
        )
        self._aberta_em = aberta_em
        self._status = StatusOcorrencia.ABERTA
        self._equipe: EquipeManutencao | None = None
        self._historico = [
            Atualizacao(self._status, "Ocorrência registrada", aberta_em)
        ]

    @property
    def protocolo(self) -> str | None:
        return self._protocolo

    @property
    def morador(self) -> Morador:
        return self._morador

    @property
    def descricao(self) -> str:
        return self._descricao

    @property
    def localizacao(self) -> Localizacao:
        return self._localizacao

    @property
    def aberta_em(self) -> datetime:
        return self._aberta_em

    @property
    def status(self) -> StatusOcorrencia:
        return self._status

    @property
    def equipe(self) -> EquipeManutencao | None:
        return self._equipe

    @property
    def historico(self) -> tuple[Atualizacao, ...]:
        return tuple(self._historico)

    @property
    @abstractmethod
    def tipo(self) -> str:
        """Nome do tipo de ocorrência."""

    @abstractmethod
    def calcular_prioridade(self) -> int:
        """Nota de 0 a 100; quanto maior, mais urgente."""

    @abstractmethod
    def prazo_atendimento_horas(self) -> int:
        """Horas em que a ocorrência deve ser resolvida."""

    def protocolar(self, protocolo: str) -> None:
        if self._protocolo is not None:
            raise EstadoInvalidoError("Esta ocorrência já tem protocolo.")
        self._protocolo = validar_texto(protocolo, "Protocolo")

    def iniciar_atendimento(
        self, equipe: EquipeManutencao, agora: datetime
    ) -> None:
        self._exigir_status(StatusOcorrencia.ABERTA)
        self._equipe = equipe
        self._avancar(
            StatusOcorrencia.EM_ATENDIMENTO,
            f"Assumida pela {equipe.nome}",
            agora,
        )

    def resolver(self, descricao: str, agora: datetime) -> None:
        self._exigir_status(StatusOcorrencia.EM_ATENDIMENTO)
        self._avancar(
            StatusOcorrencia.RESOLVIDA,
            validar_texto(descricao, "Descrição da solução"),
            agora,
        )

    def esta_atrasada(self, agora: datetime) -> bool:
        if self._status is StatusOcorrencia.RESOLVIDA:
            return False
        prazo = timedelta(hours=self.prazo_atendimento_horas())
        return agora > self._aberta_em + prazo

    def _exigir_status(self, esperado: StatusOcorrencia) -> None:
        if self._status is not esperado:
            raise EstadoInvalidoError(
                f"Ocorrência está {self._status.value}; "
                f"a operação exige que esteja {esperado.value}."
            )

    def _avancar(
        self, status: StatusOcorrencia, descricao: str, agora: datetime
    ) -> None:
        self._status = status
        self._historico.append(Atualizacao(status, descricao, agora))


class Vazamento(Ocorrencia):
    def __init__(
        self,
        morador: Morador,
        descricao: str,
        rua: str,
        numero: str,
        bairro: str,
        referencia: str,
        aberta_em: datetime,
        intensidade: int,
    ) -> None:
        super().__init__(
            morador, descricao, rua, numero, bairro, referencia, aberta_em
        )
        if intensidade not in (1, 2, 3):
            raise ValidacaoError("A intensidade vai de 1 a 3.")
        self._intensidade = intensidade

    @property
    def tipo(self) -> str:
        return "Vazamento"

    @property
    def intensidade(self) -> int:
        return self._intensidade

    def calcular_prioridade(self) -> int:
        return 30 + 20 * self._intensidade

    def prazo_atendimento_horas(self) -> int:
        return {1: 72, 2: 48, 3: 12}[self._intensidade]


class EsgotoAberto(Ocorrencia):
    def __init__(
        self,
        morador: Morador,
        descricao: str,
        rua: str,
        numero: str,
        bairro: str,
        referencia: str,
        aberta_em: datetime,
        perto_de_escola: bool,
    ) -> None:
        super().__init__(
            morador, descricao, rua, numero, bairro, referencia, aberta_em
        )
        self._perto_de_escola = perto_de_escola

    @property
    def tipo(self) -> str:
        return "Esgoto a céu aberto"

    @property
    def perto_de_escola(self) -> bool:
        return self._perto_de_escola

    def calcular_prioridade(self) -> int:
        return 90 if self._perto_de_escola else 70

    def prazo_atendimento_horas(self) -> int:
        return 24 if self._perto_de_escola else 48


class FaltaDeAgua(Ocorrencia):
    def __init__(
        self,
        morador: Morador,
        descricao: str,
        rua: str,
        numero: str,
        bairro: str,
        referencia: str,
        aberta_em: datetime,
        familias_afetadas: int,
    ) -> None:
        super().__init__(
            morador, descricao, rua, numero, bairro, referencia, aberta_em
        )
        self._familias_afetadas = validar_positivo(
            familias_afetadas, "Famílias afetadas"
        )

    @property
    def tipo(self) -> str:
        return "Falta de água"

    @property
    def familias_afetadas(self) -> int:
        return self._familias_afetadas

    def calcular_prioridade(self) -> int:
        return min(40 + self._familias_afetadas, 100)

    def prazo_atendimento_horas(self) -> int:
        return 12 if self._familias_afetadas >= 50 else 24


class CentralDeAtendimento:
    """Recebe ocorrências e organiza o trabalho das equipes."""

    def __init__(self) -> None:
        self._moradores: list[Morador] = []
        self._equipes: list[EquipeManutencao] = []
        self._ocorrencias: dict[str, Ocorrencia] = {}

    @property
    def moradores(self) -> tuple[Morador, ...]:
        return tuple(self._moradores)

    @property
    def equipes(self) -> tuple[EquipeManutencao, ...]:
        return tuple(self._equipes)

    @property
    def ocorrencias(self) -> tuple[Ocorrencia, ...]:
        return tuple(self._ocorrencias.values())

    def cadastrar_morador(self, nome: str, telefone: str) -> Morador:
        morador = Morador(
            validar_texto(nome, "Nome"), validar_texto(telefone, "Telefone")
        )
        self._moradores.append(morador)
        return morador

    def adicionar_equipe(self, equipe: EquipeManutencao) -> None:
        if equipe in self._equipes:
            raise ValidacaoError(f"{equipe.nome} já está cadastrada.")
        self._equipes.append(equipe)

    def registrar(self, ocorrencia: Ocorrencia) -> str:
        """Gera o protocolo que o morador usa para acompanhar."""
        if ocorrencia.morador not in self._moradores:
            raise NaoEncontradoError("Morador não cadastrado.")
        protocolo = f"OD-{len(self._ocorrencias) + 1:04d}"
        ocorrencia.protocolar(protocolo)
        self._ocorrencias[protocolo] = ocorrencia
        return protocolo

    def consultar(self, protocolo: str) -> Ocorrencia:
        chave = protocolo.strip().upper()
        if chave not in self._ocorrencias:
            raise NaoEncontradoError(f"Protocolo {chave} não encontrado.")
        return self._ocorrencias[chave]

    def fila_por_prioridade(self) -> list[Ocorrencia]:
        """Pendentes, das mais urgentes e antigas para as demais."""
        pendentes = [
            o
            for o in self._ocorrencias.values()
            if o.status is not StatusOcorrencia.RESOLVIDA
        ]
        # Polimorfismo: cada subclasse calcula a própria prioridade.
        return sorted(
            pendentes,
            key=lambda o: (-o.calcular_prioridade(), o.aberta_em),
        )

    def atrasadas(self, agora: datetime) -> list[Ocorrencia]:
        return [
            o for o in self.fila_por_prioridade() if o.esta_atrasada(agora)
        ]

    def iniciar_atendimento(
        self, protocolo: str, equipe: EquipeManutencao, agora: datetime
    ) -> None:
        if equipe not in self._equipes:
            raise NaoEncontradoError("Equipe não cadastrada.")
        self.consultar(protocolo).iniciar_atendimento(equipe, agora)

    def resolver(
        self, protocolo: str, descricao: str, agora: datetime
    ) -> None:
        self.consultar(protocolo).resolver(descricao, agora)
