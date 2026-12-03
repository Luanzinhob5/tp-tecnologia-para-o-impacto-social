"""Protótipo de terminal do Empresta+.

Uso:  python3 -m empresta_mais.main          (menu interativo)
      python3 -m empresta_mais.main --demo   (demonstração automática)
"""

import sys
from datetime import date, timedelta

from comum.excecoes import ErroDeDominio
from comum.terminal import (
    escolher,
    executar_menu,
    ler_inteiro,
    ler_sim_nao,
    ler_texto,
    titulo,
)
from empresta_mais.models import (
    BancoComunitario,
    CadeiraDeRodas,
    CamaHospitalar,
    Doador,
    Emprestimo,
    Equipamento,
    Muleta,
    StatusEquipamento,
)


def criar_banco_exemplo(hoje: date) -> BancoComunitario:
    """Monta um acervo inicial para a demonstração."""
    banco = BancoComunitario("Associação de Moradores do Bairro Esperança")
    ana = banco.cadastrar_doador("Ana Souza", "(27) 90000-0001")
    carlos = banco.cadastrar_doador("Carlos Lima", "(27) 90000-0002")
    maria = banco.cadastrar_beneficiario(
        "Maria Oliveira", "(27) 90000-0003", "Esperança"
    )
    banco.cadastrar_beneficiario("João Santos", "(27) 90000-0004", "Centro")

    banco.receber_doacao(CadeiraDeRodas("Cadeira dobrável", ana, 44))
    banco.receber_doacao(Muleta("Par de muletas de alumínio", carlos, 130))
    banco.receber_doacao(CamaHospitalar("Cama com grades", ana, True))
    for codigo in (1, 2):
        banco.higienizar(codigo, "Voluntária Bia", hoje - timedelta(days=60))
    # Empréstimo antigo, para o relatório de atrasos ter conteúdo.
    banco.emprestar(2, maria, hoje - timedelta(days=50), 30)
    return banco


def descrever(equipamento: Equipamento) -> str:
    return (
        f"#{equipamento.codigo} {equipamento.tipo}: {equipamento.descricao} "
        f"({equipamento.detalhes()}) - {equipamento.status.value}"
    )


def descrever_emprestimo(emprestimo: Emprestimo, hoje: date) -> str:
    texto = (
        f"#{emprestimo.equipamento.codigo} {emprestimo.equipamento.tipo} com "
        f"{emprestimo.beneficiario.nome}, devolver até "
        f"{emprestimo.data_prevista:%d/%m/%Y}"
    )
    atraso = emprestimo.dias_de_atraso(hoje)
    return f"{texto} - {atraso} dia(s) de atraso" if atraso else texto


def mostrar_acervo(banco: BancoComunitario) -> None:
    titulo("Acervo")
    for equipamento in banco.equipamentos:
        # Polimorfismo: cada subclasse responde com seu próprio prazo.
        print(
            f"{descrever(equipamento)} | prazo máximo: "
            f"{equipamento.prazo_maximo_dias()} dias"
        )


def mostrar_emprestimos(banco: BancoComunitario, hoje: date) -> None:
    titulo("Empréstimos ativos")
    if not banco.emprestimos_ativos:
        print("Nenhum empréstimo ativo.")
    for emprestimo in banco.emprestimos_ativos:
        print(descrever_emprestimo(emprestimo, hoje))


def _escolher_doador(banco: BancoComunitario) -> Doador:
    if ler_sim_nao("Doador novo?"):
        return banco.cadastrar_doador(
            ler_texto("Nome"), ler_texto("Telefone")
        )
    return escolher("Doador", banco.doadores, lambda d: d.nome)


