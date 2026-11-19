# CIF Visual Results

These figures summarize saved project evaluation reports. Retrieval and incident-detection metrics measure different tasks and should not be compared as if they were interchangeable.

## Retrieval ablation

![Precision@5, recall@5, MRR, and nDCG@5 for graph-only, vector-only, and graph-first hybrid retrieval](figures/retrieval_ablation.png)

Graph-only performs strongly on this labeled query set. The graph-first hybrid matches graph-only across all four measures, while vector-only retrieval is very low. This does not show an added retrieval benefit from vector results. The relevance labels came from one human annotator, so treat these scores as preliminary.

## Investigation latency

![Mean, median, and 95th percentile latency for the 50-query single-annotator evaluation](figures/latency_summary.png)

These are summary statistics, not a per-query latency distribution. A separate saved end-to-end report has different latency and outcome counts, so reconcile the run definitions before using one headline result.

## Rebuild

Install the optional plotting dependency with `python -m pip install -r evaluation/requirements-plot.txt`, then run `python evaluation/plot_results.py` from the project root. The script reads the saved JSON reports and writes PNG charts to `evaluation/figures/`.