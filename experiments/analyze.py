
"""
Generate paper tables and figures from experiment results.

Usage:  python experiments/analyze.py
Output: paper/tables/table5.tex  (and console summary)
"""
import json
import csv
from pathlib import Path


RESULTS_DIR = Path("experiments/results")
TABLES_DIR  = Path("paper/tables")


def load_aggregated() -> list[dict]:
    results = []
    for f in sorted(RESULTS_DIR.glob("TC*_aggregated.json")):
        with open(f) as fp:
            results.append(json.load(fp))
    return results


def print_table5(results: list[dict]):
    print("\nTable 5: Performance Summary")
    print(f"{'TC':<8} {'Ground':>8} {'ToolAcc':>8} {'TaskCompl':>10} {'Halluc':>8} {'Iter':>6}")
    print("-" * 55)
    for r in results:
        print(
            f"{r['tc']:<8}"
            f"{r['groundedness_mean']:>8.2f}"
            f"{r['tool_accuracy_mean']:>8.2f}"
            f"{r['task_completion_mean']:>10.2f}"
            f"{r['hallucination_mean']:>8.3f}"
            f"{r['iterations_mean']:>6.1f}"
        )


def generate_latex_table5(results: list[dict]):
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    lines = [
        r"\begin{table}[h]",
        r"\centering",
        r"\caption{Test Case Performance Summary (n=5 each)}",
        r"\label{tab:performance}",
        r"\begin{tabular}{lccccc}",
        r"\hline",
        r"TC & Groundedness & Tool Acc. & Task Compl. & Hallucination & Iterations \\",
        r"\hline",
    ]
    metrics = []
    for r in results:
        row = (
            f"{r['tc']} & "
            f"{r['groundedness_mean']:.2f} & "
            f"{r['tool_accuracy_mean']:.2f} & "
            f"{r['task_completion_mean']:.2f} & "
            f"{r['hallucination_mean']:.3f} & "
            f"{r['iterations_mean']:.1f} \\\\"
        )
        lines.append(row)
        metrics.append(r)

    # Mean row
    if metrics:
        g_mean = sum(r['groundedness_mean'] for r in metrics) / len(metrics)
        t_mean = sum(r['tool_accuracy_mean'] for r in metrics) / len(metrics)
        c_mean = sum(r['task_completion_mean'] for r in metrics) / len(metrics)
        h_mean = sum(r['hallucination_mean'] for r in metrics) / len(metrics)
        i_mean = sum(r['iterations_mean'] for r in metrics) / len(metrics)
        lines.append(r"\hline")
        lines.append(
            f"Mean & {g_mean:.2f} & {t_mean:.2f} & {c_mean:.2f} & {h_mean:.3f} & {i_mean:.1f} \\\\"
        )

    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    table_path = TABLES_DIR / "table5_performance.tex"
    with open(table_path, "w") as f:
        f.write("\n".join(lines))
    print(f"\n✅ LaTeX table saved: {table_path}")


def main():
    results = load_aggregated()
    if not results:
        print("No results found. Run:  python experiments/run_all.py")
        return
    print_table5(results)
    generate_latex_table5(results)


if __name__ == "__main__":
    main()
