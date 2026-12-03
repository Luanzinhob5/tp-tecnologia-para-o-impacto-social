"""Protótipo de terminal do Olho d'Água.

Uso:  python3 -m olho_dagua.main          (menu interativo)
      python3 -m olho_dagua.main --demo   (demonstração automática)
"""

import sys
from datetime import datetime, timedelta

from comum.excecoes import ErroDeDominio
from comum.terminal import (
    escolher,
    executar_menu,
    ler_inteiro,
    ler_sim_nao,
    ler_texto,
    titulo,
)
from olho_dagua.models import (
    CentralDeAtendimento,
    EquipeManutencao,
    EsgotoAberto,
    FaltaDeAgua,
    Ocorrencia,
    StatusOcorrencia,
    Vazamento,
)

TIPOS = (
    ("Vazamento", Vazamento),
    ("Esgoto a céu aberto", EsgotoAberto),
    ("Falta de água", FaltaDeAgua),
)


def criar_central_exemplo(agora: datetime) -> CentralDeAtendimento:
    central = CentralDeAtendimento()
    nina = central.cadastrar_morador("Nina Alves", "(27) 90000-0001")
    davi = central.cadastrar_morador("Davi Rocha", "(27) 90000-0002")
    central.adicionar_equipe(EquipeManutencao("Equipe Norte", "Paulo"))
    central.adicionar_equipe(EquipeManutencao("Equipe Sul", "Sandra"))

    central.registrar(
        Vazamento(
            nina, "Cano estourado na calçada", "Rua das Flores", "10",
            "Esperança", "Em frente à padaria", agora - timedelta(days=4), 1,
        )
    )
    central.registrar(
        EsgotoAberto(
            davi, "Esgoto correndo na rua", "Rua do Porto", "s/n",
            "Esperança", "Ao lado da escola", agora - timedelta(hours=5), True,
        )
    )
    central.registrar(
        FaltaDeAgua(
            nina, "Sem água desde cedo", "Rua das Flores", "50",
            "Esperança", "", agora - timedelta(hours=2), 35,
        )
    )
    return central


def descrever(ocorrencia: Ocorrencia) -> str:
    atraso = (
        " | ATRASADA" if ocorrencia.esta_atrasada(datetime.now()) else ""
    )
    local = ocorrencia.localizacao
    return (
        f"{ocorrencia.protocolo} [{ocorrencia.calcular_prioridade():>3}] "
        f"{ocorrencia.tipo} em {local.rua}, {local.numero} - "
        f"{ocorrencia.status.value} | prazo "
        f"{ocorrencia.prazo_atendimento_horas()}h{atraso}"
    )


def mostrar_fila(central: CentralDeAtendimento) -> None:
    titulo("Fila por prioridade")
    fila = central.fila_por_prioridade()
    if not fila:
        print("Nenhuma ocorrência pendente.")
    for ocorrencia in fila:
        print(descrever(ocorrencia))


def mostrar_ocorrencia(ocorrencia: Ocorrencia) -> None:
    titulo(f"Protocolo {ocorrencia.protocolo}")
    print(descrever(ocorrencia))
    print(f"Relato de {ocorrencia.morador.nome}: {ocorrencia.descricao}")
    if ocorrencia.localizacao.referencia:
        print(f"Referência: {ocorrencia.localizacao.referencia}")
    for item in ocorrencia.historico:
        print(
            f"  {item.registrada_em:%d/%m %H:%M} "
            f"{item.status.value}: {item.descricao}"
        )


def _escolher_ocorrencia(
    central: CentralDeAtendimento, status: StatusOcorrencia
) -> Ocorrencia:
    candidatas = [
        o for o in central.fila_por_prioridade() if o.status is status
    ]
    return escolher("Ocorrência", candidatas, descrever)


def acao_registrar(central: CentralDeAtendimento) -> None:
    _, tipo = escolher("Tipo de problema", TIPOS, lambda opcao: opcao[0])
    if ler_sim_nao("Primeiro registro deste morador?"):
        morador = central.cadastrar_morador(
            ler_texto("Nome"), ler_texto("Telefone")
        )
    else:
        morador = escolher("Morador", central.moradores, lambda m: m.nome)
    dados = (
        morador,
        ler_texto("Descreva o problema"),
        ler_texto("Rua"),
        ler_texto("Número"),
        ler_texto("Bairro"),
        ler_texto("Ponto de referência (opcional)"),
        datetime.now(),
    )
    if tipo is Vazamento:
        extra = ler_inteiro("Intensidade de 1 (gotejando) a 3 (jorrando)")
    elif tipo is EsgotoAberto:
        extra = ler_sim_nao("Fica perto de escola?")
    else:
        extra = ler_inteiro("Quantas famílias estão sem água")
    protocolo = central.registrar(tipo(*dados, extra))
    print(f"Registrado! Anote o protocolo {protocolo}.")


def acao_consultar(central: CentralDeAtendimento) -> None:
    mostrar_ocorrencia(central.consultar(ler_texto("Protocolo (OD-0000)")))


def acao_atender(central: CentralDeAtendimento) -> None:
    ocorrencia = _escolher_ocorrencia(central, StatusOcorrencia.ABERTA)
    equipe = escolher("Equipe", central.equipes, lambda e: e.nome)
    central.iniciar_atendimento(ocorrencia.protocolo, equipe, datetime.now())
    print("Atendimento iniciado.")


def acao_resolver(central: CentralDeAtendimento) -> None:
    ocorrencia = _escolher_ocorrencia(
        central, StatusOcorrencia.EM_ATENDIMENTO
    )
    central.resolver(
        ocorrencia.protocolo, ler_texto("O que foi feito"), datetime.now()
    )
    print("Ocorrência resolvida.")


def mostrar_atrasadas(central: CentralDeAtendimento) -> None:
    titulo("Ocorrências fora do prazo")
    atrasadas = central.atrasadas(datetime.now())
    if not atrasadas:
        print("Nenhuma ocorrência atrasada.")
    for ocorrencia in atrasadas:
        print(descrever(ocorrencia))


def demonstrar() -> None:
    """Percorre o fluxo completo sem pedir dados."""
    agora = datetime.now()
    central = criar_central_exemplo(agora)
    print("Olho d'Água")
    mostrar_fila(central)
    mostrar_atrasadas(central)

    titulo("Regra: não se resolve sem iniciar o atendimento")
    try:
        central.resolver("OD-0002", "Reparo feito", agora)
    except ErroDeDominio as erro:
        print(f"[!] {erro}")

    equipe = central.equipes[0]
    central.iniciar_atendimento("OD-0002", equipe, agora)
    central.resolver("OD-0002", "Tubulação trocada e vala fechada", agora)
    mostrar_ocorrencia(central.consultar("OD-0002"))
    mostrar_fila(central)


def main() -> None:
    if "--demo" in sys.argv:
        demonstrar()
        return
    central = criar_central_exemplo(datetime.now())
    executar_menu(
        "Olho d'Água",
        [
            ("Registrar problema", lambda: acao_registrar(central)),
            ("Consultar protocolo", lambda: acao_consultar(central)),
            ("Ver fila por prioridade", lambda: mostrar_fila(central)),
            ("Iniciar atendimento", lambda: acao_atender(central)),
            ("Resolver ocorrência", lambda: acao_resolver(central)),
            ("Ver atrasadas", lambda: mostrar_atrasadas(central)),
        ],
    )


if __name__ == "__main__":
    main()
