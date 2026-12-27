"""Count the sources behind each subtheme and draw the synthesis matrix.

    python summarise_matrix.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import ListedColormap

HERE = Path(__file__).parent
SUBTHEMES = [
    "booking_timing", "day_and_season", "seat_availability",
    "competition", "online_channels", "economic_shocks",
    "revenue_management", "ai_prediction", "personalisation",
]


def main():
    matrix = pd.read_csv(HERE / "data" / "synthesis_matrix.csv").set_index("source")
    counts = matrix[SUBTHEMES].sum()
    print("Sources per subtheme\n" + counts.to_string())
    print("\nSources per type of price data\n" + matrix["price_data"].value_counts().to_string())

    fig, ax = plt.subplots(figsize=(9, 7.5))
    ax.pcolormesh(matrix[SUBTHEMES], cmap=ListedColormap(["#f1f3f5", "#2f6f9f"]),
                  edgecolors="white", linewidth=2)
    ax.invert_yaxis()
    ax.set_yticks([i + 0.5 for i in range(len(matrix))], matrix.index)
    labels = [f"{name.replace('_', ' ').replace('ai ', 'AI ')} ({counts[name]})" for name in SUBTHEMES]
    ax.set_xticks([i + 0.5 for i in range(len(SUBTHEMES))], labels, rotation=40, ha="left")
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    (HERE / "figures").mkdir(exist_ok=True)
    fig.savefig(HERE / "figures" / "synthesis_matrix.png", dpi=160, bbox_inches="tight")


if __name__ == "__main__":
    main()
