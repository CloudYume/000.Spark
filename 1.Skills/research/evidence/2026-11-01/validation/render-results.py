"""Rebuild the manuscript-table and synthetic plots from frozen CSVs (requires matplotlib)."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Directory for regenerated plots and provenance")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    base = Path(__file__).resolve().parents[1]
    table = base / "validation/delivery/agentic-results.csv"
    fixture = base / "fixtures/runs.csv"
    rows = list(csv.DictReader(table.open(encoding="utf-8")))
    colors = ["#8298AB", "#246A77", "#8C5A9E"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, axes = plt.subplots(1, 2, figsize=(8.3, 3.6), sharey=True)
    for ax, label, family in zip(axes, ["Retrieval", "Execution"], ["retrieval", "execution"]):
        for j, row in enumerate(rows):
            xs = [(j - 1) * .25, 1 + (j - 1) * .25]
            values = [float(row[family + "_clean"]), float(row[family + "_corrupt"])]
            ax.bar(xs, values, width=.23, color=colors[j], label=row["method"], zorder=3)
            for x, value in zip(xs, values):
                ax.annotate(f"{value:.2f}", (x, value), xytext=(0, 4), ha="center", textcoords="offset points", fontsize=8, color="#193247")
        ax.set_xticks([0, 1], ["Clean returns", "30% corruption"])
        ax.set_xlim(-.5, 1.5)
        ax.set_ylim(0, 105)
        ax.set_title(label)
        ax.grid(axis="y", alpha=.22)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Answer exact match (%)")
    fig.legend(*axes[1].get_legend_handles_labels(), frameon=False, loc="upper center", bbox_to_anchor=(.52, .91), ncol=3, fontsize=9)
    fig.suptitle("Manuscript table values: accuracy and corrupted returns", fontsize=12)
    fig.text(.5, .015, "Source: tab-main-comparison.tex | table transcription, not raw-log verification | no uncertainty supplied", ha="center", fontsize=8)
    fig.tight_layout(rect=[0, .055, 1, .85])
    for extension in ["png", "svg", "pdf"]:
        fig.savefig(args.output / ("agentic-results." + extension), dpi=180)
    plt.close(fig)
    raw = list(csv.DictReader(fixture.open(encoding="utf-8")))
    groups = {}
    for row in raw:
        groups.setdefault((row["domain"], row["method"]), []).append(100 * int(row["errors"]) / int(row["accepted"]))
    fig, ax = plt.subplots(figsize=(7.8, 3.6))
    for j, method in enumerate(["max_softmax", "linear_matched", "mlp_extra_labels"]):
        for i, domain in enumerate(["in_domain", "shift_domain"]):
            values = groups[(domain, method)]
            x = i + (j - 1) * .21
            ax.scatter([x + (k - 2) * .012 for k in range(5)], values, s=22, alpha=.7, color=colors[j])
            ax.plot([x - .075, x + .075], [statistics.mean(values)] * 2, color=colors[j], lw=2.6, label=method if i == 0 else None)
    ax.set_xticks([0, 1], ["In domain", "Shifted domain"])
    ax.set_ylabel("Selective error (% of accepted cases)")
    ax.set_title("Synthetic transfer check | points: 5 training seeds")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(.5, .015, "One fixed test set per domain; seed spread is not test-population uncertainty. Coverage observed: 70%.", ha="center", fontsize=8)
    fig.tight_layout(rect=[0, .055, 1, 1])
    for extension in ["png", "svg", "pdf"]:
        fig.savefig(args.output / ("synthetic-results." + extension), dpi=180)
    plt.close(fig)
    report = {"matplotlib": matplotlib.__version__, "inputs": [{"path": p.relative_to(base).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in [table, fixture]],
              "scope": "Frozen manuscript table transcription and synthetic counts; no fresh model runs or raw-log verification."}
    (args.output / "plot-rebuild.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"real_rows": len(rows), "synthetic_groups": len(groups), "outputs": str(args.output)}))


if __name__ == "__main__":
    main()
