import nbformat
from pathlib import Path
from nbformat.v4 import new_notebook, new_markdown_cell
import subprocess
import sys
from pypdf import PdfWriter

NB_DIR = Path("notebooks/report")
MERGED_NB = Path("body.ipynb")
BODY_PDF = Path("body.pdf")
COVER_PDF = Path("cover.pdf")
FINAL_PDF = Path("INFO_H600_P_REPORT.pdf")

notebooks = sorted(NB_DIR.glob("*.ipynb"))
merged_nb = new_notebook()
merged_nb.cells = []

for nb_file in notebooks:
    notebook = nbformat.read(nb_file, as_version=4)
    merged_nb.cells.extend(notebook.cells)

nbformat.write(merged_nb, MERGED_NB)

subprocess.run(
    [
        sys.executable,
        "-m",
        "nbconvert",
        "--to",
        "pdf",
        str(MERGED_NB),
        "--output",
        BODY_PDF.stem,
    ],
    check=True,
)

writer = PdfWriter()
for pdf in (COVER_PDF, BODY_PDF):
    writer.append(str(pdf))
writer.write(FINAL_PDF)
writer.close()

MERGED_NB.unlink()
BODY_PDF.unlink()
