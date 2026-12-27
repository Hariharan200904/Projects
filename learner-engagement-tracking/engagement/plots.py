"""Figures: weekly states, time to disengagement, and warning features."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from .states import STATES
from .survival import after_week_one, state_grid

COLOURS = {"active": "#2f6f9f", "observer": "#a9c8e0", "disengaged": "#c8553d"}


def _save(fig, path):
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_states(states, title, path, n_learners=40, seed=1):
    grid = state_grid(states)
    grid = grid.sample(min(n_learners, len(grid)), random_state=seed)
    codes = grid.apply(lambda column: column.map(STATES.index)).astype(int)
    codes = codes.loc[codes.sum(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.imshow(codes, aspect="auto", interpolation="nearest", vmin=0, vmax=2,
              cmap=ListedColormap([COLOURS[s] for s in STATES]),
              extent=(0.5, codes.shape[1] + 0.5, len(codes), 0))
    ax.set(xlabel="Week", ylabel=f"{len(codes)} learners, chosen at random", yticks=[])
    ax.set_title(f"Weekly engagement states ({title})", loc="left", pad=28)
    ax.legend(handles=[Patch(color=COLOURS[s], label=s) for s in STATES], ncol=3,
              loc="lower left", bbox_to_anchor=(0, 1), frameon=False)
    _save(fig, path)


def plot_survival(survival, used_forum, title, path):
    later = after_week_one(survival)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for mask, label, colour, style in [
        (used_forum, "Used the forum in week 1", COLOURS["active"], "-"),
        (~used_forum, "Did not use the forum in week 1", COLOURS["disengaged"], "--"),
    ]:
        group = later[mask]
        if group.empty:
            continue
        curve = KaplanMeierFitter().fit(group["duration"], group["event"], label=f"{label} (n={len(group)})")
        curve.plot_survival_function(ax=ax, color=colour, linestyle=style)
    ax.set(xlabel="Weeks after week 1", ylabel="Share not yet disengaged", ylim=(0, 1.02))
    ax.set_title(f"Time to first disengagement ({title})", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    _save(fig, path)


def plot_importance(importance, title, path, top=10):
    best = importance.sort_values().tail(top)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(best.index.str.replace("_", " "), best, color=COLOURS["active"])
    ax.set(xlabel="Random Forest feature importance")
    ax.set_title(f"What the warnings are based on ({title})", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    _save(fig, path)
