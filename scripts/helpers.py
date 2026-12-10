import matplotlib.pyplot as plt
import pandas as pd
import polars as pl


def get_img(summary, legend: str = None):
    pdf = summary.to_pandas()

    n_rows, n_cols = pdf.shape

    # Figure dimensions adapt to table size
    fig, ax = plt.subplots(
        figsize=(max(8, n_cols * 2.2), max(1.8, 1.0 + n_rows * 0.55))
    )
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#F8FAFC")
    ax.axis("off")

    # Create table
    tbl = ax.table(
        cellText=pdf.values,
        colLabels=pdf.columns,
        cellLoc="left",
        colLoc="left",
        loc="center",
        bbox=[0.02, 0.12 if legend else 0.05, 0.96, 0.80 if legend else 0.90],
    )

    tbl.auto_set_font_size(False)
    tbl.set_fontsize(12)
    tbl.auto_set_column_width(range(n_cols))

    # Color palette
    header_color = "#1E293B"
    row_colors = ["#FFFFFF", "#F1F5F9"]
    border_color = "#E2E8F0"

    # Style cells
    for (row, col), cell in tbl.get_celld().items():
        cell.set_edgecolor(border_color)
        cell.set_linewidth(0.6)
        cell.PAD = 0.025

        if row == 0:
            # Header
            cell.set_facecolor(header_color)
            cell.set_text_props(
                color="white", weight="bold", fontsize=12, fontfamily="DejaVu Sans"
            )
            cell.set_height(0.12)

        else:
            # Alternating row colors
            cell.set_facecolor(row_colors[(row - 1) % 2])
            cell.set_text_props(color="#334155", fontsize=10, fontfamily="DejaVu Sans")
            cell.set_height(0.10)

    # Optional legend
    if legend is not None:
        fig.text(
            0.5,
            0.035,
            legend,
            ha="center",
            va="bottom",
            fontsize=15,
            color="#64748B",
            style="italic",
            fontfamily="DejaVu Sans",
        )

    plt.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.08)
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