def acao_doar(banco: BancoComunitario) -> None:
    _, tipo = escolher(
        "Tipo de equipamento",
        (
            ("Cadeira de rodas", CadeiraDeRodas),
            ("Muleta", Muleta),
            ("Cama hospitalar", CamaHospitalar),
        ),
        lambda opcao: opcao[0],
    )
    descricao = ler_texto("Descrição")
    if tipo is CadeiraDeRodas:
        extra = ler_inteiro("Largura do assento em cm")
    elif tipo is Muleta:
        extra = ler_inteiro("Altura máxima em cm")
    else:
        extra = ler_sim_nao("É motorizada?")
    doador = _escolher_doador(banco)
    codigo = banco.receber_doacao(tipo(descricao, doador, extra))
    print(f"Doação recebida com o código {codigo}. Falta higienizar.")


def acao_higienizar(banco: BancoComunitario) -> None:
    pendentes = [
        e
        for e in banco.equipamentos
        if e.status is StatusEquipamento.EM_HIGIENIZACAO
    ]
    equipamento = escolher("Equipamento", pendentes, descrever)
    print(f"Protocolo: {equipamento.protocolo_higienizacao()}")
    banco.higienizar(
        equipamento.codigo, ler_texto("Responsável"), date.today()
    )
    print("Equipamento liberado para empréstimo.")


def acao_emprestar(banco: BancoComunitario) -> None:
    equipamento = escolher(
        "Equipamento disponível", banco.listar_disponiveis(), descrever
    )
    if ler_sim_nao("Beneficiário novo?"):
        beneficiario = banco.cadastrar_beneficiario(
            ler_texto("Nome"), ler_texto("Telefone"), ler_texto("Bairro")
        )
    else:
        beneficiario = escolher(
            "Beneficiário", banco.beneficiarios, lambda b: b.nome
        )
    dias = ler_inteiro(f"Dias (máximo {equipamento.prazo_maximo_dias()})")
    emprestimo = banco.emprestar(
        equipamento.codigo, beneficiario, date.today(), dias
    )
    print(f"Devolver até {emprestimo.data_prevista:%d/%m/%Y}.")


def acao_devolver(banco: BancoComunitario) -> None:
    hoje = date.today()
    emprestimo = escolher(
        "Empréstimo",
        banco.emprestimos_ativos,
        lambda e: descrever_emprestimo(e, hoje),
    )
    banco.devolver(emprestimo.equipamento.codigo, hoje)
    print("Devolução registrada. O item voltou para a higienização.")


def demonstrar() -> None:
    """Percorre o fluxo completo sem pedir dados."""
    hoje = date.today()
    banco = criar_banco_exemplo(hoje)
    print(f"Empresta+ | {banco.nome}")
    mostrar_acervo(banco)
    mostrar_emprestimos(banco, hoje)

    titulo("Regra: não se empresta item sem higienização")
    joao = banco.beneficiarios[1]
    try:
        banco.emprestar(3, joao, hoje, 30)
    except ErroDeDominio as erro:
        print(f"[!] {erro}")

    titulo("Higienização e empréstimo da cama")
    registro = banco.higienizar(3, "Voluntária Bia", hoje)
    print(f"Protocolo aplicado: {registro.protocolo}")
    print(descrever_emprestimo(banco.emprestar(3, joao, hoje, 120), hoje))

    titulo("Devolução da muleta atrasada")
    devolvido = banco.devolver(2, hoje)
    print(f"Devolvida com {devolvido.dias_de_atraso(hoje)} dias de atraso.")
    mostrar_acervo(banco)


def main() -> None:
    if "--demo" in sys.argv:
        demonstrar()
        return
    banco = criar_banco_exemplo(date.today())
    executar_menu(
        f"Empresta+ | {banco.nome}",
        [
            ("Ver acervo", lambda: mostrar_acervo(banco)),
            ("Registrar doação", lambda: acao_doar(banco)),
            ("Higienizar equipamento", lambda: acao_higienizar(banco)),
            ("Emprestar", lambda: acao_emprestar(banco)),
            ("Devolver", lambda: acao_devolver(banco)),
            (
                "Ver empréstimos e atrasos",
                lambda: mostrar_emprestimos(banco, date.today()),
            ),
        ],
    )


if __name__ == "__main__":
    main()
