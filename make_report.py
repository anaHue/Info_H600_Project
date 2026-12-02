import nbformat
from pathlib import Path
from nbformat.v4 import new_notebook
import subprocess
import sys
from pypdf import PdfWriter

NB_DIR = Path("notebooks/report")
MERGED_NB = Path("body.ipynb")
BODY_PDF = Path("body.pdf")
COVER_PDF = Path("cover.pdf")
FINAL_PDF = Path("Info_H600_Project_Report.pdf")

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
        "--TagRemovePreprocessor.remove_cell_tags",
        "{'hide_code'}",
        "--TagRemovePreprocessor.remove_input_tags",
        "{'remove_input'}",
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
