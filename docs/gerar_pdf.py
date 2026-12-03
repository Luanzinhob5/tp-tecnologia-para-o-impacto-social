"""Gera docs/entrega.pdf a partir de entrega.html e dos diagramas.

Requer Graphviz (dot) e Google Chrome ou Chromium.

Uso:
  python3 docs/gerar_pdf.py --nome "..." --matricula "..." --video "https://..."
"""

import argparse
import html
import shutil
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REPO = "https://github.com/Luanzinhob5/tp-tecnologia-para-o-impacto-social"
DIAGRAMAS = ("empresta_mais", "xepa_solidaria", "olho_dagua")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--nome", required=True)
    parser.add_argument("--matricula", required=True)
    parser.add_argument("--video", help="link do vídeo explicativo")
    args = parser.parse_args()

    navegador = shutil.which("google-chrome") or shutil.which("chromium")
    if not navegador or not shutil.which("dot"):
        raise SystemExit("Instale o Graphviz e o Chrome ou Chromium.")

    texto = (RAIZ / "docs" / "entrega.html").read_text(encoding="utf-8")
    video = "<b>[PENDENTE: inserir o link]</b>"
    if args.video:
        link = html.escape(args.video)
        video = f'<a href="{link}">{link}</a>'
    for marcador, valor in (
        ("NOME", html.escape(args.nome)),
        ("MATRICULA", html.escape(args.matricula)),
        ("REPO", REPO),
        ("VIDEO", video),
    ):
        texto = texto.replace("{{" + marcador + "}}", valor)

    destino = RAIZ / "docs" / "entrega.pdf"
    with tempfile.TemporaryDirectory() as pasta:
        for nome in DIAGRAMAS:
            # SVG mantém o diagrama nítido ao ampliar o PDF.
            subprocess.run(
                [
                    "dot", "-Tsvg", "-Gdpi=72", RAIZ / "diagramas" / f"{nome}.dot",
                    "-o", Path(pasta) / f"{nome}.svg",
                ],
                check=True,
            )
        pagina = Path(pasta) / "entrega.html"
        pagina.write_text(texto, encoding="utf-8")
        subprocess.run(
            [
                navegador, "--headless", "--no-pdf-header-footer",
                f"--print-to-pdf={destino}", pagina.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    print(f"PDF gerado em {destino}")


if __name__ == "__main__":
    main()
