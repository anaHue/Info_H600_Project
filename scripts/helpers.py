import matplotlib.pyplot as plt


def get_img(summary):
    pdf = summary.to_pandas()
    fig, ax = plt.subplots(figsize=(8, 0.5 + 0.4 * len(pdf)))
    ax.axis("off")
    tbl = ax.table(
        cellText=pdf.values, colLabels=pdf.columns, loc="center", cellLoc="left"
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8)
    tbl.auto_set_column_width(range(len(pdf.columns)))
    plt.show()
