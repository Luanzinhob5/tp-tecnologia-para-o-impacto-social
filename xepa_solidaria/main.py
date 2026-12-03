"""Protótipo de terminal da Xepa Solidária.

Uso:  python3 -m xepa_solidaria.main          (menu interativo)
      python3 -m xepa_solidaria.main --demo   (demonstração automática)
"""

import sys
from datetime import datetime
from decimal import Decimal
from typing import TypeVar

from comum.excecoes import ErroDeDominio
from comum.terminal import (
    escolher,
    executar_menu,
    ler_decimal,
    ler_sim_nao,
    ler_texto,
    titulo,
)
from xepa_solidaria.models import (
    CentralDeColeta,
    CozinhaComunitaria,
    Feirante,
    Hortifruti,
    Lote,
    Preparado,
    Reserva,
    StatusReserva,
    Usuario,
    Voluntario,
)

U = TypeVar("U", bound=Usuario)

ROTULOS: dict[type[Usuario], str] = {
    Feirante: "Feirante",
    CozinhaComunitaria: "Cozinha comunitária",
    Voluntario: "Voluntário",
}


def criar_central_exemplo(agora: datetime) -> CentralDeColeta:
    central = CentralDeColeta()
    rosa = Feirante("Dona Rosa", "(27) 90000-0001", "Centro", "Banca 12")
    pedro = Feirante("Seu Pedro", "(27) 90000-0002", "Praia", "Pastelaria 3")
    cozinha = CozinhaComunitaria(
        "Panela Cheia", "(27) 90000-0003", "Esperança", 80
    )
    bike = Voluntario(
        "Lia", "(27) 90000-0004", "Centro", "bicicleta", Decimal("15")
    )
    carro = Voluntario(
        "Marcos", "(27) 90000-0005", "Praia", "carro", Decimal("200")
    )
    for usuario in (rosa, pedro, cozinha, bike, carro):
        central.cadastrar(usuario)

    central.registrar_lote(
        rosa, Hortifruti("Banana", True), Decimal("30"), agora
    )
    central.registrar_lote(
        rosa, Hortifruti("Batata", False), Decimal("50"), agora
    )
    central.registrar_lote(
        pedro, Preparado("Caldo de cana", True), Decimal("10"), agora
    )
    return central


def descrever_lote(lote: Lote) -> str:
    return (
        f"Lote #{lote.codigo} {lote.alimento.nome}: "
        f"{lote.peso_disponivel_kg} kg de {lote.feirante.nome}, vence em "
        f"{lote.vence_em:%d/%m %H:%M} | {lote.alimento.orientacao()}"
    )


def descrever_reserva(reserva: Reserva) -> str:
    quem = reserva.voluntario.nome if reserva.voluntario else "ninguém"
    return (
        f"Reserva #{reserva.codigo}: {reserva.peso_kg} kg de "
        f"{reserva.lote.alimento.nome} para {reserva.cozinha.nome} - "
        f"{reserva.status.value} (transporte: {quem})"
    )


def mostrar_lotes(central: CentralDeColeta) -> None:
    titulo("Lotes disponíveis, por urgência")
    lotes = central.lotes_disponiveis(datetime.now())
    if not lotes:
        print("Nenhum lote disponível.")
    for lote in lotes:
        print(descrever_lote(lote))


def mostrar_painel(central: CentralDeColeta) -> None:
    titulo("Painel de impacto")
    for usuario in central.usuarios:
        # Polimorfismo: cada perfil monta o próprio resumo.
        print(usuario.resumo_painel())
    print(f"Total entregue: {central.total_entregue_kg()} kg")
    for reserva in central.reservas:
        print(descrever_reserva(reserva))


def _escolher_usuario(central: CentralDeColeta, perfil: type[U]) -> U:
    candidatos = [u for u in central.usuarios if isinstance(u, perfil)]
    return escolher(ROTULOS[perfil], candidatos, lambda u: u.nome)


def _escolher_reserva(
    central: CentralDeColeta, *status: StatusReserva
) -> Reserva:
    candidatas = [r for r in central.reservas if r.status in status]
    return escolher("Reserva", candidatas, descrever_reserva)


