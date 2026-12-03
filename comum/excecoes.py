"""Exceções de domínio usadas pelos três protótipos."""


class ErroDeDominio(Exception):
    """Base dos erros de regra de negócio, tratados pelo menu."""


class ValidacaoError(ErroDeDominio):
    """Dado informado é inválido."""


class EstadoInvalidoError(ErroDeDominio):
    """Operação não permitida no estado atual do objeto."""


class NaoEncontradoError(ErroDeDominio):
    """Registro procurado não existe."""


def validar_texto(valor: str, campo: str) -> str:
    """Devolve o texto sem espaços nas pontas ou rejeita se estiver vazio."""
    if not isinstance(valor, str) or not valor.strip():
        raise ValidacaoError(f"{campo} não pode ficar em branco.")
    return valor.strip()


def validar_positivo(valor: int, campo: str) -> int:
    """Aceita apenas números inteiros maiores que zero."""
    if type(valor) is not int or valor <= 0:
        raise ValidacaoError(f"{campo} deve ser um inteiro maior que zero.")
    return valor
