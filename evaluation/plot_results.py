from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)
COLORS = {"Graph only": "#3977B8", "Vector only": "#E3A12F", "Hybrid, graph first": "#1D9A8A"}
NAVY = "#16324F"
MUTED = "#617386"
GRID = "#DCE4EB"

with (ROOT / "retrieval_ablation_report_single_annotator_final_v2_20261114.json").open(encoding="utf-8") as f:
    ablation = json.load(f)
with (ROOT / "report_single_annotator_final_v3_20261114.json").open(encoding="utf-8") as f:
    report = json.load(f)

# Retrieval ablation: all four measures use the same single-annotator query set.
metrics = [("precision", "P@5"), ("recall", "Recall@5"), ("mrr", "MRR"), ("ndcg", "nDCG@5")]
modes = [("graph_only", "Graph only"), ("vector_only", "Vector only"), ("hybrid_graph_first", "Hybrid, graph first")]
x = np.arange(len(metrics))
width = 0.24
fig, ax = plt.subplots(figsize=(11.2, 6.4))
fig.subplots_adjust(left=0.09, right=0.98, bottom=0.21, top=0.82)
fig.text(0.09, 0.95, "CIF retrieval ablation", fontsize=20, fontweight="bold", color=NAVY, ha="left", va="top")
fig.text(0.09, 0.89, "50 queries • k = 5 • single-human-annotator relevance labels • higher is better",
         fontsize=10, color=MUTED, ha="left", va="top")
for index, (mode_key, label) in enumerate(modes):
    values = [float(ablation["modes"][mode_key][metric]) for metric, _ in metrics]
    bars = ax.bar(x + (index - 1) * width, values, width, label=label, color=COLORS[label], zorder=3)
    for bar, value in zip(bars, values):
        label_text = f"{value:.3f}" if value < 0.01 else f"{value:.2f}"
        ax.annotate(label_text, (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=9)
ax.set_ylabel("Score")
ax.set_xticks(x, [label for _, label in metrics])
ax.set_ylim(0, 1.12)
ax.set_yticks(np.linspace(0, 1, 6))
ax.set_axisbelow(True)
ax.grid(axis="y", color=GRID, linestyle="--", linewidth=0.8, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#AAB7C4")
handles, labels = ax.get_legend_handles_labels()
fig.legend(handles, labels, frameon=False, ncols=3, loc="lower center", bbox_to_anchor=(0.5, 0.035))
fig.savefig(FIGURES / "retrieval_ablation.png", dpi=180, facecolor="white", bbox_inches="tight", pad_inches=0.15)
plt.close(fig)

# Latency summary: these are summary statistics, not per-query distribution values.
latency = report["latency_ms"]
labels = ["Mean", "Median", "95th percentile"]
values = [float(latency["mean"]), float(latency["median"]), float(latency["p95"])]
colors = ["#3977B8", "#1D9A8A", "#E3A12F"]
fig, ax = plt.subplots(figsize=(9.4, 5.8))
fig.subplots_adjust(left=0.11, right=0.98, bottom=0.17, top=0.82)
fig.text(0.11, 0.95, "CIF investigation latency", fontsize=20, fontweight="bold", color=NAVY, ha="left", va="top")
fig.text(0.11, 0.89, "50-query single-annotator evaluation report • lower is faster",
         fontsize=10, color=MUTED, ha="left", va="top")
bars = ax.bar(labels, values, color=colors, width=0.58, zorder=3)
for bar, value in zip(bars, values):
    ax.annotate(f"{value:,.0f} ms", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                xytext=(0, 5), textcoords="offset points", ha="center", va="bottom", fontsize=10, fontweight="bold")
ax.set_ylabel("Milliseconds")
ax.set_ylim(0, 16000)
ax.set_yticks(np.arange(0, 16001, 4000))
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:,.0f}"))
ax.set_axisbelow(True)
ax.grid(axis="y", color=GRID, linestyle="--", linewidth=0.8, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#AAB7C4")
fig.savefig(FIGURES / "latency_summary.png", dpi=180, facecolor="white", bbox_inches="tight", pad_inches=0.15)
plt.close(fig)

print(f"Created {FIGURES / 'retrieval_ablation.png'}")
print(f"Created {FIGURES / 'latency_summary.png'}")