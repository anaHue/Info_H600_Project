import matplotlib.pyplot as plt
import polars as pl


def get_img(summary, legend: str = None):
    has_legend = legend is not None
    pdf = summary.to_pandas()
    fig, ax = plt.subplots(figsize=(8, 0.5 + 0.2 * len(pdf)))
    ax.axis("off")
    if has_legend:
        ax.legend(legend)
    tbl = ax.table(
        cellText=pdf.values, colLabels=pdf.columns, loc="center", cellLoc="left"
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(10)
    tbl.auto_set_column_width(range(len(pdf.columns)))
    if has_legend:
        fig.text(
            0.5, 0.02, legend, ha="center", va="bottom", fontsize=10, style="italic"
        )

    plt.show()


def count_names(df, patterns):
    return df.select(
        [
            pl.col("stripped_name").str.contains(rx).sum().alias(k)
            for k, rx in patterns.items()
        ]
    ).unpivot(variable_name="label", value_name="playlists")
