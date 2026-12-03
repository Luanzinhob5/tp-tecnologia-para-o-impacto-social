"""Confere se o código continua coerente com os diagramas de classes."""

import html
import importlib
import inspect
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

DIAGRAMAS = Path(__file__).resolve().parent.parent / "diagramas"
SOLUCOES = ("empresta_mais", "xepa_solidaria", "olho_dagua")


def ler_celulas(solucao: str) -> dict[str, ET.Element]:
    """Devolve as células do arquivo .drawio indexadas pelo id."""
    arvore = ET.parse(DIAGRAMAS / f"{solucao}.drawio")
    return {c.get("id"): c for c in arvore.iter("mxCell")}


def linhas(valor: str) -> list[str]:
    """Separa o texto HTML de uma célula em linhas simples."""
    partes = re.split(r"<br\s*/?>|</?div>", valor)
    limpas = (re.sub(r"<[^>]+>", "", p) for p in partes)
    return [html.unescape(p).strip() for p in limpas if p.strip()]


def nome_da_classe(celula: ET.Element) -> str:
    return linhas(celula.get("value"))[-1]


def ler_diagrama(solucao: str) -> dict[str, tuple[list[str], list[str]]]:
    """Devolve {classe: (linhas de atributos, linhas de métodos)}."""
    celulas = ler_celulas(solucao)
    classes = {}
    for ident, celula in celulas.items():
        if not celula.get("style", "").startswith("swimlane"):
            continue
        atributos, metodos = (
            linhas(c.get("value", ""))
            for c in celulas.values()
            if c.get("parent") == ident
            and c.get("style").startswith("text")
        )
        classes[nome_da_classe(celula)] = (atributos, metodos)
    return classes


def ler_herancas(solucao: str) -> list[tuple[str, str]]:
    """Pares (classe mãe, classe filha) das setas de herança."""
    celulas = ler_celulas(solucao)
    return [
        (
            nome_da_classe(celulas[c.get("target")]),
            nome_da_classe(celulas[c.get("source")]),
        )
        for c in celulas.values()
        if "endArrow=block;endFill=0" in c.get("style", "")
    ]


class TestDiagramas(unittest.TestCase):
    def test_classes_atributos_e_metodos(self) -> None:
        for solucao in SOLUCOES:
            modulo = importlib.import_module(f"{solucao}.models")
            diagrama = ler_diagrama(solucao)
            self.assertGreaterEqual(len(diagrama), 7, solucao)
            for nome, (atributos, metodos) in diagrama.items():
                with self.subTest(solucao=solucao, classe=nome):
                    classe = getattr(modulo, nome)
                    self._conferir_atributos(classe, atributos)
                    self._conferir_metodos(classe, metodos)
                    self._conferir_sobras(classe, atributos, metodos)

    def test_heranca(self) -> None:
        for solucao in SOLUCOES:
            modulo = importlib.import_module(f"{solucao}.models")
            herancas = ler_herancas(solucao)
            self.assertTrue(herancas, solucao)
            for mae, filha in herancas:
                self.assertTrue(
                    issubclass(getattr(modulo, filha), getattr(modulo, mae))
                )

    def _conferir_atributos(self, classe: type, linhas: list[str]) -> None:
        fonte = "".join(
            inspect.getsource(c) for c in classe.__mro__[:-1]
            if c.__module__ == classe.__module__
        )
        for linha in linhas:
            visibilidade, nome = linha[0], re.match(r"\w+", linha[2:])[0]
            if visibilidade == "-":
                self.assertRegex(fonte, rf"self\._{nome}\b")
            else:
                self.assertIn(nome, classe.__dataclass_fields__)

    def _conferir_metodos(self, classe: type, linhas: list[str]) -> None:
        for linha in linhas:
            nome, resto = re.match(r"\+ (\w+)(.*)", linha).groups()
            membro = inspect.getattr_static(classe, nome)
            if not resto.startswith("("):
                self.assertIsInstance(membro, property, nome)
                continue
            esperados = re.match(r"\(([^)]*)\)", resto)[1]
            reais = list(inspect.signature(membro).parameters)[1:]
            self.assertEqual(
                reais, [p.strip() for p in esperados.split(",") if p], nome
            )

    def _conferir_sobras(
        self, classe: type, atributos: list[str], metodos: list[str]
    ) -> None:
        """Todo membro público do código precisa aparecer no diagrama."""
        desenhados = {
            re.match(r"\w+", linha[2:])[0] for linha in atributos + metodos
        }
        for nome in vars(classe):
            if not nome.startswith("_"):
                if nome in getattr(classe, "__dataclass_fields__", {}):
                    continue
                self.assertIn(nome, desenhados, f"{nome} fora do diagrama")


if __name__ == "__main__":
    unittest.main()