def acao_registrar_lote(central: CentralDeColeta) -> None:
    feirante = _escolher_usuario(central, Feirante)
    nome = ler_texto("Alimento")
    if ler_sim_nao("É comida preparada?"):
        alimento = Preparado(nome, ler_sim_nao("Está refrigerada?"))
    else:
        alimento = Hortifruti(nome, ler_sim_nao("Está maduro?"))
    lote = central.registrar_lote(
        feirante, alimento, ler_decimal("Peso em kg"), datetime.now()
    )
    print(descrever_lote(lote))


def acao_reservar(central: CentralDeColeta) -> None:
    lote = escolher(
        "Lote",
        central.lotes_disponiveis(datetime.now()),
        descrever_lote,
    )
    cozinha = _escolher_usuario(central, CozinhaComunitaria)
    reserva = central.reservar(
        cozinha, lote.codigo, ler_decimal("Peso em kg"), datetime.now()
    )
    print(descrever_reserva(reserva))


def acao_transportar(central: CentralDeColeta) -> None:
    reserva = _escolher_reserva(central, StatusReserva.PENDENTE)
    voluntario = _escolher_usuario(central, Voluntario)
    central.atribuir_voluntario(reserva.codigo, voluntario, datetime.now())
    print(descrever_reserva(reserva))


def acao_entregar(central: CentralDeColeta) -> None:
    reserva = _escolher_reserva(central, StatusReserva.EM_TRANSPORTE)
    central.confirmar_entrega(reserva.codigo)
    print("Entrega confirmada.")


def acao_cancelar(central: CentralDeColeta) -> None:
    reserva = _escolher_reserva(
        central, StatusReserva.PENDENTE, StatusReserva.EM_TRANSPORTE
    )
    central.cancelar_reserva(reserva.codigo)
    print("Reserva cancelada; o peso voltou para o lote.")


def demonstrar() -> None:
    """Percorre o fluxo completo sem pedir dados."""
    agora = datetime.now()
    central = criar_central_exemplo(agora)
    cozinha = _primeiro(central, CozinhaComunitaria)
    bike, carro = [u for u in central.usuarios if isinstance(u, Voluntario)]
    print("Xepa Solidária")
    mostrar_lotes(central)

    titulo("Cozinha reserva 20 kg de banana")
    reserva = central.reservar(cozinha, 1, Decimal("20"), agora)
    print(descrever_reserva(reserva))

    titulo("Regra: o voluntário precisa aguentar o peso")
    try:
        central.atribuir_voluntario(reserva.codigo, bike, agora)
    except ErroDeDominio as erro:
        print(f"[!] {erro}")

    titulo("Transporte e entrega")
    central.atribuir_voluntario(reserva.codigo, carro, agora)
    print(descrever_reserva(reserva))
    central.confirmar_entrega(reserva.codigo)
    print(descrever_reserva(reserva))

    titulo("Regra: não se reserva mais do que há no lote")
    try:
        central.reservar(cozinha, 1, Decimal("15"), agora)
    except ErroDeDominio as erro:
        print(f"[!] {erro}")
    mostrar_lotes(central)
    mostrar_painel(central)


def _primeiro(central: CentralDeColeta, perfil: type[U]) -> U:
    return next(u for u in central.usuarios if isinstance(u, perfil))


def main() -> None:
    if "--demo" in sys.argv:
        demonstrar()
        return
    central = criar_central_exemplo(datetime.now())
    executar_menu(
        "Xepa Solidária",
        [
            ("Ver lotes disponíveis", lambda: mostrar_lotes(central)),
            ("Registrar excedente", lambda: acao_registrar_lote(central)),
            ("Reservar alimento", lambda: acao_reservar(central)),
            ("Atribuir voluntário", lambda: acao_transportar(central)),
            ("Confirmar entrega", lambda: acao_entregar(central)),
            ("Cancelar reserva", lambda: acao_cancelar(central)),
            ("Painel de impacto", lambda: mostrar_painel(central)),
        ],
    )


if __name__ == "__main__":
    main()
