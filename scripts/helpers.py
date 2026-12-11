import re

import matplotlib.pyplot as plt
import pandas as pd
import polars as pl


# Width of the text column of the PDF (A4, 1 inch margins, images limited to 90% of the line width).
# Drawing every figure and table at this width means they are never rescaled, so all fonts keep the same size.
REPORT_WIDTH = 5.6


def set_report_style():
    """One theme, size and font for every figure of the report. Returns the theme colours."""
    plt.style.use("seaborn-v0_8")
    plt.rcParams.update({
        "figure.figsize": (REPORT_WIDTH, 2.6),
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.05,
        "font.size": 7.5,
        "axes.titlesize": 8.5,
        "axes.labelsize": 7.5,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
    })
    return plt.rcParams["axes.prop_cycle"].by_key()["color"]


def _cell_text(value):
    """Uniform number formatting in tables: thousands separators, at most 4 decimals."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        if value != value:  # NaN
            return ""
        if value.is_integer() and abs(value) >= 1000:
            return f"{value:,.0f}"
        return f"{value:,.4f}".rstrip("0").rstrip(".")
    text = str(value)
    return text if len(text) <= 45 else text[:44] + "…"


def get_img(summary, legend: str = None):
    """Render a polars/pandas table as an image with the report's table style (fixed width and font)."""
    pdf = summary.to_pandas() if hasattr(summary, "to_pandas") else summary
    headers = [str(c) for c in pdf.columns]
    cells = [[_cell_text(v) for v in row] for row in pdf.itertuples(index=False)]
    n_rows, n_cols = len(cells), len(headers)

    # Numbers (or numbers stored as text, e.g. "1.22e+10") are right-aligned
    looks_numeric = re.compile(r"[-+]?[\d.,]+(e[-+]?\d+)?%?")
    numeric = [all(looks_numeric.fullmatch(r[c]) for r in cells if r[c]) and any(r[c] for r in cells)
               for c in range(n_cols)]
    # Column widths proportional to their longest text
    lengths = [max([len(headers[c])] + [len(r[c]) for r in cells]) + 2 for c in range(n_cols)]
    widths = [l / sum(lengths) for l in lengths]
    # Same font everywhere, only reduced when a wide table would not fit the page width
    fontsize = max(5.5, min(7.5, 7.5 * REPORT_WIDTH / (sum(lengths) * 0.066)))

    header_h, row_h, legend_h = 0.26, 0.21, (0.3 if legend else 0.05)
    height = header_h + n_rows * row_h + legend_h
    fig = plt.figure(figsize=(REPORT_WIDTH, height))
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0, legend_h / height, 1, 1 - legend_h / height])
    ax.axis("off")

    tbl = ax.table(cellText=cells, colLabels=headers, colWidths=widths, cellLoc="left", loc="upper center",
                   bbox=[0, 0, 1, 1])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(fontsize)

    header_color, row_colors, border_color = "#1E293B", ["#FFFFFF", "#F1F5F9"], "#E2E8F0"
    for (row, col), cell in tbl.get_celld().items():
        cell.set_edgecolor(border_color)
        cell.set_linewidth(0.6)
        cell.PAD = 0.03
        cell.get_text().set_ha("right" if numeric[col] else "left")
        cell.get_text().set_fontfamily("DejaVu Sans")
        if row == 0:
            cell.set_facecolor(header_color)
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        else:
            cell.set_facecolor(row_colors[(row - 1) % 2])
            cell.get_text().set_color("#334155")

    if legend is not None:
        fig.text(0.5, (legend_h * 0.45) / height, legend, ha="center", va="center", fontsize=7.5,
                 color="#64748B", style="italic", fontfamily="DejaVu Sans")
    plt.show()


# def get_img(summary, legend: str = None):
#     has_legend = legend is not None
#     pdf = summary.to_pandas()
#     fig, ax = plt.subplots(figsize=(8, 0.5 + 0.2 * len(pdf)))
#     ax.axis("off")
#     if has_legend:
#         ax.legend(legend)
#     tbl = ax.table(
#         cellText=pdf.values, colLabels=pdf.columns, loc="center", cellLoc="left"
#     )
#     tbl.auto_set_font_size(False)
#     tbl.set_fontsize(15)
#     tbl.auto_set_column_width(range(len(pdf.columns)))
#     if has_legend:
#         fig.text(
#             0.5, 0.02, legend, ha="center", va="bottom", fontsize=10, style="italic"
#         )

#     plt.show()


def count_names(df, patterns):
    return df.select(
        [
            pl.col("stripped_name").str.contains(rx).sum().alias(k)
            for k, rx in patterns.items()
        ]
    ).unpivot(variable_name="label", value_name="playlists")
