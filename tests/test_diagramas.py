"""Confere se o código continua coerente com os diagramas de classes."""

import html
import importlib
import inspect
import re
import unittest
from pathlib import Path

DIAGRAMAS = Path(__file__).resolve().parent.parent / "diagramas"
SOLUCOES = ("empresta_mais", "xepa_solidaria", "olho_dagua")

NO = re.compile(r"^  (\w+) \[label=<(.*)>\];$", re.MULTILINE)
CELULA = re.compile(r"<TR><TD[^>]*>(.*?)</TD></TR>")
HERANCA = re.compile(r"^  (\w+) -> (\w+) \[dir=back, arrowtail=empty", re.M)


def ler_diagrama(solucao: str) -> dict[str, tuple[list[str], list[str]]]:
    """Devolve {classe: (linhas de atributos, linhas de métodos)}."""
    texto = (DIAGRAMAS / f"{solucao}.dot").read_text(encoding="utf-8")
    classes = {}
    for nome, rotulo in NO.findall(texto):
        _, atributos, metodos = CELULA.findall(rotulo)
        classes[nome] = tuple(
            [
                html.unescape(linha).strip()
                for linha in re.split(r"<BR[^>]*/>", bloco)
                if linha.strip()
            ]
            for bloco in (atributos, metodos)
        )
    return classes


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
            texto = (DIAGRAMAS / f"{solucao}.dot").read_text("utf-8")
            for pai, filho in HERANCA.findall(texto):
                self.assertTrue(
                    issubclass(getattr(modulo, filho), getattr(modulo, pai))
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
