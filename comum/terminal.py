"""Funções de entrada e menu para os protótipos de terminal."""

from collections.abc import Callable, Sequence
from decimal import Decimal, InvalidOperation
from typing import TypeVar

from comum.excecoes import ErroDeDominio, ValidacaoError

T = TypeVar("T")


def titulo(texto: str) -> None:
    print(f"\n=== {texto} ===")


def ler_texto(rotulo: str) -> str:
    return input(f"{rotulo}: ").strip()


def ler_inteiro(rotulo: str) -> int:
    texto = ler_texto(rotulo)
    try:
        return int(texto)
    except ValueError:
        raise ValidacaoError(f"'{texto}' não é um número inteiro.") from None


def ler_decimal(rotulo: str) -> Decimal:
    """Lê um número, aceitando vírgula ou ponto como separador."""
    texto = ler_texto(rotulo)
    try:
        return Decimal(texto.replace(",", "."))
    except InvalidOperation:
        raise ValidacaoError(f"'{texto}' não é um número.") from None


def ler_sim_nao(rotulo: str) -> bool:
    resposta = ler_texto(f"{rotulo} (s/n)").lower()
    if resposta not in ("s", "n"):
        raise ValidacaoError("Responda com 's' ou 'n'.")
    return resposta == "s"


def escolher(
    rotulo: str, itens: Sequence[T], descrever: Callable[[T], str]
) -> T:
    """Mostra uma lista numerada e devolve o item escolhido."""
    if not itens:
        raise ValidacaoError(f"Não há opções disponíveis para: {rotulo}.")
    print(f"\n{rotulo}:")
    for numero, item in enumerate(itens, start=1):
        print(f"  {numero}. {descrever(item)}")
    posicao = ler_inteiro("Número")
    if not 1 <= posicao <= len(itens):
        raise ValidacaoError("Opção fora da lista.")
    return itens[posicao - 1]


def executar_menu(
    nome: str, opcoes: Sequence[tuple[str, Callable[[], None]]]
) -> None:
    """Repete o menu até o usuário escolher 0 ou encerrar a entrada."""
    while True:
        titulo(nome)
        for numero, (rotulo, _) in enumerate(opcoes, start=1):
            print(f"  {numero}. {rotulo}")
        print("  0. Sair")
        try:
            escolha = ler_inteiro("Opção")
            if escolha == 0:
                return
            if not 1 <= escolha <= len(opcoes):
                raise ValidacaoError("Opção fora do menu.")
            opcoes[escolha - 1][1]()
        except ErroDeDominio as erro:
            print(f"\n[!] {erro}")
        except (EOFError, KeyboardInterrupt):
            print()
            return
